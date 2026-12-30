import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")

import django
django.setup()

from apps.videos.models import VideoRaw
from apps.videos.scene_inspector import analyze_raw_video

# Đảm bảo có ít nhất 2 video đã phân tích
raws = list(VideoRaw.objects.filter(is_active=True).exclude(file="")[:3])
print(f"Checking {len(raws)} videos...")
for r in raws:
    if r.analyzed_status != "COMPLETED":
        print("Analyzing:", r.title)
        analyze_raw_video(r)
    else:
        print("Already analyzed:", r.title, "Score:", r.quality_score)

print("\n--- TEST SCRIPT SCENE MATCHING ---")
sample_script = (
    "Đừng dại xây hồ xi măng tốn kém hàng chục triệu! "
    "Xem ngay đàn ốc nhồi bơi lội dày đặc trong bể bạt PVC xanh bộ đội 5 zem này nhé. "
    "Mỗi lần thay nước bà con chỉ cần 30 giây rút nhẹ rốn xả đáy là cặn bẩn trôi sạch bóng. "
    "Chất liệu bạt PVC 2 lớp siêu dày dặn, dẻo dai chịu lực chống rách cực tốt. "
    "Nhấp ngay giỏ hàng góc dưới video để đặt mua trực tiếp tận xưởng Trọng Trung nhé!"
)

# Test logic matching
words = sample_script.split()
duration = 35.0
words_per_sec = len(words) / duration
print(f"Total words: {len(words)}, Target duration: {duration}s (~{words_per_sec:.2f} w/s)")

cur_time = 0.0
step_idx = 0
while cur_time < duration:
    slice_dur = 4.5 if cur_time == 0 else 5.0
    w_start = int(cur_time * words_per_sec)
    w_end = int((cur_time + slice_dur) * words_per_sec)
    seg_text = " ".join(words[w_start:w_end])
    print(f"[{cur_time:.1f}s -> {cur_time + slice_dur:.1f}s] Script: '{seg_text}'")
    cur_time += slice_dur
    step_idx += 1
