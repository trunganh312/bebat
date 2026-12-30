from django.db import models
from apps.core.models import TimeStampedModel, UUIDModel

class ProductCategory(models.TextChoices):
    BE_TRON = "BE_TRON", "Bể Bạt Tròn Khung Lưới Thép"
    BE_CHU_NHAT = "BE_CHU_NHAT", "Bể Bạt Chữ Nhật Khung Kẽm"
    BAT_LOT_AO = "BAT_LOT_AO", "Bạt Lót Ao Hồ Nuôi Tôm Cá"
    PHU_KIEN = "PHU_KIEN", "Rốn Xả Đáy & Phụ Kiện Thoát Nước"
    KHAC = "KHAC", "Sản Phẩm Khác"


class ProductLine(TimeStampedModel, UUIDModel):
    """Dòng sản phẩm theo chất liệu trong một Shop (VD: Bạt PVC, Bạt HDPE)."""
    profile = models.ForeignKey(
        "core.BrandProfile",
        on_delete=models.CASCADE,
        related_name="product_lines",
        verbose_name="Shop sở hữu",
    )
    name = models.CharField(max_length=80, verbose_name="Tên dòng (VD: Bạt PVC)")

    class Meta:
        verbose_name = "Dòng Sản Phẩm"
        verbose_name_plural = "Dòng Sản Phẩm"
        ordering = ["created_at"]
        unique_together = ("profile", "name")

    def __str__(self):
        return self.name


class Product(TimeStampedModel, UUIDModel):
    """Danh mục sản phẩm của từng Shop / Môi trường."""
    profile = models.ForeignKey(
        "core.BrandProfile",
        on_delete=models.CASCADE,
        related_name="products",
        null=True,
        blank=True,
        verbose_name="Môi trường / Shop sở hữu"
    )
    line = models.ForeignKey(
        ProductLine,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
        verbose_name="Dòng sản phẩm",
    )
    name = models.CharField(max_length=255, verbose_name="Tên sản phẩm")
    code = models.CharField(max_length=50, verbose_name="Mã sản phẩm")
    category = models.CharField(max_length=30, choices=ProductCategory.choices, default=ProductCategory.BE_TRON, verbose_name="Loại bể")
    thickness = models.CharField(max_length=50, default="0.5mm (Bạt PVC 2 lớp 5 zem)", verbose_name="Độ dày bạt")
    dimensions = models.CharField(max_length=100, blank=True, verbose_name="Quy cách kích thước (VD: Đường kính 3m x Cao 1m)")
    volume_m3 = models.FloatField(default=0.0, verbose_name="Dung tích chứa nước (m3)")
    price = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="Giá xưởng (VNĐ)")
    description = models.TextField(blank=True, verbose_name="Mô tả kỹ thuật & công dụng")
    is_available = models.BooleanField(default=True, verbose_name="Đang có sẵn")

    class Meta:
        verbose_name = "Sản Phẩm Bể Bạt"
        verbose_name_plural = "5. Danh Mục Bể Bạt & Phụ Kiện"
        ordering = ["category", "price"]

    def __str__(self):
        return f"{self.name} - {self.thickness}"


class CustomerInquiry(TimeStampedModel, UUIDModel):
    """Khách hàng để lại thông tin cần tư vấn bể bạt qua video ngắn."""
    class LeadStatus(models.TextChoices):
        NEW = "NEW", "Mới nhận - Chưa liên hệ"
        CONTACTED = "CONTACTED", "Đã gọi điện tư vấn"
        QUOTED = "QUOTED", "Đã gửi báo giá & mẫu bạt"
        WON = "WON", "Đã chốt đơn hàng"
        LOST = "LOST", "Hủy / Không có nhu cầu"

    customer_name = models.CharField(max_length=150, verbose_name="Tên khách hàng / Nhà nông")
    phone_number = models.CharField(max_length=20, verbose_name="Số điện thoại")
    province = models.CharField(max_length=100, blank=True, verbose_name="Tỉnh / Thành phố")
    purpose = models.CharField(
        max_length=255,
        default="Nuôi lươn không bùn / Nuôi ốc nhồi",
        verbose_name="Nhu cầu sử dụng bể"
    )
    product_interested = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Sản phẩm quan tâm"
    )
    notes = models.TextField(blank=True, verbose_name="Ghi chú tư vấn")
    status = models.CharField(
        max_length=20,
        choices=LeadStatus.choices,
        default=LeadStatus.NEW,
        verbose_name="Trạng thái xử lý"
    )

    class Meta:
        verbose_name = "Khách Hàng Cần Tư Vấn"
        verbose_name_plural = "6. Khách Hàng Tiềm Năng (Leads)"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.customer_name} ({self.phone_number}) - {self.province}"
