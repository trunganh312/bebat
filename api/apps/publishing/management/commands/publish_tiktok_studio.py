import os
from django.core.management.base import BaseCommand
from apps.publishing.services.tiktok_studio_automator import TikTokStudioAutomator


class Command(BaseCommand):
    help = "Tự động đăng video lên TikTok Studio bằng Playwright/Browser (có gắn giỏ hàng + lên lịch)"

    def add_arguments(self, parser):
        parser.add_argument("--video", type=str, required=True, help="Đường dẫn file video MP4")
        parser.add_argument("--caption", type=str, default="", help="Nội dung Caption và Hashtags")
        parser.add_argument("--product", type=str, default="Bể bạt", help="Tên hoặc từ khóa sản phẩm giỏ hàng")
        parser.add_argument("--schedule", type=str, default="", help="Thời gian hẹn giờ (định dạng YYYY-MM-DD HH:MM)")
        parser.add_argument("--dry-run", action="store_true", help="Chạy mô phỏng (dừng trước khi bấm xuất bản chính thức)")
        parser.add_argument("--headful", action="store_true", help="Mở cửa sổ trình duyệt để quan sát trực tiếp")

    def handle(self, *args, **options):
        video_path = options["video"]
        caption = options["caption"]
        product = options["product"]
        dry_run = options["dry_run"]
        headful = options["headful"]

        if not os.path.exists(video_path):
            self.stderr.write(self.style.ERROR(f"Không tìm thấy file: {video_path}"))
            return

        schedule_str = options.get("schedule")
        schedule_dt = None
        if schedule_str:
            from django.utils.dateparse import parse_datetime
            from datetime import datetime
            try:
                schedule_dt = parse_datetime(schedule_str) or datetime.strptime(schedule_str, "%Y-%m-%d %H:%M")
            except Exception as e:
                self.stderr.write(self.style.WARNING(f"Không thể đọc định dạng lịch '{schedule_str}': {e}"))

        self.stdout.write(self.style.NOTICE(f"Bắt đầu quy trình tự động hóa TikTok Studio:"))
        self.stdout.write(f" - Video: {video_path}")
        self.stdout.write(f" - Sản phẩm giỏ hàng: {product}")
        if schedule_dt:
            self.stdout.write(f" - Lên lịch trực tiếp trên TikTok: {schedule_dt.strftime('%Y-%m-%d %H:%M')}")
        self.stdout.write(f" - Chế độ mô phỏng (Dry-run): {'BẬT' if dry_run else 'TẮT (Đăng thật)'}")
        self.stdout.write(f" - Headless: {'TẮT (mở cửa sổ)' if headful else 'BẬT (ngầm)'}")

        automator = TikTokStudioAutomator(headless=not headful)
        result = automator.publish(
            video_path=video_path,
            caption=caption or "Bể bạt nuôi lươn không bùn siêu bền giá xưởng #bebat #nuoiluonkhongbun #thuysan",
            product_query=product,
            schedule_datetime=schedule_dt,
            dry_run=dry_run
        )

        if result.get("success"):
            self.stdout.write(self.style.SUCCESS(f"\n{result.get('message')}"))
            if result.get("screenshot"):
                self.stdout.write(f"Ảnh chụp màn hình: {result.get('screenshot')}")
            if result.get("product_title"):
                self.stdout.write(f"Sản phẩm đã gắn: {result.get('product_title')}")
        else:
            self.stderr.write(self.style.ERROR(f"\nThất bại: {result.get('error')}"))
            if result.get("screenshot"):
                self.stderr.write(f"Ảnh lỗi: {result.get('screenshot')}")
