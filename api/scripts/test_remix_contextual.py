import os
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")

import django
django.setup()

from apps.videos.models import VideoRaw
from apps.videos.services import remix_videos_to_tiktok_format, generate_tts_audio, get_duration

# Lấy 2 video trong kho
raws = list(VideoRaw.objects.filter(is_active=True).exclude(file="")[:3])
raw_paths = [r.file.path for r in raws if os.path.exists(r.file.path)]

print(f"Testing with {len(raw_paths)} videos:")
for r in raws:
    print(f" - {r.title} (Status: {r.analyzed_status}, Score: {r.quality_score})")

sample_script = (
    "Đừng dại xây hồ xi măng tốn kém hàng chục triệu! "
    "Xem ngay đàn ốc nhồi bơi lội dày đặc trong bể bạt PVC xanh bộ đội 5 zem này nhé. "
    "Mỗi lần thay nước bà con chỉ cần 30 giây rút nhẹ rốn xả đáy là cặn bẩn trôi sạch bóng. "
    "Chất liệu bạt PVC 2 lớp siêu dày dặn, dẻo dai chịu lực chống rách cực tốt. "
    "Bà con nhấp ngay vào giỏ hàng góc dưới video để đặt mua trực tiếp tận xưởng Trọng Trung nhé!"
)

with tempfile.TemporaryDirectory() as td:
    temp_audio = os.path.join(td, "test_audio.mp3")
    print("Generating TTS audio...")
    generate_tts_audio(sample_script, "vi-VN-NamMinhNeural", temp_audio)
    audio_dur = get_duration(temp_audio)
    print(f"Audio generated: {audio_dur:.1f}s")

    out_video = os.path.join(td, "test_remix.mp4")
    print("\nStarting Contextual Smart Remixing...")
    ok, msg, slices_cnt = remix_videos_to_tiktok_format(
        source_video_paths=raw_paths,
        audio_path=temp_audio,
        target_duration=audio_dur,
        output_path=out_video,
        script_text=sample_script
    )

    print("\nResult:")
    print("Success:", ok)
    print("Message:", msg)
    print("Slices count:", slices_cnt)
    if ok and os.path.exists(out_video):
        print(f"Output video size: {os.path.getsize(out_video) / (1024*1024):.2f}MB, duration: {get_duration(out_video):.1f}s")
