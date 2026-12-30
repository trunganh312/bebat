import logging
from django.utils import timezone

logger = logging.getLogger(__name__)


def check_and_execute_scheduled_tasks():
    """
    100% video đã được tải lên và lên lịch trực tiếp trên máy chủ Cloud của nền tảng (YouTube / Meta / TikTok).
    Hàm này CHỈ cập nhật nhãn trạng thái sang COMPLETED khi đã qua giờ hẹn, TUYỆT ĐỐI KHÔNG đăng lại video.
    """
    try:
        from apps.publishing.models import PublishingTask

        now = timezone.now()
        due_tasks = PublishingTask.objects.filter(
            status=PublishingTask.TaskStatus.SCHEDULED,
            scheduled_at__lte=now
        )
        count = due_tasks.count()
        if count > 0:
            for task in due_tasks:
                task.status = PublishingTask.TaskStatus.COMPLETED
                task.published_at = task.scheduled_at or now
                task.save(update_fields=["status", "published_at", "updated_at"])
                logger.info(f"✅ [Cloud Sync] Task #{task.id} ('{task.title}') đã qua giờ phát sóng trên nền tảng, cập nhật COMPLETED.")
    except Exception as e:
        logger.error(f"Lỗi trong check_and_execute_scheduled_tasks: {str(e)}")
