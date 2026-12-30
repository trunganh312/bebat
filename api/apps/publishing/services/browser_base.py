import os
import re
import logging
import threading
from contextlib import contextmanager
from typing import Optional

logger = logging.getLogger(__name__)

_PROFILE_LOCKS: dict = {}
_PROFILE_LOCKS_GUARD = threading.Lock()


@contextmanager
def profile_lock(profile_dir: str):
    """Mỗi thư mục profile chỉ cho 1 trình duyệt chạy tại 1 thời điểm: các lần đăng cùng shop xếp hàng lần lượt
    (Chromium không cho 2 tiến trình dùng chung 1 profile)."""
    with _PROFILE_LOCKS_GUARD:
        lock = _PROFILE_LOCKS.setdefault(profile_dir, threading.Lock())
    with lock:
        yield


class BrowserAutomatorBase:
    """Nền tảng chung cho các bộ tự động hóa trình duyệt: mỗi shop 1 thư mục profile riêng, ưu tiên Chrome/Edge có sẵn."""

    PROFILES_ROOT = os.path.expanduser("~/.bebat/profiles")

    def __init__(self, headless: bool = True, browser_channel: Optional[str] = None, profile_key: str = "default", root: Optional[str] = None):
        self.headless = headless
        self.browser_channel = browser_channel
        safe_key = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(profile_key or "default")).strip("._") or "default"
        self.profile_dir = os.path.join(root or self.PROFILES_ROOT, safe_key)

    async def _open_context(self, p, headless: bool):
        """Mở trình duyệt với profile riêng của shop. Trả (context, lỗi). Ưu tiên Chrome/Edge có sẵn trên máy."""
        os.makedirs(self.profile_dir, exist_ok=True)
        channels = []
        for ch in (self.browser_channel, "chrome", "msedge", None):
            if ch not in channels:
                channels.append(ch)
        errors = []
        for channel in channels:
            try:
                kwargs = dict(
                    headless=headless,
                    locale="en-US",
                    viewport={"width": 1440, "height": 960},
                    args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
                )
                if channel:
                    kwargs["channel"] = channel
                context = await p.chromium.launch_persistent_context(self.profile_dir, **kwargs)
                logger.info(f"Đã mở trình duyệt: {channel or 'Chromium đi kèm Playwright'}")
                return context, ""
            except Exception as ex_launch:
                errors.append(f"{channel or 'chromium'}: {str(ex_launch).splitlines()[0]}")
        return None, "Không mở được trình duyệt (cần cài Google Chrome hoặc Microsoft Edge). Chi tiết: " + " | ".join(errors)
