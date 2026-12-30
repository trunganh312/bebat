"""
Xóa bản ghi video thì xóa luôn FILE trong thư mục media (video, audio, ảnh bìa).
Chạy ở mọi đường xóa (nút xóa, xóa hàng loạt, xóa dây chuyền khi xóa shop, queryset.delete()...), không chỉ trong view.
An toàn: chỉ xóa file nằm trong MEDIA_ROOT và không còn bản ghi nào khác dùng chung file đó.
"""
import os
import logging

from django.conf import settings
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import VideoRaw, VideoRendered

logger = logging.getLogger(__name__)


def _inside_media(path: str) -> bool:
    try:
        root = os.path.realpath(str(settings.MEDIA_ROOT))
        return os.path.realpath(path).startswith(root + os.sep)
    except Exception:
        return False


def _still_referenced(path: str) -> bool:
    norm = os.path.normpath(path)
    for model, fields in ((VideoRaw, ["file"]), (VideoRendered, ["file", "audio_file", "cover_image"])):
        for field in fields:
            for name in model.objects.exclude(**{field: ""}).exclude(**{f"{field}__isnull": True}).values_list(field, flat=True):
                try:
                    if os.path.normpath(os.path.join(str(settings.MEDIA_ROOT), name)) == norm:
                        return True
                except Exception:
                    continue
    return False


def _remove(field_file):
    if not field_file:
        return
    try:
        path = field_file.path
    except Exception:
        return
    if not path or not _inside_media(path) or not os.path.isfile(path):
        return
    if _still_referenced(path):
        return
    try:
        os.remove(path)
    except OSError as e:
        logger.warning(f"Không xóa được file {path}: {e}")
        return
    # file mô tả đi kèm giọng đọc (voice_xxx.mp3 -> voice_xxx.json)
    if path.lower().endswith(".mp3"):
        side = os.path.splitext(path)[0] + ".json"
        try:
            if os.path.isfile(side):
                os.remove(side)
        except OSError:
            pass
    # dọn thư mục rỗng (loại/ngày/shop) nằm dưới media/shops để không để lại thư mục trống
    try:
        shops_root = os.path.realpath(os.path.join(str(settings.MEDIA_ROOT), "shops"))
        d = os.path.dirname(os.path.realpath(path))
        while d.startswith(shops_root + os.sep) and not os.listdir(d):
            os.rmdir(d)
            d = os.path.dirname(d)
    except Exception:
        pass


@receiver(post_delete, sender=VideoRaw)
def delete_raw_files(sender, instance, **kwargs):
    _remove(instance.file)


@receiver(post_delete, sender=VideoRendered)
def delete_rendered_files(sender, instance, **kwargs):
    _remove(instance.file)
    _remove(instance.audio_file)
    _remove(instance.cover_image)
    # khung hình mẫu dùng cho xem trước kiểu ảnh bìa
    try:
        sample = os.path.join(str(settings.MEDIA_ROOT), "covers", "_frames", f"{str(instance.id)[:8]}.jpg")
        if os.path.isfile(sample):
            os.remove(sample)
    except Exception:
        pass
