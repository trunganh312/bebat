"""
Django Command: crawl_similar_videos
Chạy cào video có chọn lọc bằng BrowserSkill kết hợp Relevance Scorer:
Ví dụ:
    python manage.py crawl_similar_videos "bể bạt nuôi lươn" --count 5
    python manage.py crawl_similar_videos "@tongkhobatluoiminhkhang" --count 3 --min-score 50
"""

from django.core.management.base import BaseCommand
from apps.videos.browserskill_crawler import auto_crawl_similar_videos, BrowserSkillScout, VideoRelevanceScorer


class Command(BaseCommand):
    help = "Cào video TikTok thông minh bằng BrowserSkill kèm bộ lọc độ tương đồng với ngành bể bạt."

    def add_arguments(self, parser):
        parser.add_argument("target", type=str, help="Từ khóa tìm kiếm (VD: 'bể bạt nuôi lươn') hoặc kênh đối thủ (@kenh)")
        parser.add_argument("--count", type=int, default=3, help="Số lượng video cần tải về kho (mặc định: 3)")
        parser.add_argument("--min-score", type=float, default=45.0, help="Điểm tương đồng tối thiểu để nhận (mặc định: 45.0)")

    def handle(self, *args, **options):
        target = options["target"]
        count = options["count"]
        min_score = options["min_score"]

        self.stdout.write(self.style.NOTICE(f"🚀 Bắt đầu quét video liên quan tới '{target}' (Chỉ tiêu: {count} clip, Điểm tối thiểu: {min_score})..."))

        scout = BrowserSkillScout()
        if not scout.is_available():
            self.stdout.write(self.style.WARNING("⚠️ Cảnh báo: `bsk` CLI hoặc background daemon chưa sẵn sàng!"))
            self.stdout.write("Gợi ý: Kiểm tra 'bsk status' hoặc 'bsk doctor'.")

        result = auto_crawl_similar_videos(
            target_query_or_channel=target,
            count=count,
            min_score=min_score
        )

        if result["success"]:
            self.stdout.write(self.style.SUCCESS(f"✅ {result['message']}"))
            for v in result.get("videos", []):
                self.stdout.write(f"  - [{v['category']}] {v['title']} (Điểm: {v['score']}) | Keywords: {', '.join(v['matched_keywords'])}")
        else:
            self.stdout.write(self.style.WARNING(f"⚠️ {result['message']}"))
