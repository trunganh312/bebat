from django.contrib import admin
from django.utils.html import format_html
from .models import VideoRaw, VideoScript, VideoCampaign, VideoRendered

@admin.register(VideoRaw)
class VideoRawAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "duration_badge", "resolution", "is_active", "created_at"]
    list_filter = ["category", "is_active", "created_at"]
    search_fields = ["title", "source_url"]
    list_editable = ["is_active"]

    def duration_badge(self, obj):
        return f"{obj.duration:.1f}s"
    duration_badge.short_description = "Thời lượng"

    def resolution(self, obj):
        return f"{obj.width}x{obj.height}"
    resolution.short_description = "Độ phân giải"


@admin.register(VideoScript)
class VideoScriptAdmin(admin.ModelAdmin):
    list_display = ["topic_preview", "target_duration", "target_words", "model_used", "is_approved", "created_at"]
    list_filter = ["is_approved", "model_used", "created_at"]
    search_fields = ["topic", "content"]
    list_editable = ["is_approved"]

    def topic_preview(self, obj):
        return obj.topic[:60] + "..." if len(obj.topic) > 60 else obj.topic
    topic_preview.short_description = "Chủ đề"


@admin.register(VideoCampaign)
class VideoCampaignAdmin(admin.ModelAdmin):
    list_display = ["name", "status_badge", "progress_display", "created_at"]
    list_filter = ["status", "created_at"]
    search_fields = ["name", "description"]

    def status_badge(self, obj):
        colors = {
            "DRAFT": "gray",
            "PROCESSING": "orange",
            "COMPLETED": "green",
            "FAILED": "red",
        }
        color = colors.get(obj.status, "blue")
        return format_html(f'<span style="color: {color}; font-weight: bold;">{obj.get_status_display()}</span>')
    status_badge.short_description = "Trạng thái"

    def progress_display(self, obj):
        return f"{obj.completed_count} / {obj.total_target} video"
    progress_display.short_description = "Tiến độ"


@admin.register(VideoRendered)
class VideoRenderedAdmin(admin.ModelAdmin):
    list_display = ["title", "duration_badge", "slices_count", "voice_used", "is_published", "download_link", "created_at"]
    list_filter = ["is_published", "voice_used", "created_at"]
    search_fields = ["title"]
    list_editable = ["is_published"]

    def duration_badge(self, obj):
        return f"{obj.duration:.1f}s"
    duration_badge.short_description = "Thời lượng"

    def download_link(self, obj):
        if obj.file:
            return format_html(f'<a href="{obj.file.url}" target="_blank" style="color: #2563eb; font-weight: 600;">Xem/Tải video</a>')
        return "-"
    download_link.short_description = "File Video"

from .models import VideoFlow, VideoJob

@admin.register(VideoFlow)
class VideoFlowAdmin(admin.ModelAdmin):
    list_display = ["name", "crawl_keyword", "video_count", "duration_per_video", "status_badge", "created_videos_count", "created_at"]
    list_filter = ["status", "created_at"]
    search_fields = ["name", "crawl_keyword"]

    def status_badge(self, obj):
        colors = {
            "PENDING": "gray",
            "CRAWLING": "#d97706",
            "RENDERING": "#2563eb",
            "COMPLETED": "#16a34a",
            "FAILED": "#dc2626",
        }
        color = colors.get(obj.status, "black")
        return format_html(f'<span style="background-color: {color}; color: white; padding: 2px 7px; border-radius: 4px; font-weight: 600;">{obj.get_status_display()}</span>')
    status_badge.short_description = "Trạng thái Flow"


@admin.register(VideoJob)
class VideoJobAdmin(admin.ModelAdmin):
    list_display = ["title", "job_type_badge", "status_badge", "progress_bar", "progress_message", "created_at"]
    list_filter = ["job_type", "status", "created_at"]
    search_fields = ["title", "progress_message", "error_message"]

    def job_type_badge(self, obj):
        return obj.get_job_type_display()
    job_type_badge.short_description = "Loại Job"

    def status_badge(self, obj):
        colors = {
            "PENDING": "gray",
            "PROCESSING": "#2563eb",
            "COMPLETED": "#16a34a",
            "FAILED": "#dc2626",
        }
        color = colors.get(obj.status, "black")
        return format_html(f'<span style="background-color: {color}; color: white; padding: 2px 7px; border-radius: 4px; font-weight: 600;">{obj.get_status_display()}</span>')
    status_badge.short_description = "Trạng thái"

    def progress_bar(self, obj):
        return format_html(
            f'<div style="width: 100px; background: #e2e8f0; border-radius: 4px; overflow: hidden;">'
            f'<div style="width: {obj.progress}%; background: #10b981; height: 14px; text-align: center; color: white; font-size: 10px; line-height: 14px;">'
            f'{obj.progress}%</div></div>'
        )
    progress_bar.short_description = "Tiến độ"

