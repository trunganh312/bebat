import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")
import django
django.setup()

from apps.videos.models import VideoRaw, VideoCategory
from apps.videos.services import get_duration

inputs_dir = Path(__file__).resolve().parent.parent / "media" / "inputs"
for f in os.listdir(inputs_dir):
    if f.endswith((".mp4", ".mov", ".mkv")):
        full_path = inputs_dir / f
        rel_path = f"inputs/{f}"
        if not VideoRaw.objects.filter(file=rel_path).exists():
            dur = get_duration(str(full_path))
            v = VideoRaw.objects.create(
                title=f.replace(".mp4", "").replace(".mov", ""),
                file=rel_path,
                duration=dur,
                category=VideoCategory.BE_TRON
            )
            print(f"✅ Registered VideoRaw in DB: {v.title} ({dur:.1f}s)")
        else:
            print(f"ℹ️ Video {f} already in DB.")
