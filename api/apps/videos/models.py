from django.db import models
from apps.core.models import TimeStampedModel, UUIDModel

class VideoCategory(models.TextChoices):
    BE_TRON = "BE_TRON", "Bể Bạt Tròn"
    BE_VUONG = "BE_VUONG", "Bể Bạt Chữ Nhật / Vuông"
    NUOI_LUON = "NUOI_LUON", "Nuôi Lươn Không Bùn"
    NUOI_OC = "NUOI_OC", "Nuôi Ốc Nhồi / Ốc Bươu Đen"
    NUOI_CA = "NUOI_CA", "Nuôi Cá Chạch, Cá Trê, Cá Koi"
    QUY_TRINH = "QUY_TRINH", "Quy Trình Lắp Đặt & Xả Đáy"
    OTHER = "OTHER", "Khác"


class VideoRaw(TimeStampedModel, UUIDModel):
    """Kho video clip gốc / footage thực tế của xưởng bể bạt."""
    title = models.CharField(max_length=255, verbose_name="Tên clip")
    file = models.FileField(upload_to="inputs/", verbose_name="Tập tin video")
    duration = models.FloatField(default=0.0, verbose_name="Thời lượng (s)")
    width = models.IntegerField(default=1080, verbose_name="Chiều rộng (px)")
    height = models.IntegerField(default=1920, verbose_name="Chiều cao (px)")
    category = models.CharField(
        max_length=30,
        choices=VideoCategory.choices,
        default=VideoCategory.BE_TRON,
        verbose_name="Phân loại chủ đề"
    )
    source_url = models.URLField(max_length=500, blank=True, null=True, verbose_name="Link gốc (nếu có)")
    is_active = models.BooleanField(default=True, verbose_name="Đang sử dụng")

    class Meta:
        verbose_name = "Video Footage Gốc"
        verbose_name_plural = "1. Kho Video Footage Gốc"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_category_display()}] {self.title} ({self.duration:.1f}s)"


class VideoScript(TimeStampedModel, UUIDModel):
    """Kịch bản voiceover được Gemini tạo riêng cho Bể bạt thủy sản."""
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
    """Video thành phẩm đã được cắt lát, xáo trộn và lách bản quyền."""
    campaign = models.ForeignKey(VideoCampaign, on_delete=models.SET_NULL, null=True, blank=True, related_name="videos")
    script = models.ForeignKey(VideoScript, on_delete=models.SET_NULL, null=True, blank=True, related_name="rendered_videos")
    title = models.CharField(max_length=255, verbose_name="Tiêu đề video")
    file = models.FileField(upload_to="outputs/", verbose_name="File video thành phẩm (.mp4)")
    audio_file = models.FileField(upload_to="audio/", null=True, blank=True, verbose_name="File thuyết minh (.mp3)")
    duration = models.FloatField(default=0.0, verbose_name="Thời lượng (s)")
    slices_count = models.IntegerField(default=0, verbose_name="Số phân đoạn đã trộn")
    voice_used = models.CharField(max_length=100, default="vi-VN-NamMinhNeural", verbose_name="Giọng đọc")
    is_published = models.BooleanField(default=False, verbose_name="Đã đăng TikTok/Reels")
    caption = models.TextField(blank=True, default="", verbose_name="Caption đăng bài full chuẩn SEO")
    hashtags = models.CharField(max_length=500, blank=True, default="", verbose_name="Bộ hashtags chuẩn SEO")

    class Meta:
        verbose_name = "Video Thành Phẩm Remix"
        verbose_name_plural = "4. Kho Video Thành Phẩm Remix"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.duration:.1f}s) - {self.slices_count} lát cắt"

class VideoFlow(TimeStampedModel, UUIDModel):
    """Quy trình tự động hóa (Flow đi ngủ) - Bể Bạt Trọng Trung."""
    class FlowStatus(models.TextChoices):
        PENDING = "PENDING", "Chờ xử lý"
        CRAWLING = "CRAWLING", "Đang cào video"
        RENDERING = "RENDERING", "Đang cắt trộn & lồng tiếng"
        COMPLETED = "COMPLETED", "Hoàn thành toàn bộ"
        FAILED = "FAILED", "Gặp lỗi"

    name = models.CharField(max_length=255, default="Flow Tự Động Đi Ngủ", verbose_name="Tên Flow")
    crawl_keyword = models.CharField(max_length=150, default="bể bạt nuôi lươn thủy sản", verbose_name="Từ khóa cào video (dự phòng)")
    crawl_count = models.IntegerField(default=8, verbose_name="Số clip cần cào mỗi nguồn")
    video_count = models.IntegerField(default=3, verbose_name="Tổng số video cần cook")
    duration_per_video = models.IntegerField(default=40, verbose_name="Thời lượng mỗi video (s)")
    sources_per_video = models.IntegerField(default=3, verbose_name="Số video nguồn trộn vào 1 video")
    keywords_list = models.TextField(blank=True, default="", verbose_name="Danh sách từ khóa cào video (mỗi dòng 1 từ khóa)")
    competitors_list = models.TextField(blank=True, default="", verbose_name="Danh sách kênh/link đối thủ (mỗi dòng 1 kênh)")
    voice = models.CharField(max_length=100, default="vi-VN-NamMinhNeural", verbose_name="Giọng đọc")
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
    """Hàng đợi công việc chạy nền (Background Job Queue) cho render & crawl."""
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

    class Meta:
        verbose_name = "Công Việc Hàng Đợi (Job)"
        verbose_name_plural = "6. Hàng Đợi Công Việc Chạy Nền (Jobs)"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_job_type_display()}] {self.title} ({self.progress}%) - {self.get_status_display()}"

