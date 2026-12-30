"""Lập kế hoạch và chạy canvas: node nào đủ đầu vào thì chạy, các nhánh chạy song song."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import uuid
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import timedelta
from decimal import Decimal

from django.db import connection
from django.db.models import Sum
from django.utils import timezone

from apps.core.ai_client import get_ffmpeg_bin
from apps.core.models import get_dynamic_constant

from . import providers
from .catalog import MODELS, VIDEO_MODELS, default_model, node_cost
from .models import AIAsset, AINodeRun, AIWorkflowRun, asset_upload_to

DAILY_LIMIT_KEY = "AI_VIDEO_DAILY_LIMIT_VND"
DEFAULT_DAILY_LIMIT = "50000"
NODE_TYPES = ("image", "compose", "video", "merge")
MAX_COMPOSE_INPUTS = 6
RESUME_WINDOW = timedelta(hours=24)
MAX_PARALLEL = 5
MAX_SPEECH_WORDS = 28   # nhiều hơn thì người trong clip 8 giây nói không kịp

_start_lock = threading.Lock()
_active_runs = set()

Status = AINodeRun.Status


class GraphError(ValueError):
    """Canvas chưa hợp lệ; nội dung hiện thẳng cho người dùng."""

    def __init__(self, message, node_id=None):
        super().__init__(message)
        self.node_id = node_id


# ---------------------------------------------------------------- tiền

def vnd(amount) -> str:
    return f"{int(amount):,}đ".replace(",", ".")


def daily_limit() -> Decimal:
    return Decimal(str(get_dynamic_constant(DAILY_LIMIT_KEY, DEFAULT_DAILY_LIMIT)))


def spent_today() -> Decimal:
    """Tính cả các node đang chờ chạy (giữ chỗ), chung cho mọi shop vì dùng chung một key."""
    start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    return AINodeRun.objects.filter(is_mock=False, created_at__gte=start).aggregate(s=Sum("cost"))["s"] or Decimal("0")


# ---------------------------------------------------------------- canvas

def _clean_node(raw) -> dict:
    data = dict(raw.get("data") or {})
    kind = raw["type"]
    if kind in ("compose", "video"):
        data["model"] = data.get("model") if data.get("model") in MODELS[kind] else default_model(kind)
        data["prompt"] = str(data.get("prompt") or "").strip()[:2500]
    if kind == "video":
        durations = VIDEO_MODELS[data["model"]]["durations"]
        data["duration"] = data.get("duration") if data.get("duration") in durations else durations[0]
        talks = VIDEO_MODELS[data["model"]].get("talks")
        data["speech"] = " ".join(str(data.get("speech") or "").split())[:400] if talks else ""
        data["speaker"] = data.get("speaker") if data.get("speaker") in providers.VOICES else "nam"
    return {"id": str(raw["id"]), "type": kind, "data": data}


def parse_graph(graph) -> tuple:
    """Trả (nodes theo id, danh sách id đầu vào của từng node, thứ tự chạy)."""
    nodes = {str(n["id"]): _clean_node(n) for n in graph.get("nodes") or [] if n.get("type") in NODE_TYPES}
    inputs = {nid: [] for nid in nodes}
    for e in graph.get("edges") or []:
        s, t = str(e.get("source")), str(e.get("target"))
        if s in nodes and t in nodes and s not in inputs[t]:
            inputs[t].append(s)
    for nid, node in nodes.items():
        if node["type"] == "merge":
            wanted = node["data"].get("order") or []
            inputs[nid].sort(key=lambda i: wanted.index(i) if i in wanted else len(wanted))
    order, state = [], {}

    def visit(nid):
        if state.get(nid) == 1:
            raise GraphError("Các node đang nối thành vòng tròn, hãy bỏ bớt một dây.", nid)
        if state.get(nid) == 2:
            return
        state[nid] = 1
        for i in inputs[nid]:
            visit(i)
        state[nid] = 2
        order.append(nid)

    for nid in nodes:
        visit(nid)
    return nodes, inputs, order


def _check_node(node, input_nodes):
    nid, kind, data = node["id"], node["type"], node["data"]
    kinds = [n["type"] for n in input_nodes]
    if kind == "image":
        if not data.get("asset_id"):
            raise GraphError("Có node ảnh chưa chọn ảnh.", nid)
    elif kind == "compose":
        if not kinds or any(k not in ("image", "compose") for k in kinds):
            raise GraphError("Node ghép ảnh cần nối từ ít nhất một ảnh.", nid)
        if len(kinds) > MAX_COMPOSE_INPUTS:
            raise GraphError(f"Node ghép ảnh nhận tối đa {MAX_COMPOSE_INPUTS} ảnh.", nid)
    elif kind == "video":
        if len(kinds) != 1 or kinds[0] not in ("image", "compose"):
            raise GraphError("Node tạo clip cần nối từ đúng một ảnh.", nid)
    elif not kinds or any(k != "video" for k in kinds):
        raise GraphError("Node ghép video cần nối từ ít nhất một clip.", nid)
    if kind in ("compose", "video") and len(data["prompt"]) < 3:
        raise GraphError("Có node chưa nhập mô tả cho AI.", nid)
    if kind == "video" and len(data["speech"].split()) > MAX_SPEECH_WORDS:
        raise GraphError(f"Lời người nói dài quá {MAX_SPEECH_WORDS} từ, nói không kịp trong một clip.", nid)


def _signature(node, input_asset_ids, is_mock) -> str:
    data = node["data"]
    fields = {
        "compose": ("model", "prompt"),
        "video": ("model", "prompt", "duration"),
        "merge": ("script", "voice", "enable_sub"),
    }[node["type"]]
    payload = [node["type"], bool(is_mock), {f: data.get(f) for f in fields}, [str(i) for i in input_asset_ids]]
    if data.get("speech"):   # clip không có lời giữ nguyên dấu vân tay cũ
        payload.append([data["speech"], data["speaker"]])
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def _finished_run(profile, workflow, node_id, signature):
    return AINodeRun.objects.filter(
        profile=profile, workflow=workflow, node_id=node_id, signature=signature,
        status=Status.COMPLETED, output__isnull=False,
    ).select_related("output").first()


def _resumable_run(profile, workflow, node_id, signature):
    prev = AINodeRun.objects.filter(
        profile=profile, workflow=workflow, node_id=node_id, signature=signature, is_mock=False,
        created_at__gte=timezone.now() - RESUME_WINDOW,
    ).first()
    return prev if prev and prev.status == Status.INTERRUPTED and prev.provider_request.get("request_id") else None


def build_plan(workflow, is_mock, target=None, force=(), images_only=False) -> dict:
    """
    Tính node nào phải chạy, node nào dùng lại kết quả cũ, và tổng tiền.
    target: chỉ chạy tới node này. images_only: chỉ tạo ảnh, để duyệt trước khi trả tiền làm clip. force: node muốn tạo lại dù đầu vào không đổi.
    """
    nodes, inputs, order = parse_graph(workflow.graph or {})
    for nid, node in nodes.items():
        if node["type"] == "merge":
            node["data"]["speeches"] = [nodes[i]["data"].get("speech") or "" for i in inputs[nid]]
    if target or images_only:
        if target and target not in nodes:
            raise GraphError("Không tìm thấy node cần chạy.")
        wanted, stack = set(), [target] if target else [nid for nid in nodes if nodes[nid]["type"] == "compose"]
        while stack:
            nid = stack.pop()
            if nid not in wanted:
                wanted.add(nid)
                stack.extend(inputs[nid])
    else:
        wanted = {nid for nid in nodes if nodes[nid]["type"] != "image" or any(nid in i for i in inputs.values())}
    order = [nid for nid in order if nid in wanted]
    if not any(nodes[nid]["type"] != "image" for nid in order):
        raise GraphError("Canvas chưa có node nào để chạy.")

    image_ids = [nodes[n]["data"].get("asset_id") for n in order if nodes[n]["type"] == "image"]
    images = {str(a.id): a for a in AIAsset.objects.filter(
        profile=workflow.profile, kind="image", id__in=[i for i in image_ids if _is_uuid(i)])}
    outputs, to_run, reused, cost = {}, [], [], Decimal("0")
    for nid in order:
        node = nodes[nid]
        _check_node(node, [nodes[i] for i in inputs[nid]])
        if node["type"] == "image":
            asset = images.get(str(node["data"]["asset_id"]))
            if not asset:
                raise GraphError("Ảnh của một node không còn nữa, hãy chọn lại.", nid)
            outputs[nid] = asset
            continue
        resumable = None
        if all(i in outputs for i in inputs[nid]) and nid not in force:
            sig = _signature(node, [outputs[i].id for i in inputs[nid]], is_mock)
            done = _finished_run(workflow.profile, workflow, nid, sig)
            if done:
                outputs[nid] = done.output
                reused.append(done.id)
                continue
            resumable = None if is_mock else _resumable_run(workflow.profile, workflow, nid, sig)
        price = Decimal("0") if is_mock or resumable else node_cost(node)
        to_run.append({"node_id": nid, "cost": price})
        cost += price
    return {"nodes": nodes, "inputs": inputs, "outputs": outputs, "to_run": to_run, "reused": reused, "cost": cost}


def _is_uuid(value) -> bool:
    try:
        uuid.UUID(str(value))
        return True
    except ValueError:
        return False


# ---------------------------------------------------------------- chạy

def sweep_interrupted(workflow):
    """App bị tắt giữa chừng thì run còn ghi 'đang chạy' dù không còn luồng nào chạy nó."""
    stale = [r for r in workflow.runs.filter(status__in=AIWorkflowRun.ACTIVE) if r.id not in _active_runs]
    for run in stale:
        run.node_runs.filter(status=Status.PENDING).update(status=Status.SKIPPED, cost=0, message="App bị tắt trước khi chạy")
        run.node_runs.filter(status=Status.RUNNING).update(status=Status.INTERRUPTED, message="App bị tắt giữa chừng. Chạy lại để lấy tiếp.")
        AIWorkflowRun.objects.filter(id=run.id).update(status=AIWorkflowRun.Status.INTERRUPTED)


def start_run(workflow, is_mock, target=None, force=(), approved_cost=None, images_only=False):
    with _start_lock:
        sweep_interrupted(workflow)
        if workflow.runs.filter(status__in=AIWorkflowRun.ACTIVE).exists():
            raise GraphError("Canvas này đang chạy, hãy đợi xong hoặc bấm Dừng.")
        plan = build_plan(workflow, is_mock, target, force, images_only)
        if not is_mock:
            for item in plan["to_run"]:
                node = plan["nodes"][item["node_id"]]
                if node["type"] in MODELS and not providers.is_ready(providers.model_of(node)["provider"]):
                    name = providers.PROVIDER_NAMES[providers.model_of(node)["provider"]]
                    raise GraphError(f"Chưa có key {name} cho model đang chọn ở ô này.", node["id"])
            if approved_cost is None or plan["cost"] > approved_cost:
                raise GraphError(f"Giá dự kiến là {vnd(plan['cost'])}, cần xác nhận lại trước khi chạy.")
            left = daily_limit() - spent_today()
            if plan["cost"] > left:
                raise GraphError(f"Lần chạy này {vnd(plan['cost'])} vượt hạn mức hôm nay (còn {vnd(max(left, Decimal(0)))}).")
        # kết quả dùng lại phải là kết quả đang hiện trên canvas, kể cả khi sau nó từng có lần chạy khác
        AINodeRun.objects.filter(id__in=plan["reused"]).update(updated_at=timezone.now())
        if not plan["to_run"]:
            return None
        run = AIWorkflowRun.objects.create(workflow=workflow, is_mock=is_mock, estimated_cost=plan["cost"])
        records = {
            item["node_id"]: AINodeRun.objects.create(
                profile=workflow.profile, workflow=workflow, run=run,
                node_id=item["node_id"], is_mock=is_mock, cost=item["cost"],
            )
            for item in plan["to_run"]
        }
        _active_runs.add(run.id)
    threading.Thread(target=_run_plan, args=(run, plan, records), daemon=True, name=f"aistudio-{run.id}").start()
    return run


def _run_plan(run, plan, records):
    outputs, inputs = dict(plan["outputs"]), plan["inputs"]
    waiting, failed, running = list(records), set(), {}

    def should_cancel():
        return AIWorkflowRun.objects.filter(id=run.id, status=AIWorkflowRun.Status.CANCELLING).exists()

    try:
        with ThreadPoolExecutor(max_workers=MAX_PARALLEL) as pool:
            while waiting or running:
                cancelled = should_cancel()
                for nid in list(waiting):
                    if cancelled or any(i in failed for i in inputs[nid]):
                        waiting.remove(nid)
                        failed.add(nid)
                        _finish(records[nid], Status.SKIPPED, "Đã dừng" if cancelled else "Bỏ qua vì node phía trước lỗi", refund=True)
                    elif all(i in outputs for i in inputs[nid]):
                        waiting.remove(nid)
                        job = pool.submit(_execute, run, plan["nodes"][nid], records[nid], [outputs[i] for i in inputs[nid]], should_cancel)
                        running[job] = nid
                if running:
                    done, _ = wait(running, timeout=2, return_when=FIRST_COMPLETED)
                    for job in done:
                        nid = running.pop(job)
                        asset = job.result()
                        if asset:
                            outputs[nid] = asset
                        else:
                            failed.add(nid)
        S = AIWorkflowRun.Status
        final = S.CANCELLED if should_cancel() else S.FAILED if failed else S.COMPLETED
        AIWorkflowRun.objects.filter(id=run.id).update(status=final, updated_at=timezone.now())
    finally:
        _active_runs.discard(run.id)
        connection.close()


def _finish(record, status, message="", refund=False, output=None):
    record.status, record.message = status, message[:500]
    if refund:
        record.cost = Decimal("0")
    if output:
        record.output = output
    record.save()


def _execute(run, node, record, input_assets, should_cancel):
    """Chạy một node. Trả AIAsset nếu thành công, None nếu không (lý do nằm trong record)."""
    dest = None
    try:
        record.signature = _signature(node, [a.id for a in input_assets], run.is_mock)
        record.status, record.message = Status.RUNNING, "Đang gửi yêu cầu..."
        # tìm trước khi lưu, vì lưu xong thì chính record này là bản mới nhất
        previous = None if run.is_mock else _resumable_run(record.profile, record.workflow, record.node_id, record.signature)
        record.save()

        is_image = node["type"] == "compose"
        paths = [a.file.path for a in input_assets]
        asset = AIAsset(profile=record.profile, kind="image" if is_image else "video", is_generated=True, is_mock=run.is_mock)
        asset.file.name = asset_upload_to(asset, f"{node['type']}_{uuid.uuid4().hex[:12]}.{'png' if is_image else 'mp4'}")
        dest = asset.file.path
        os.makedirs(os.path.dirname(dest), exist_ok=True)

        def on_status(text):
            AINodeRun.objects.filter(id=record.id).update(message=text)

        if node["type"] == "merge":
            on_status("Đang ghép clip...")
            speeches = node["data"]["speeches"]
            if run.is_mock and any(speeches) and not str(node["data"].get("script") or "").strip():
                # clip giả lập không có tiếng: đọc tạm lời thoại bằng giọng của shop để nghe thử nhịp
                node = {**node, "data": {**node["data"], "script": "\n".join(s for s in speeches if s)}}
            asset.duration = merge_clips(node, paths, dest, record.profile, on_status)
        elif run.is_mock:
            on_status("Đang giả lập...")
            providers.mock_generate(node, paths, dest)
        elif not providers.is_queued(node):
            on_status("AI đang vẽ...")
            if should_cancel():
                raise providers.Cancelled()
            providers.apivn_image(node, paths, dest)
        else:
            if previous and record.cost == 0:
                record.provider_request = previous.provider_request
            else:
                if record.cost < node_cost(node):
                    raise providers.ProviderError("Không còn lấy lại được kết quả cũ. Hãy chạy lại node này.")
                if should_cancel():
                    raise providers.Cancelled()
                record.provider_request = providers.submit(node, paths)
            record.save()
            providers.fetch(record.provider_request, dest, should_cancel, on_status)
        if node["type"] == "video":
            from apps.videos.services import get_duration
            asset.duration = get_duration(dest)
        asset.save()
        _finish(record, Status.COMPLETED, output=asset)
        return asset
    except providers.StillPending as e:
        _finish(record, Status.INTERRUPTED, str(e))
    except providers.Cancelled:
        if record.provider_request.get("provider") == "apivn":
            # apivn.vn không cho hủy: clip vẫn được làm và đã tính tiền, nên lần sau lấy về dùng
            _finish(record, Status.INTERRUPTED, "Đã dừng chờ. Chạy lại để lấy clip đã trả tiền.")
        else:
            # đã gửi đi thì giữ nguyên chi phí: fal có thể vẫn tính tiền
            _finish(record, Status.SKIPPED, "Đã dừng", refund=not record.provider_request)
    except providers.ProviderError as e:
        _finish(record, Status.FAILED, str(e), refund=True)
    except subprocess.CalledProcessError as e:
        tail = (e.stderr or b"").decode("utf-8", "ignore").strip().splitlines()[-1:]
        _finish(record, Status.FAILED, f"ffmpeg lỗi: {tail[0] if tail else e}", refund=not record.provider_request)
    except Exception as e:
        _finish(record, Status.FAILED, f"{type(e).__name__}: {e}", refund=not record.provider_request)
    finally:
        connection.close()
    if dest and os.path.exists(dest):
        os.remove(dest)
    return None


def _voice_lines(lines, voice, speed, tmp, on_status) -> list:
    """Tạo giọng cho từng đoạn. Trả [(file, mốc câu, số giây)]."""
    from apps.videos.services import generate_tts_audio_with_alignment

    out = []
    for i, line in enumerate(lines):
        on_status(f"Đang tạo giọng đọc {i + 1}/{len(lines)}...")
        out.append(generate_tts_audio_with_alignment(line, voice, os.path.join(tmp, f"voice{i}.mp3"), speed=speed))
    return out


def _probe_sound(path) -> str:
    """Thông tin ffmpeg đọc được về tiếng của clip; rỗng nếu clip không có tiếng."""
    out = subprocess.run([get_ffmpeg_bin(), "-hide_banner", "-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True, errors="ignore").stderr
    return out if "Audio:" in out else ""


def _speech_spans(path, sound, length) -> list:
    """Các khoảng có tiếng nói trong clip: [(từ giây, đến giây)]."""
    mean = re.search(r"mean_volume: (-?[\d.]+) dB", sound)
    level = max(-50.0, float(mean.group(1)) - 15) if mean else -32.0
    out = subprocess.run([get_ffmpeg_bin(), "-hide_banner", "-i", path, "-vn", "-af", f"silencedetect=noise={level:.1f}dB:d=0.3", "-f", "null", "-"],
                         capture_output=True, text=True, errors="ignore").stderr
    spans, start = [], 0.0
    for kind, at in re.findall(r"silence_(start|end): (-?[\d.]+)", out):
        if kind == "end":
            start = float(at)
        elif float(at) - start > 0.12:
            spans.append((max(0.0, start), float(at)))
            start = length
        else:
            start = length
    if length - start > 0.12:
        spans.append((start, length))
        if len(spans) > 1 and length - start < 0.7:   # tiếng động lẻ ở cuối clip, không phải lời nói
            spans.pop()
    return spans


def _time_phrases(text, spans, offset) -> list:
    """Chia lời theo dấu câu rồi rải lên các khoảng có tiếng nói theo số chữ; chỗ ngắt câu gần chỗ nghỉ hơi thì bám vào đó."""
    phrases = [p.strip() for p in re.split(r"(?<=[.!?,;:])\s+", text) if p.strip()]
    edges = [0.0]   # số giây đã nói tính tới cuối mỗi khoảng
    for a, b in spans:
        edges.append(edges[-1] + b - a)
    letters, done, out, start = sum(len(p) for p in phrases), 0, [], spans[0][0]
    for p in phrases:
        done += len(p)
        spoken = edges[-1] * done / letters
        pause = min(range(1, len(edges)), key=lambda i: abs(edges[i] - spoken))
        if done == letters:
            end = following = spans[-1][1]
        elif pause < len(spans) and abs(edges[pause] - spoken) < 0.45 and spans[pause - 1][1] > start:
            end, following = spans[pause - 1][1], spans[pause][0]
        else:
            i = next(i for i in range(len(spans)) if spoken <= edges[i + 1] + 1e-6)
            end = following = max(start, spans[i][0] + spoken - edges[i])
        end = max(end, start + 0.2)
        out.append({"text": p, "start": offset + start, "duration": end - start, "end": offset + end})
        start = max(following, end)
    return out


def _merge_talking(paths, speeches, dest, enable_sub, on_status) -> float:
    """Nối các clip người nói: giữ tiếng gốc cho khớp miệng, bỏ khoảng lặng thừa hai đầu, phụ đề chạy theo lời."""
    from apps.videos.services import get_duration, replace_audio_in_single_video

    cmd, chain, sentences, total = [get_ffmpeg_bin(), "-y"], [], [], 0.0
    for i, (path, speech) in enumerate(zip(paths, speeches)):
        cmd += ["-i", path]
        length, sound = get_duration(path), _probe_sound(path)
        spans = _speech_spans(path, sound, length) if speech and sound else []
        start, end = (max(0.0, spans[0][0] - 0.25), min(length, spans[-1][1] + 0.6)) if spans else (0.0, length)
        if spans:
            sentences += _time_phrases(speech, spans, total - start)
        chain.append(f"[{i}:v:0]trim={start:.3f}:{end:.3f},setpts=PTS-STARTPTS,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,"
                     f"crop=1080:1920,setsar=1,fps=30,format=yuv420p[v{i}]")
        size = end - start
        source = f"[{i}:a:0]atrim={start:.3f}:{end:.3f},asetpts=PTS-STARTPTS" if sound else "anullsrc=r=44100:cl=stereo"
        level = "loudnorm=I=-16:TP=-1.5:LRA=11," if spans else ""
        chain.append(f"{source},{level}aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{size:.3f},"
                     f"afade=t=in:d=0.05,afade=t=out:st={max(0, size - 0.12):.3f}:d=0.12[a{i}]")
        total += size
    if any(speeches) and not sentences:
        raise RuntimeError("Các clip không có tiếng người nói. Tạo lại clip rồi ghép.")
    chain.append("".join(f"[v{i}][a{i}]" for i in range(len(paths))) + f"concat=n={len(paths)}:v=1:a=1[v][a]")
    with tempfile.TemporaryDirectory(prefix="bebat_canvas_") as tmp:
        joined = os.path.join(tmp, "joined.mp4")
        subprocess.run(cmd + ["-filter_complex", ";".join(chain), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
                              "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", joined], check=True, capture_output=True)
        if not enable_sub:
            shutil.move(joined, dest)
            return get_duration(dest)
        on_status("Đang chạy phụ đề...")
        audio = os.path.join(tmp, "voice.m4a")
        subprocess.run([get_ffmpeg_bin(), "-y", "-i", joined, "-vn", "-c:a", "copy", audio], check=True, capture_output=True)
        ok, msg, _ = replace_audio_in_single_video(joined, audio, total, dest, enable_sub=True,
                                                   script_text=" ".join(s for s in speeches if s), sentences_info=sentences)
        if not ok:
            raise RuntimeError(msg)
        return get_duration(dest)


def merge_clips(node, paths, dest, profile, on_status) -> float:
    """
    Nối clip theo thứ tự, chuẩn 1080x1920. Lời đọc có số dòng bằng số clip thì mỗi dòng nằm đúng clip của nó
    (dòng dài hơn thì clip chạy chậm lại cho vừa); khác số dòng thì đọc liền mạch từ đầu video.
    """
    from apps.videos.services import get_duration, replace_audio_in_single_video

    data = node["data"]
    lines = [line.strip() for line in str(data.get("script") or "").splitlines() if line.strip()]
    if not lines and any(data.get("speeches") or []):
        return _merge_talking(paths, data["speeches"], dest, data.get("enable_sub", True) is not False, on_status)
    with tempfile.TemporaryDirectory(prefix="bebat_canvas_") as tmp:
        lengths = [get_duration(p) for p in paths]
        synced = len(lines) == len(paths)
        voices = []
        if lines:
            voices = _voice_lines(lines if synced else ["\n".join(lines)], data.get("voice") or profile.default_voice,
                                  profile.voice_speed, tmp, on_status)
        targets = [max(v, a + 0.3) for v, (_, _, a) in zip(lengths, voices)] if synced else lengths

        on_status("Đang ghép clip...")
        joined = os.path.join(tmp, "joined.mp4")
        cmd = [get_ffmpeg_bin(), "-y"]
        for p in paths:
            cmd += ["-i", p]
        norm = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p"
        chain = ";".join(f"[{i}:v:0]setpts=(PTS-STARTPTS)*{t / v:.5f},{norm}[v{i}]" for i, (v, t) in enumerate(zip(lengths, targets)))
        chain += ";" + "".join(f"[v{i}]" for i in range(len(paths))) + f"concat=n={len(paths)}:v=1:a=0[v]"
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-filter_complex", chain,
                "-map", "[v]", "-map", f"{len(paths)}:a", "-shortest",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-movflags", "+faststart", joined]
        subprocess.run(cmd, check=True, capture_output=True)
        if not lines:
            shutil.move(joined, dest)
            return get_duration(dest)

        # mỗi đoạn giọng được đệm im lặng cho đủ độ dài clip, rồi nối lại; mốc câu dời theo
        total = max(sum(targets), sum(a for _, _, a in voices))
        slots = targets if synced else [total]
        sentences, offset = [], 0.0
        for (_, marks, _), slot in zip(voices, slots):
            sentences += [{**m, "start": m["start"] + offset, "end": m.get("end", m["start"] + m["duration"]) + offset} for m in marks]
            offset += slot
        audio = os.path.join(tmp, "voice.m4a")
        cmd = [get_ffmpeg_bin(), "-y"]
        for path, _, _ in voices:
            cmd += ["-i", path]
        chain = ";".join(f"[{i}:a:0]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{slot:.3f}[a{i}]" for i, slot in enumerate(slots))
        chain += ";" + "".join(f"[a{i}]" for i in range(len(slots))) + f"concat=n={len(slots)}:v=0:a=1[a]"
        subprocess.run(cmd + ["-filter_complex", chain, "-map", "[a]", "-c:a", "aac", "-b:a", "160k", audio], check=True, capture_output=True)

        on_status("Đang lồng tiếng và phụ đề...")
        ok, msg, _ = replace_audio_in_single_video(
            joined, audio, total, dest, enable_sub=data.get("enable_sub", True) is not False,
            script_text=" ".join(lines), sentences_info=sentences)
        if not ok:
            raise RuntimeError(msg)
        return get_duration(dest)


# ---------------------------------------------------------------- trạng thái cho giao diện

def workflow_state(workflow) -> dict:
    """Kết quả mới nhất và trạng thái của từng node."""
    sweep_interrupted(workflow)
    states = {}
    for r in workflow.node_runs.select_related("output").order_by("updated_at"):
        entry = states.setdefault(r.node_id, {"output": None})
        entry.update(status=r.status, message=r.message, is_mock=r.is_mock)
        if r.output:
            entry["output"] = asset_json(r.output)
    last = workflow.runs.first()
    return {
        "nodes": states,
        "run": {"id": str(last.id), "status": last.status, "is_mock": last.is_mock,
                "active": last.status in AIWorkflowRun.ACTIVE} if last else None,
    }


def asset_json(asset) -> dict:
    return {"id": str(asset.id), "kind": asset.kind, "url": asset.file.url, "is_mock": asset.is_mock, "duration": asset.duration}


def copy_to_library(asset, profile, title, basket=None):
    """Chép clip sang kho sẵn có. Chép chứ không dùng chung file, vì xóa trong kho là xóa luôn file."""
    from apps.videos.models import VideoBasket, VideoRaw, VideoRendered
    from apps.videos.storage_paths import daily_dir

    folder, rel = daily_dir(profile, "inputs" if basket else "outputs")
    name = f"ai_{asset.id.hex[:12]}_{uuid.uuid4().hex[:4]}.mp4"
    shutil.copyfile(asset.file.path, os.path.join(folder, name))
    title = f"[AI] {title}"[:255]
    if basket:
        return VideoRaw.objects.create(
            profile=profile, title=title, file=f"{rel}/{name}", duration=asset.duration, category="OTHER",
            basket_type=basket if basket in VideoBasket.values else VideoBasket.GENERAL)
    return VideoRendered.objects.create(profile=profile, title=title, file=f"{rel}/{name}", duration=asset.duration)
