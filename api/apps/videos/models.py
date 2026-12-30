from django.db import models
from .storage_paths import raw_upload_to, rendered_upload_to, audio_upload_to, cover_upload_to
from apps.core.models import TimeStampedModel, UUIDModel

class VideoCategory(models.TextChoices):
    BE_TRON = "BE_TRON", "Bể Bạt Tròn"
    BE_VUONG = "BE_VUONG", "Bể Bạt Chữ Nhật / Vuông"
    NUOI_LUON = "NUOI_LUON", "Nuôi Lươn Không Bùn"
    NUOI_OC = "NUOI_OC", "Nuôi Ốc Nhồi / Ốc Bươu Đen"
    NUOI_CA = "NUOI_CA", "Nuôi Cá Chạch, Cá Trê, Cá Koi"
    QUY_TRINH = "QUY_TRINH", "Quy Trình Lắp Đặt & Xả Đáy"
    OTHER = "OTHER", "Khác"


class VideoBasket(models.TextChoices):
    HOOK = "HOOK", "🔥 Hook (0-3s)"
    EXPERIENCE = "EXPERIENCE", "✨ Trải nghiệm (3-10s)"
    DETAIL = "DETAIL", "🔍 Chi tiết (10-15s)"
    GENERAL = "GENERAL", "📦 Đổ chung 1 Rổ"


class VideoRaw(TimeStampedModel, UUIDModel):
    """Kho video clip gốc / footage thực tế của từng Shop / Môi trường."""
    line = models.ForeignKey(
        "products.ProductLine",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="raw_videos_in_line",
        verbose_name="Dòng sản phẩm",
    )
    profile = models.ForeignKey(
        "core.BrandProfile",
        on_delete=models.CASCADE,
        related_name="raw_videos",
        null=True,
        blank=True,
        verbose_name="Môi trường / Shop sở hữu"
    )
    title = models.CharField(max_length=255, verbose_name="Tên clip")
    file = models.FileField(upload_to=raw_upload_to, verbose_name="Tập tin video")
    duration = models.FloatField(default=0.0, verbose_name="Thời lượng (s)")
    width = models.IntegerField(default=1080, verbose_name="Chiều rộng (px)")
    height = models.IntegerField(default=1920, verbose_name="Chiều cao (px)")
    category = models.CharField(
        max_length=30,
        choices=VideoCategory.choices,
        default=VideoCategory.BE_TRON,
        verbose_name="Phân loại chủ đề"
    )
    basket_type = models.CharField(
        max_length=20,
        choices=VideoBasket.choices,
        default=VideoBasket.GENERAL,
        verbose_name="Rổ cấu trúc (Hook / Trải nghiệm / Chi tiết)"
    )
    srt_transcript = models.TextField(blank=True, default="", verbose_name="Lời thoại / Phụ đề .SRT trích xuất")
    source_url = models.URLField(max_length=500, blank=True, null=True, verbose_name="Link gốc (nếu có)")
    is_active = models.BooleanField(default=True, verbose_name="Đang sử dụng")
    scene_metadata = models.JSONField(default=dict, blank=True, verbose_name="Metadata phân tích phân cảnh AI")
    quality_score = models.FloatField(default=0.0, verbose_name="Điểm chất lượng cảnh quay")
    hook_scene = models.JSONField(default=dict, blank=True, verbose_name="Phân đoạn Hook đắt giá nhất")
    analyzed_status = models.CharField(
        max_length=20,
        default="PENDING",
        choices=[
            ("PENDING", "Chưa phân tích"),
            ("PROCESSING", "Đang phân tích"),
            ("COMPLETED", "Đã phân tích"),
            ("FAILED", "Lỗi phân tích")
        ],
        verbose_name="Trạng thái phân tích AI"
    )
    usage_count = models.IntegerField(default=0, verbose_name="Số lần đã dùng để trộn video")
    last_used_at = models.DateTimeField(null=True, blank=True, verbose_name="Thời điểm dùng gần nhất")

    class Meta:
        verbose_name = "Video Footage Gốc"
        verbose_name_plural = "1. Kho Video Footage Gốc"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_category_display()}] {self.title} ({self.duration:.1f}s)"


class VideoScript(TimeStampedModel, UUIDModel):
    """Kịch bản voiceover của từng Shop / Môi trường."""
    profile = models.ForeignKey(
        "core.BrandProfile",
        on_delete=models.CASCADE,
        related_name="scripts",
        null=True,
        blank=True,
        verbose_name="Môi trường / Shop sở hữu"
    )
    topic = models.CharField(max_length=500, verbose_name="Chủ đề video")
    target_duration = models.IntegerField(default=20, verbose_name="Thời lượng mục tiêu (s)")
    target_words = models.IntegerField(default=52, verbose_name="Số từ ước lượng")
    content = models.TextField(verbose_name="Nội dung kịch bản Voiceover")
    model_used = models.CharField(max_length=50, default="gemini-3.6-flash", verbose_name="Model AI")
    is_approved = models.BooleanField(default=True, verbose_name="Đã duyệt kịch bản")

    class Meta:
        verbose_name = "Kịch Bản Voiceover"
        verbose_name_plural = "2. Danh Sách Kịch Bản Voiceover"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.topic[:60]}... ({self.target_duration}s)"


class VideoCampaign(TimeStampedModel, UUIDModel):
    """Chiến dịch sản xuất video hàng loạt."""
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Bản nháp"
        PROCESSING = "PROCESSING", "Đang render"
        COMPLETED = "COMPLETED", "Hoàn thành"
        FAILED = "FAILED", "Thất bại"

    name = models.CharField(max_length=255, verbose_name="Tên chiến dịch")
    description = models.TextField(blank=True, verbose_name="Mô tả chiến dịch")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT, verbose_name="Trạng thái")
    total_target = models.IntegerField(default=1, verbose_name="Số lượng video cần tạo")
    completed_count = models.IntegerField(default=0, verbose_name="Số video đã tạo")

    class Meta:
        verbose_name = "Chiến Dịch Sản Xuất"
        verbose_name_plural = "3. Chiến Dịch Sản Xuất Video"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.completed_count}/{self.total_target})"


class VideoRendered(TimeStampedModel, UUIDModel):
    """Video thành phẩm đã được cắt lát, xáo trộn và lách bản quyền của từng Shop."""
    line = models.ForeignKey(
        "products.ProductLine",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="rendered_videos_in_line",
        verbose_name="Dòng sản phẩm",
    )
    profile = models.ForeignKey(
        "core.BrandProfile",
        on_delete=models.CASCADE,
        related_name="rendered_videos",
        null=True,
        blank=True,
        verbose_name="Môi trường / Shop sở hữu"
    )
    campaign = models.ForeignKey(VideoCampaign, on_delete=models.SET_NULL, null=True, blank=True, related_name="videos")
    script = models.ForeignKey(VideoScript, on_delete=models.SET_NULL, null=True, blank=True, related_name="rendered_videos")
    title = models.CharField(max_length=255, verbose_name="Tiêu đề video")
    file = models.FileField(upload_to=rendered_upload_to, verbose_name="File video thành phẩm (.mp4)")
    audio_file = models.FileField(upload_to=audio_upload_to, null=True, blank=True, verbose_name="File thuyết minh (.mp3)")
    duration = models.FloatField(default=0.0, verbose_name="Thời lượng (s)")
    slices_count = models.IntegerField(default=0, verbose_name="Số phân đoạn đã trộn")
    voice_used = models.CharField(max_length=100, default="vi-VN-NamMinhNeural", verbose_name="Giọng đọc")
    is_published = models.BooleanField(default=False, verbose_name="Đã đăng TikTok/Reels")
    caption = models.TextField(blank=True, default="", verbose_name="Caption đăng bài full chuẩn SEO")
    caption_ecommerce = models.TextField(blank=True, default="", verbose_name="Caption TikTok Shop & Shopee (Không SĐT)")
    caption_social = models.TextField(blank=True, default="", verbose_name="Caption Facebook & YouTube (Có SĐT/Hotline)")
    caption_tiktok = models.TextField(blank=True, default="", verbose_name="Caption TikTok Shop riêng")
    caption_shopee = models.TextField(blank=True, default="", verbose_name="Caption Shopee Video riêng")
    caption_facebook = models.TextField(blank=True, default="", verbose_name="Caption Facebook Reels riêng")
    caption_youtube = models.TextField(blank=True, default="", verbose_name="Caption YouTube Shorts riêng")
    hashtags = models.CharField(max_length=500, blank=True, default="", verbose_name="Bộ hashtags chuẩn SEO")
    cover_image = models.FileField(upload_to=cover_upload_to, null=True, blank=True, verbose_name="Ảnh bìa (9:16) cho TikTok/Shopee")
    cover_frame_time = models.FloatField(null=True, blank=True, verbose_name="Giây của khung hình được chọn làm bìa")

    class Meta:
        verbose_name = "Video Thành Phẩm Remix"
        verbose_name_plural = "4. Kho Video Thành Phẩm Remix"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.duration:.1f}s) - {self.slices_count} lát cắt"

class VideoFlow(TimeStampedModel, UUIDModel):
    """Quy trình tự động hóa (Flow đi ngủ) của từng Shop."""
    class FlowStatus(models.TextChoices):
        PENDING = "PENDING", "Chờ xử lý"
        CRAWLING = "CRAWLING", "Đang cào video"
        RENDERING = "RENDERING", "Đang cắt trộn & lồng tiếng"
        COMPLETED = "COMPLETED", "Hoàn thành toàn bộ"
        FAILED = "FAILED", "Gặp lỗi"

    profile = models.ForeignKey(
        "core.BrandProfile",
        on_delete=models.CASCADE,
        related_name="flows",
        null=True,
        blank=True,
        verbose_name="Môi trường / Shop sở hữu"
    )
    name = models.CharField(max_length=255, default="Flow Tự Động Đi Ngủ", verbose_name="Tên Flow")
    crawl_keyword = models.CharField(max_length=150, default="bể bạt nuôi lươn thủy sản", verbose_name="Từ khóa cào video (dự phòng)")
    crawl_count = models.IntegerField(default=8, verbose_name="Số clip cần cào mỗi nguồn")
    video_count = models.IntegerField(default=3, verbose_name="Tổng số video cần cook")
    duration_per_video = models.IntegerField(default=40, verbose_name="Thời lượng mỗi video (s)")
    sources_per_video = models.IntegerField(default=3, verbose_name="Số video nguồn trộn vào 1 video")
    keywords_list = models.TextField(blank=True, default="", verbose_name="Danh sách từ khóa cào video (mỗi dòng 1 từ khóa)")
    competitors_list = models.TextField(blank=True, default="", verbose_name="Danh sách kênh/link đối thủ (mỗi dòng 1 kênh)")
    voice = models.CharField(max_length=100, default="vi-VN-NamMinhNeural", verbose_name="Giọng đọc")
    remix_mode = models.CharField(max_length=20, default="ai", verbose_name="Chế độ ghép (ai hoặc shuffle)")
    avoid_text = models.BooleanField(default=True, verbose_name="Tránh video có chữ & logo")
    enable_hook = models.BooleanField(default=False, verbose_name="Bật câu hook giật tít đè lên video (mặc định TẮT, đã có ảnh bìa)")
    hook_style = models.CharField(max_length=50, default="intro_3s", verbose_name="Kiểu hook")
    hook_color = models.CharField(max_length=50, default="yellow", verbose_name="Màu hook")
    enable_cover = models.BooleanField(default=True, verbose_name="Tự tạo ảnh bìa từ khung hình đẹp nhất")
    enable_sub = models.BooleanField(default=True, verbose_name="Bật phụ đề auto sub")
    sub_style = models.CharField(max_length=50, default="karaoke_yellow", verbose_name="Kiểu sub")
    voice_speed = models.FloatField(default=1.15, verbose_name="Tốc độ đọc voice")
    slice_pacing = models.CharField(max_length=50, default="dynamic", verbose_name="Nhịp cắt lát")
    status = models.CharField(max_length=30, choices=FlowStatus.choices, default=FlowStatus.PENDING, verbose_name="Trạng thái")
    created_videos_count = models.IntegerField(default=0, verbose_name="Số video đã hoàn thành")
    log = models.TextField(blank=True, verbose_name="Nhật ký tiến trình")

    class Meta:
        verbose_name = "Quy Trình Tự Động (Flow)"
        verbose_name_plural = "5. Quy Trình Tự Động (Flow Đi Ngủ)"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.created_videos_count}/{self.video_count} video {self.duration_per_video}s) - [{self.get_status_display()}]"


class VideoJob(TimeStampedModel, UUIDModel):
    """Hàng đợi công việc chạy nền (Background Job Queue) cho render & crawl của từng Shop."""
    profile = models.ForeignKey(
        "core.BrandProfile",
        on_delete=models.CASCADE,
        related_name="jobs",
        null=True,
        blank=True,
        verbose_name="Môi trường / Shop sở hữu"
    )
    class JobType(models.TextChoices):
        REMIX = "REMIX", "Cắt Ghép & Trộn Video"
        CRAWL_AUTO = "CRAWL_AUTO", "Cào Video Tự Động"
        CRAWL_COMPETITOR = "CRAWL_COMPETITOR", "Cào Kênh Đối Thủ"
        BATCH_TIKTOK = "BATCH_TIKTOK", "Tải Danh Sách TikTok"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Đang chờ"
        PROCESSING = "PROCESSING", "Đang xử lý"
        COMPLETED = "COMPLETED", "Hoàn thành"
        FAILED = "FAILED", "Thất bại"

    job_type = models.CharField(max_length=30, choices=JobType.choices, default=JobType.REMIX, verbose_name="Loại công việc")
    title = models.CharField(max_length=255, verbose_name="Tiêu đề Job")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, verbose_name="Trạng thái")
    progress = models.IntegerField(default=0, verbose_name="Tiến độ (%)")
    progress_message = models.CharField(max_length=255, blank=True, verbose_name="Mô tả bước hiện tại")
    params = models.JSONField(default=dict, blank=True, verbose_name="Tham số đầu vào")
    result_data = models.JSONField(default=dict, blank=True, verbose_name="Dữ liệu kết quả")
    error_message = models.TextField(blank=True, verbose_name="Thông báo lỗi (nếu có)")
    log = models.TextField(blank=True, default="", verbose_name="Nhật ký chi tiết từng bước")

    class Meta:
        verbose_name = "Công Việc Hàng Đợi (Job)"
        verbose_name_plural = "6. Hàng Đợi Công Việc Chạy Nền (Jobs)"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_job_type_display()}] {self.title} ({self.progress}%) - {self.get_status_display()}"

