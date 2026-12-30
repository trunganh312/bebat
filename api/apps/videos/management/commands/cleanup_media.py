import os

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.videos.models import VideoRaw, VideoRendered


class Command(BaseCommand):
    help = "Liệt kê (và tùy chọn xóa) FILE MỒ CÔI trong media/ — file video/audio/ảnh bìa không còn bản ghi nào trong DB."

    def add_arguments(self, parser):
        parser.add_argument("--delete", action="store_true", help="Xóa thật các file mồ côi (mặc định chỉ liệt kê)")

    def handle(self, *args, **opts):
        root = str(settings.MEDIA_ROOT)
        ref = set()
        for v in VideoRaw.objects.all():
            if v.file:
                ref.add(os.path.normpath(v.file.path))
        for v in VideoRendered.objects.all():
            for f in (v.file, v.audio_file, v.cover_image):
                if f:
                    ref.add(os.path.normpath(f.path))

        skip_parts = (os.sep + "covers" + os.sep + "_frames" + os.sep, os.sep + "fonts" + os.sep, os.sep + "tts" + os.sep)
        orphans, total = [], 0
        for d, _, files in os.walk(root):
            for fn in files:
                if fn == ".keep":
                    continue
                p = os.path.normpath(os.path.join(d, fn))
                if p in ref or any(part in p for part in skip_parts):
                    continue
                orphans.append((p, os.path.getsize(p)))
                total += os.path.getsize(p)

        for p, sz in orphans[:200]:
            self.stdout.write(f"  {os.path.relpath(p, root)}  ({sz / 1e6:.1f} MB)")
        self.stdout.write(self.style.WARNING(f"File mồ côi: {len(orphans)} file, {total / 1e6:.0f} MB"))
        if not opts["delete"]:
            self.stdout.write("Chạy lại với --delete để xóa thật.")
            return
        removed = 0
        for p, _ in orphans:
            try:
                os.remove(p)
                removed += 1
            except OSError:
                pass
        # dọn thư mục rỗng
        for d, dirs, files in os.walk(root, topdown=False):
            if d != root and not os.listdir(d):
                try:
                    os.rmdir(d)
                except OSError:
                    pass
        self.stdout.write(self.style.SUCCESS(f"Đã xóa {removed} file ({total / 1e6:.0f} MB)."))
