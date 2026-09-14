import uuid
from django.db import models

class TimeStampedModel(models.Model):
    """Abstract model cung cấp các trường thời gian chuẩn hóa."""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Thời gian tạo")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Cập nhật lần cuối")

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    """Abstract model sử dụng UUID làm khóa chính an toàn."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class DynamicConstant(TimeStampedModel):
    """
    Hằng số động (Dynamic Constants) có thể cấu hình trực tiếp trên Django Admin.
    Giúp quản trị viên thay đổi Thương hiệu, Độ dày bạt, API keys, Slogan, CTA mà không cần chạm vào code.
    """
    class ConstantGroup(models.TextChoices):
        BRAND = "BRAND", "1. Thương Hiệu & Định Vị"
        TECH = "TECH", "2. Thông Số Kỹ Thuật Bạt"
        API = "API", "3. Cấu Hình API Keys (Gemini, Pexels, v.v.)"
        VIDEO = "VIDEO", "4. Cấu Hình Video, Lồng Tiếng & Flow"
        CRAWL = "CRAWL", "5. Cấu Hình Crawl & Nguồn Video"

    class DataType(models.TextChoices):
        STRING = "STRING", "Chuỗi ký tự (Text)"
        INTEGER = "INTEGER", "Số nguyên (Integer)"
        BOOLEAN = "BOOLEAN", "Đúng / Sai (Boolean)"
        JSON = "JSON", "JSON / Danh sách mảng"

    key = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Mã hằng số (Key)",
        help_text="Tên biến hằng số (VD: BRAND_NAME, DEFAULT_THICKNESS, GEMINI_API_KEY...)"
    )
    value = models.TextField(verbose_name="Giá trị (Value)", help_text="Giá trị của hằng số")
    group = models.CharField(
        max_length=20,
        choices=ConstantGroup.choices,
        default=ConstantGroup.BRAND,
        verbose_name="Nhóm cấu hình"
    )
    data_type = models.CharField(
        max_length=20,
        choices=DataType.choices,
        default=DataType.STRING,
        verbose_name="Kiểu dữ liệu"
    )
    description = models.CharField(max_length=255, blank=True, verbose_name="Mô tả công dụng")
    is_active = models.BooleanField(default=True, verbose_name="Đang kích hoạt")

    class Meta:
        verbose_name = "Hằng số cấu hình (Dynamic Constant)"
        verbose_name_plural = "Cấu hình Hằng số Động (Dynamic Constants)"
        ordering = ["group", "key"]

    def __str__(self):
        val = (self.value[:35] + "...") if len(self.value) > 35 else self.value
        return f"[{self.get_group_display()}] {self.key} = {val}"

    def get_typed_value(self):
        """Trả về giá trị theo đúng kiểu dữ liệu."""
        if self.data_type == self.DataType.INTEGER:
            try:
                return int(self.value)
            except ValueError:
                return 0
        elif self.data_type == self.DataType.BOOLEAN:
            return self.value.lower() in ("true", "1", "yes", "on")
        elif self.data_type == self.DataType.JSON:
            import json
            try:
                return json.loads(self.value)
            except Exception:
                return self.value
        return self.value


def get_dynamic_constant(key: str, default=None):
    """
    Lấy giá trị hằng số động từ Database. Nếu không có hoặc lỗi thì lấy giá trị default từ constants.py.
    """
    try:
        const = DynamicConstant.objects.filter(key=key, is_active=True).first()
        if const:
            return const.get_typed_value()
    except Exception:
        pass
    return default
