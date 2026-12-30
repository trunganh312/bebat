from django.apps import AppConfig


class PublishingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.publishing"
    verbose_name = "Đăng Video Đa Kênh (Social Publishing)"

    def ready(self):
        # 100% Đăng thẳng lên Cloud nền tảng (YouTube, TikTok, Meta), không chạy scheduler nội bộ đăng video
        pass
