from rest_framework import serializers
from .models import VideoRaw, VideoScript, VideoCampaign, VideoRendered, VideoFlow, VideoJob

class VideoRawSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    basket_display = serializers.CharField(source="get_basket_type_display", read_only=True)
    file_url = serializers.SerializerMethodField()
    has_text = serializers.SerializerMethodField()
    text_status = serializers.SerializerMethodField()
    detected_text = serializers.SerializerMethodField()
    text_details = serializers.SerializerMethodField()

    class Meta:
        model = VideoRaw
        fields = [
            "id", "title", "file", "file_url", "duration", "width", "height",
            "category", "category_display", "basket_type", "basket_display",
            "srt_transcript", "source_url", "is_active",
            "scene_metadata", "quality_score", "hook_scene", "analyzed_status",
            "has_text", "text_status", "detected_text", "text_details",
            "usage_count", "last_used_at", "created_at"
        ]

    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get("request")
            return request.build_absolute_uri(obj.file.url) if request else obj.file.url
        return None

    def get_has_text(self, obj):
        td = (obj.scene_metadata or {}).get("text_detection")
        if isinstance(td, dict) and "has_text" in td:
            return bool(td.get("has_text"))
        return None

    def get_text_status(self, obj):
        td = (obj.scene_metadata or {}).get("text_detection")
        if isinstance(td, dict) and "has_text" in td:
            return "has_text" if td.get("has_text") else "clean"
        return "unscanned"

    def get_detected_text(self, obj):
        td = (obj.scene_metadata or {}).get("text_detection")
        if isinstance(td, dict):
            return str(td.get("detected_text", "") or "")
        return ""

    def get_text_details(self, obj):
        td = (obj.scene_metadata or {}).get("text_detection")
        if isinstance(td, dict):
            return str(td.get("details", "") or "")
        return "Chưa quét kiểm tra chữ"


class VideoScriptSerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoScript
        fields = ["id", "topic", "target_duration", "target_words", "content", "model_used", "is_approved", "created_at"]


class VideoCampaignSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = VideoCampaign
        fields = ["id", "name", "description", "status", "status_display", "total_target", "completed_count", "created_at"]


class VideoRenderedSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = VideoRendered
        fields = [
            "id", "campaign", "script", "title", "file", "file_url",
            "duration", "slices_count", "voice_used", "is_published",
            "caption", "caption_ecommerce", "caption_social",
            "caption_tiktok", "caption_shopee", "caption_facebook", "caption_youtube",
            "hashtags", "created_at", "cover_image", "cover_url"
        ]
        read_only_fields = ["cover_image"]

    def get_cover_url(self, obj):
        if obj.cover_image:
            request = self.context.get("request")
            return request.build_absolute_uri(obj.cover_image.url) if request else obj.cover_image.url
        return None

    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get("request")
            return request.build_absolute_uri(obj.file.url) if request else obj.file.url
        return None


class VideoFlowSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = VideoFlow
        fields = [
            "id", "name", "crawl_keyword", "crawl_count",
            "video_count", "duration_per_video", "sources_per_video",
            "keywords_list", "competitors_list", "voice", "remix_mode",
            "avoid_text", "enable_hook", "enable_cover", "hook_style", "hook_color",
            "enable_sub", "sub_style", "voice_speed", "slice_pacing",
            "status", "status_display", "created_videos_count", "log", "created_at"
        ]


class VideoJobSerializer(serializers.ModelSerializer):
    job_type_display = serializers.CharField(source="get_job_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = VideoJob
        fields = [
            "id", "job_type", "job_type_display", "title",
            "status", "status_display", "progress", "progress_message",
            "params", "result_data", "error_message", "log", "created_at", "updated_at"
        ]

