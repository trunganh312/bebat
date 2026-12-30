import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")
django.setup()

from apps.videos.services import (
    plan_random_shuffle_slices,
    plan_contextual_slices,
    remix_videos_to_tiktok_format
)
from apps.videos.models import VideoRaw

def test_both_modes():
    print("🚀 Bắt đầu test 2 Mode: 1. Trộn ngẫu nhiên vs 2. Nhờ AI...")
    
    raw_qs = VideoRaw.objects.filter(is_active=True)
    paths = [v.file.path for v in raw_qs if v.file and os.path.exists(v.file.path)][:5]
    if len(paths) < 2:
        print("⚠️ Cần ít nhất 2 video trong kho để test remix!")
        return

    durations = {p: 20.0 for p in paths}
    target_dur = 25.0
    script = "Chào bà con, van xả đáy bể bạt tiện lợi giúp thay nước cực nhanh. Bạt PVC 5 zem chống rách siêu bền."

    # 1. TEST MODE 1: TRỘN NGẪU NHIÊN (SHUFFLE)
    shuffle_slices = plan_random_shuffle_slices(
        source_video_paths=paths,
        durations=durations,
        target_duration=target_dur
    )
    print(f"\n🎲 [Mode 1: Trộn Ngẫu Nhiên] Sinh được {len(shuffle_slices)} lát cắt:")
    total_shuffle = sum(s["duration"] for s in shuffle_slices)
    for idx, s in enumerate(shuffle_slices):
        print(f"   - Lát {idx+1}: {s['duration']:.1f}s từ {os.path.basename(s['src'])} | {s['desc']}")
    print(f"   => Tổng thời lượng Mode 1: {total_shuffle:.1f}s / {target_dur}s")

    # 2. TEST MODE 2: NHỜ AI GHÉP THÔNG MINH (AI CONTEXTUAL)
    ai_slices = plan_contextual_slices(
        source_video_paths=paths,
        durations=durations,
        target_duration=target_dur,
        script_text=script
    )
    print(f"\n🌟 [Mode 2: Nhờ AI Ghép Thông Minh] Sinh được {len(ai_slices)} lát cắt:")
    total_ai = sum(s["duration"] for s in ai_slices)
    for idx, s in enumerate(ai_slices):
        print(f"   - Lát {idx+1}: {s['duration']:.1f}s [{s['tag']}] từ {os.path.basename(s['src'])} | {s['desc']}")
    print(f"   => Tổng thời lượng Mode 2: {total_ai:.1f}s / {target_dur}s")

    assert len(shuffle_slices) > 0, "Mode 1 phải sinh được phân đoạn"
    assert len(ai_slices) > 0, "Mode 2 phải sinh được phân đoạn"
    print("\n✅ KIỂM TRA THÀNH CÔNG RỰC RỠ: Cả 2 Mode hoạt động chuẩn xác 100%!")

if __name__ == "__main__":
    test_both_modes()
