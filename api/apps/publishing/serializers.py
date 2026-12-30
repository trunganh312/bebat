from rest_framework import serializers
from .models import SocialAccount, PublishingTask


class SocialAccountSerializer(serializers.ModelSerializer):
    platform_display = serializers.CharField(source="get_platform_display", read_only=True)
    has_token = serializers.SerializerMethodField()
    token_masked = serializers.SerializerMethodField()

    def get_has_token(self, obj) -> bool:
        return bool(obj.access_token or obj.refresh_token)

    def get_token_masked(self, obj) -> str:
        tok = (obj.access_token or obj.refresh_token or "").strip()
        if not tok:
            return ""
        if len(tok) <= 8:
            return "********"
        return f"{tok[:4]}...{tok[-4:]}"

    class Meta:
        model = SocialAccount
        fields = [
            "id",
            "platform",
            "platform_display",
            "name",
            "account_id",
            "access_token",
            "refresh_token",
            "api_key",
            "api_secret",
            "has_token",
            "token_masked",
            "token_expires_at",
            "default_product_id",
            "default_product_title",
            "extra_data",
            "is_active",
            "is_verified",
            "auto_publish_enabled",
            "created_at",
            "updated_at",
        ]
        extra_kwargs = {
            "access_token": {"required": False},
            "refresh_token": {"required": False},
            "api_secret": {"required": False},
        }


class PublishingTaskSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    video_title = serializers.CharField(source="video_rendered.title", read_only=True)
    video_file_url = serializers.CharField(source="video_rendered.file.url", read_only=True)

    class Meta:
        model = PublishingTask
        fields = [
            "id",
            "video_rendered",
            "video_title",
            "video_file_url",
            "title",
            "caption",
            "caption_ecommerce",
            "caption_social",
            "caption_tiktok",
            "caption_shopee",
            "caption_facebook",
            "caption_youtube",
            "hashtags",
            "target_platforms",
            "attached_product",
            "tiktok_product",
            "shopee_product",
            "status",
            "status_display",
            "scheduled_at",
            "published_at",
            "platform_results",
            "error_log",
            "created_at",
            "updated_at",
        ]
