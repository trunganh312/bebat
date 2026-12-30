import re

from django.db import models

from apps.core.models import TimeStampedModel, UUIDModel
from apps.videos.storage_paths import shop_folder_name


def asset_upload_to(instance, filename):
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", filename) or "file"
    return f"shops/{shop_folder_name(instance.profile)}/ai_studio/{safe}"


class AIAsset(TimeStampedModel, UUIDModel):
    """Ảnh người dùng upload, hoặc ảnh / clip do AI tạo ra."""
    class Kind(models.TextChoices):
        IMAGE = "image", "Ảnh"
        VIDEO = "video", "Video"

    profile = models.ForeignKey("core.BrandProfile", on_delete=models.CASCADE, related_name="ai_assets")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    file = models.FileField(upload_to=asset_upload_to, max_length=255)
    is_generated = models.BooleanField(default=False)
    is_mock = models.BooleanField(default=False, verbose_name="Tạo bằng chế độ giả lập")
    duration = models.FloatField(default=0.0)

    class Meta:
        ordering = ["-created_at"]


class AIWorkflow(TimeStampedModel, UUIDModel):
    """Một canvas: các node và dây nối, lưu nguyên dạng JSON."""
    profile = models.ForeignKey("core.BrandProfile", on_delete=models.CASCADE, related_name="ai_workflows")
    name = models.CharField(max_length=150, default="Video AI mới")
    graph = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-updated_at"]


class AIWorkflowRun(TimeStampedModel, UUIDModel):
    class Status(models.TextChoices):
        RUNNING = "RUNNING", "Đang chạy"
        CANCELLING = "CANCELLING", "Đang dừng"
        COMPLETED = "COMPLETED", "Hoàn thành"
        FAILED = "FAILED", "Có node lỗi"
        CANCELLED = "CANCELLED", "Đã dừng"
        INTERRUPTED = "INTERRUPTED", "Bị ngắt giữa chừng"

    ACTIVE = (Status.RUNNING, Status.CANCELLING)

    workflow = models.ForeignKey(AIWorkflow, on_delete=models.CASCADE, related_name="runs")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RUNNING)
    is_mock = models.BooleanField(default=False)
    estimated_cost = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="Giá dự kiến (đồng)")

    class Meta:
        ordering = ["-created_at"]


class AINodeRun(TimeStampedModel, UUIDModel):
    """Một lần chạy của một node. `signature` là dấu vân tay đầu vào: trùng thì dùng lại kết quả, không trả tiền lần nữa."""
    class Status(models.TextChoices):
        PENDING = "PENDING", "Chờ"
        RUNNING = "RUNNING", "Đang chạy"
        COMPLETED = "COMPLETED", "Xong"
        FAILED = "FAILED", "Lỗi"
        SKIPPED = "SKIPPED", "Bỏ qua"
        INTERRUPTED = "INTERRUPTED", "Bị ngắt"

    # profile lưu riêng để tiền đã tiêu vẫn được tính khi canvas bị xóa
    profile = models.ForeignKey("core.BrandProfile", on_delete=models.CASCADE, related_name="ai_node_runs")
    run = models.ForeignKey(AIWorkflowRun, on_delete=models.SET_NULL, null=True, related_name="node_runs")
    workflow = models.ForeignKey(AIWorkflow, on_delete=models.SET_NULL, null=True, related_name="node_runs")
    node_id = models.CharField(max_length=80)
    signature = models.CharField(max_length=64, blank=True, db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    is_mock = models.BooleanField(default=False)
    message = models.CharField(max_length=500, blank=True)
    cost = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="Chi phí (đồng)")
    # nơi gọi + request_id, để lấy lại kết quả đã trả tiền nếu app bị tắt giữa chừng
    provider_request = models.JSONField(default=dict, blank=True)
    output = models.ForeignKey(AIAsset, on_delete=models.SET_NULL, null=True, related_name="+")

    class Meta:
        ordering = ["-created_at"]
