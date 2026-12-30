"""
Nhật ký chi tiết từng bước khi tạo video (hiện trực tiếp trong màn hình Nhiệm vụ):
    [00:12] ▶ AI viết kịch bản & hook...
    [00:31] ✓ AI viết kịch bản & hook xong (19.2s)
    [01:05] ⏳ Render cuối: 45% (18s/40s) tốc độ 1.3x
Dùng "logger theo luồng" nên không phải sửa chữ ký hàm: nơi nào cần ghi chỉ gọi slog()/slog_step().
"""
import re
import time
import threading
import subprocess
from contextlib import contextmanager

_tl = threading.local()


class StepLogger:
    def __init__(self, sink):
        self.sink = sink
        self.t0 = time.time()

    def stamp(self) -> str:
        s = int(time.time() - self.t0)
        return f"{s // 60:02d}:{s % 60:02d}"

    def line(self, msg: str):
        try:
            self.sink(f"[{self.stamp()}] {msg}")
        except Exception:
            pass


def set_logger(logger):
    _tl.logger = logger


def clear_logger():
    _tl.logger = None


def current_logger():
    return getattr(_tl, "logger", None)


def slog(msg: str):
    """Ghi 1 dòng nhật ký (kèm in ra console)."""
    print(msg)
    lg = current_logger()
    if lg:
        lg.line(msg)


@contextmanager
def slog_step(name: str):
    """Ghi 'bắt đầu', rồi 'xong kèm số giây' hoặc 'LỖI kèm số giây' cho một bước."""
    t = time.time()
    slog(f"▶ {name}...")
    try:
        yield
    except Exception as e:
        slog(f"✗ {name} — LỖI sau {time.time() - t:.1f}s: {str(e)[:160]}")
        raise
    else:
        slog(f"✓ {name} xong ({time.time() - t:.1f}s)")


def run_ffmpeg_logged(cmd, label: str, total_sec: float = 0.0, heartbeat: float = 6.0):
    """
    Chạy ffmpeg và báo tiến độ mỗi ~6 giây ("Render cuối: 45% ..."), để biết đang chạy chứ không treo.
    Ném subprocess.CalledProcessError nếu ffmpeg lỗi (giống subprocess.run(check=True)).
    """
    cmd = list(cmd)
    if "-progress" not in cmd:
        try:
            pos = cmd.index("-y") + 1
        except ValueError:
            pos = 1
        cmd[pos:pos] = ["-progress", "pipe:1", "-nostats"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")

    err_tail = []

    def _drain_err():
        for ln in proc.stderr:
            err_tail.append(ln)
            if len(err_tail) > 40:
                del err_tail[0]

    threading.Thread(target=_drain_err, daemon=True).start()

    t0 = time.time()
    last_log = t0
    out_s = 0.0
    speed = ""
    for ln in proc.stdout:
        ln = ln.strip()
        if ln.startswith("out_time_ms="):
            try:
                out_s = int(ln.split("=", 1)[1]) / 1_000_000
            except ValueError:
                pass
        elif ln.startswith("speed="):
            speed = ln.split("=", 1)[1].strip()
        now = time.time()
        if now - last_log >= heartbeat:
            last_log = now
            if total_sec > 0:
                pct = max(0, min(99, int(out_s / total_sec * 100)))
                slog(f"   ⏳ {label}: {pct}% ({out_s:.0f}s/{total_sec:.0f}s video) tốc độ {speed or '?'} — đã chạy {now - t0:.0f}s")
            else:
                slog(f"   ⏳ {label}: đang chạy {now - t0:.0f}s")
    proc.wait()
    if proc.returncode != 0:
        raise subprocess.CalledProcessError(proc.returncode, cmd, output=None, stderr="".join(err_tail))
    return proc


def timed_step(name: str, fn, *args, **kwargs):
    """Gọi fn(*args, **kwargs) và tự ghi 'bắt đầu / xong kèm số giây / lỗi' cho bước `name`."""
    with slog_step(name):
        return fn(*args, **kwargs)
