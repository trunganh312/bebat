"""
Cấu trúc lưu file theo SHOP rồi theo NGÀY:

    media/shops/<ten-shop>/<YYYY-MM-DD>/inputs/    video thô (tải về / upload / clip đã cắt)
    media/shops/<ten-shop>/<YYYY-MM-DD>/outputs/   video thành phẩm
    media/shops/<ten-shop>/<YYYY-MM-DD>/audio/     giọng đọc
    media/shops/<ten-shop>/<YYYY-MM-DD>/covers/    ảnh bìa

File cũ (media/inputs, media/outputs...) vẫn dùng bình thường vì DB lưu đường dẫn đầy đủ.
"""
import os
import re
import unicodedata
from datetime import datetime
from typing import Optional, Tuple

from django.conf import settings

KINDS = ("inputs", "outputs", "audio", "covers")


def shop_folder_name(profile) -> str:
    """Tên thư mục của shop: tên không dấu + 6 ký tự đầu của id (ổn định, không đụng nhau, vẫn đọc được)."""
    if profile is None:
        return "chung"
    name = (getattr(profile, "name", "") or "shop").replace("đ", "d").replace("Đ", "D")
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    name = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-").lower()[:40] or "shop"
    short = str(getattr(profile, "id", "") or "")[:6]
    return f"{name}-{short}" if short else name


def daily_rel_dir(profile, kind: str, when: Optional[datetime] = None) -> str:
    """Đường dẫn tương đối (so với MEDIA_ROOT), dạng POSIX: shops/<shop>/<ngày>/<loại>."""
    if kind not in KINDS:
        raise ValueError(f"kind phải thuộc {KINDS}")
    day = (when or datetime.now()).strftime("%Y-%m-%d")
    return f"shops/{shop_folder_name(profile)}/{day}/{kind}"


def daily_dir(profile, kind: str) -> Tuple[str, str]:
    """Trả (thư mục tuyệt đối đã tạo sẵn, đường dẫn tương đối)."""
    rel = daily_rel_dir(profile, kind)
    abs_dir = os.path.join(str(settings.MEDIA_ROOT), *rel.split("/"))
    os.makedirs(abs_dir, exist_ok=True)
    return abs_dir, rel


def _upload_to(kind: str):
    def fn(instance, filename):
        profile = getattr(instance, "profile", None)
        safe = re.sub(r"[^A-Za-z0-9._-]+", "_", unicodedata.normalize("NFKD", filename.replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode("ascii")) or "file"
        return f"{daily_rel_dir(profile, kind)}/{safe}"
    return fn


# các hàm upload_to có tên cố định để migration tham chiếu được
def raw_upload_to(instance, filename):
    return _upload_to("inputs")(instance, filename)


def rendered_upload_to(instance, filename):
    return _upload_to("outputs")(instance, filename)


def audio_upload_to(instance, filename):
    return _upload_to("audio")(instance, filename)


def cover_upload_to(instance, filename):
    return _upload_to("covers")(instance, filename)
