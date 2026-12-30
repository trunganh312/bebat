import uuid
from django.db import models
from apps.core.models import TimeStampedModel, UUIDModel
from apps.videos.models import VideoRendered


class SocialPlatform(models.TextChoices):
    TIKTOK = "TIKTOK", "TikTok Video"
    TIKTOK_SHOP = "TIKTOK_SHOP", "TikTok Shop (Seller Center)"
    SHOPEE = "SHOPEE", "Shopee Video"
    FACEBOOK = "FACEBOOK", "Facebook Fanpage (Reels)"
    YOUTUBE = "YOUTUBE", "YouTube Shorts"


class SocialAccount(TimeStampedModel, UUIDModel):
    """Tài khoản mạng xã hội kết nối của từng Shop / Môi trường."""
    profile = models.ForeignKey(
        "core.BrandProfile",
        on_delete=models.CASCADE,
        related_name="social_accounts",
        null=True,
        blank=True,
        verbose_name="Môi trường / Shop sở hữu"
    )
    platform = models.CharField(
        max_length=30,
        choices=SocialPlatform.choices,
        verbose_name="Nền tảng mạng xã hội"
    )
    name = models.CharField(
        max_length=255,
        verbose_name="Tên hiển thị kênh / Fanpage / Shop"
    )
    account_id = models.CharField(
        max_length=255,
        blank=True,
        default="",
        verbose_name="ID Kênh / Page ID / Channel ID / Shop ID"
    )
    access_token = models.TextField(
        blank=True,
        default="",
        verbose_name="Access Token"
    )
    refresh_token = models.TextField(
        blank=True,
        default="",
        verbose_name="Refresh Token"
    )
    token_expires_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Hạn dùng token"
    )
    api_key = models.CharField(
        max_length=255,
        blank=True,
        default="",
        verbose_name="App / Client ID"
    )
    api_secret = models.CharField(
        max_length=255,
        blank=True,
        default="",
        verbose_name="App / Client Secret"
    )
    default_product_id = models.CharField(
        max_length=150,
        blank=True,
        default="",
        verbose_name="Mã giỏ hàng mặc định (Product ID)"
    )
    default_product_title = models.CharField(
        max_length=255,
        blank=True,
        default="Sản phẩm chính hãng",
        verbose_name="Tên sản phẩm giỏ hàng mặc định"
    )
    extra_data = models.JSONField(
        default=dict,
        blank=True,
        verbose_name="Dữ liệu mở rộng (Session cookie, Webhook, Shop URL)"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Đang kích hoạt"
    )
    is_verified = models.BooleanField(
        default=True,
        verbose_name="Đã xác thực kết nối"
    )
    auto_publish_enabled = models.BooleanField(
        default=False,
        verbose_name="Tự động đăng khi render xong video"
    )

    class Meta:
        verbose_name = "Tài Khoản Mạng Xã Hội"
        verbose_name_plural = "1. Danh Sách Kênh Mạng Xã Hội"
        ordering = ["platform", "-created_at"]

    def __str__(self):
        return f"[{self.get_platform_display()}] {self.name} ({'Kích hoạt' if self.is_active else 'Tắt'})"


class PublishingTask(TimeStampedModel, UUIDModel):
    """Nhiệm vụ đăng video đa kênh của từng Shop."""
    profile = models.ForeignKey(
        "core.BrandProfile",
        on_delete=models.CASCADE,
        related_name="publishing_tasks",
        null=True,
        blank=True,
        verbose_name="Môi trường / Shop sở hữu"
    )
    class TaskStatus(models.TextChoices):
        PENDING = "PENDING", "Đang chờ đăng"
        SCHEDULED = "SCHEDULED", "Đã lên lịch hẹn giờ"
        PROCESSING = "PROCESSING", "Đang tải lên các kênh..."
        COMPLETED = "COMPLETED", "Đăng thành công toàn bộ"
        PARTIAL = "PARTIAL", "Thành công một phần"
        FAILED = "FAILED", "Thất bại"

    video_rendered = models.ForeignKey(
        VideoRendered,
        on_delete=models.CASCADE,
        related_name="publishing_tasks",
        verbose_name="Video thành phẩm"
    )
    title = models.CharField(
        max_length=255,
        verbose_name="Tiêu đề bài đăng"
    )
    caption = models.TextField(
        blank=True,
        default="",
        verbose_name="Nội dung Caption bài đăng (Chung)"
    )
    caption_ecommerce = models.TextField(
        blank=True,
        default="",
        verbose_name="Caption E-commerce (TikTok Shop & Shopee Video - Tuyệt đối không SĐT)"
    )
    caption_social = models.TextField(
        blank=True,
        default="",
        verbose_name="Caption Social (Facebook Reels & YouTube Shorts - Có SĐT & Hotline)"
    )
    caption_tiktok = models.TextField(
        blank=True,
        default="",
        verbose_name="Caption TikTok Shop riêng biệt"
    )
    caption_shopee = models.TextField(
        blank=True,
        default="",
        verbose_name="Caption Shopee Video riêng biệt"
    )
    caption_facebook = models.TextField(
        blank=True,
        default="",
        verbose_name="Caption Facebook Reels riêng biệt"
    )
    caption_youtube = models.TextField(
        blank=True,
        default="",
        verbose_name="Caption YouTube Shorts riêng biệt"
    )
    tiktok_product = models.JSONField(
        default=dict,
        blank=True,
        verbose_name="Sản phẩm gắn giỏ hàng TikTok Shop"
    )
    shopee_product = models.JSONField(
        default=dict,
        blank=True,
        verbose_name="Sản phẩm gắn giỏ hàng Shopee Video"
    )
    hashtags = models.CharField(
        max_length=500,
        blank=True,
        default="",
        verbose_name="Hashtags"
    )
    target_platforms = models.JSONField(
        default=list,
        verbose_name="Các nền tảng đăng (TIKTOK, SHOPEE, FACEBOOK, YOUTUBE)"
    )
    attached_product = models.JSONField(
        default=dict,
        blank=True,
        verbose_name="Thông tin giỏ hàng đính kèm (Product ID, Tên, Giá, Link)"
    )
    status = models.CharField(
        max_length=30,
        choices=TaskStatus.choices,
        default=TaskStatus.PENDING,
        verbose_name="Trạng thái"
    )
    scheduled_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Thời gian hẹn giờ đăng"
    )
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Thời gian hoàn tất đăng"
    )
    platform_results = models.JSONField(
        default=dict,
        blank=True,
        verbose_name="Kết quả đăng từng kênh (Link, ID, Lỗi)"
    )
    error_log = models.TextField(
        blank=True,
        default="",
        verbose_name="Nhật ký lỗi nếu có"
    )

    class Meta:
        verbose_name = "Lịch Trình Đăng Bài"
        verbose_name_plural = "2. Lịch Trình Đăng Bài Đa Kênh"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_status_display()}] {self.title[:50]} ({len(self.target_platforms)} kênh)"
