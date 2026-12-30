from django.db import models

from apps.core.models import TimeStampedModel, UUIDModel


class Platform(models.TextChoices):
    SHOPEE = "SHOPEE", "Shopee"
    TIKTOK = "TIKTOK", "TikTok Shop"


class Stage(models.TextChoices):
    CANCEL_BEFORE_SHIP = "CANCEL_BEFORE_SHIP", "Hủy trước khi giao"
    CANCEL_IN_TRANSIT = "CANCEL_IN_TRANSIT", "Hủy khi đang giao"
    CANCEL_AFTER_DELIVERY = "CANCEL_AFTER_DELIVERY", "Hủy sau khi đã giao"
    RETURN_AFTER_RECEIVE = "RETURN_AFTER_RECEIVE", "Hoàn khi đã nhận"


class Order(TimeStampedModel, UUIDModel):
    """Một đơn hàng trên sàn, gộp từ các dòng sản phẩm trong file xuất."""
    profile = models.ForeignKey(
        "core.BrandProfile", on_delete=models.CASCADE, related_name="orders", verbose_name="Shop",
    )
    platform = models.CharField(max_length=10, choices=Platform.choices, verbose_name="Sàn")
    external_id = models.CharField(max_length=64, verbose_name="Mã đơn hàng")
    status = models.CharField(max_length=255, blank=True, verbose_name="Trạng thái (gốc)")
    ordered_at = models.DateTimeField(null=True, blank=True, verbose_name="Ngày đặt hàng")

    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Tổng giá bán sản phẩm")
    buyer_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Người mua thanh toán")
    platform_fee = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Tổng phí sàn")
    shipping_fee = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Phí vận chuyển người bán trả")
    refund_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Số tiền hoàn")

    is_cancelled = models.BooleanField(default=False, verbose_name="Đã hủy")
    is_returned = models.BooleanField(default=False, verbose_name="Trả hàng / hoàn tiền")
    deducted_manual = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True, verbose_name="Bị trừ nhập tay (ghi đè)")
    return_cost = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Chi phí hoàn/hủy shop chịu")
    goods_received_back = models.BooleanField(default=False, verbose_name="Đã nhận lại hàng hoàn")
    stage = models.CharField(max_length=30, choices=Stage.choices, blank=True, default="", verbose_name="Giai đoạn hủy/hoàn")

    raw = models.JSONField(default=list, blank=True, verbose_name="Toàn bộ trường gốc từ file")

    class Meta:
        verbose_name = "Đơn Hàng"
        verbose_name_plural = "Đơn Hàng"
        ordering = ["-ordered_at"]
        unique_together = ("profile", "platform", "external_id")

    def __str__(self):
        return f"{self.get_platform_display()} {self.external_id}"


class OrderLine(TimeStampedModel, UUIDModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="lines")
    sku = models.CharField(max_length=120, blank=True, verbose_name="SKU")
    name = models.CharField(max_length=500, blank=True, verbose_name="Tên sản phẩm")
    variation = models.CharField(max_length=300, blank=True, default="", verbose_name="Phân loại / biến thể")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Số lượng")
    line_total = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Thành tiền")
    cost_unit = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True, verbose_name="Giá nhập / cái")

    class Meta:
        verbose_name = "Dòng Đơn Hàng"
        verbose_name_plural = "Dòng Đơn Hàng"


class ProductCost(TimeStampedModel, UUIDModel):
    """Giá nhập của một sản phẩm, khóa theo SKU (sku:XXX) hoặc tên (name:...)."""
    profile = models.ForeignKey(
        "core.BrandProfile", on_delete=models.CASCADE, related_name="product_costs", verbose_name="Shop",
    )
    key = models.CharField(max_length=520, verbose_name="Khóa khớp")
    display_name = models.CharField(max_length=500, blank=True, verbose_name="Tên hiển thị")
    unit_cost = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Giá nhập / cái")

    class Meta:
        verbose_name = "Giá Nhập Sản Phẩm"
        verbose_name_plural = "Giá Nhập Sản Phẩm"
        unique_together = ("profile", "key")

    def __str__(self):
        return f"{self.display_name or self.key}: {self.unit_cost}"


class AdSpend(TimeStampedModel, UUIDModel):
    """Chi phí quảng cáo đã khấu trừ từ tài khoản sàn, ghi theo ngày."""
    profile = models.ForeignKey("core.BrandProfile", on_delete=models.CASCADE, related_name="ad_spends", verbose_name="Shop")
    platform = models.CharField(max_length=10, choices=Platform.choices, default=Platform.TIKTOK, verbose_name="Sàn")
    ref_id = models.CharField(max_length=64, verbose_name="ID tham chiếu")
    spend_date = models.DateField(verbose_name="Ngày khấu trừ")
    amount = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Số tiền quảng cáo")

    class Meta:
        verbose_name = "Chi Phí Quảng Cáo"
        verbose_name_plural = "Chi Phí Quảng Cáo"
        unique_together = ("profile", "platform", "ref_id", "spend_date")
