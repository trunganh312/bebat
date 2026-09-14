from rest_framework import serializers
from .models import VideoRaw, VideoScript, VideoCampaign, VideoRendered, VideoFlow, VideoJob

class VideoRawSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = VideoRaw
        fields = ["id", "title", "file", "file_url", "duration", "width", "height", "category", "category_display", "source_url", "is_active", "created_at"]

    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get("request")
            return request.build_absolute_uri(obj.file.url) if request else obj.file.url
        return None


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

    class Meta:
        model = VideoRendered
        fields = ["id", "campaign", "script", "title", "file", "file_url", "duration", "slices_count", "voice_used", "is_published", "caption", "hashtags", "created_at"]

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
            "keywords_list", "competitors_list", "voice",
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
            "params", "result_data", "error_message", "created_at", "updated_at"
        ]

