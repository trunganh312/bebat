from decimal import Decimal

from django.test import TestCase

from apps.core.models import BrandProfile

from .models import Order, OrderLine, ProductCost
from .services import apply_costs, financials, import_orders

CSV = (
    "Mã đơn hàng,Trạng thái đơn hàng,Ngày đặt hàng,Tên sản phẩm,SKU sản phẩm,Số lượng,"
    "Tổng giá bán (sản phẩm),Tổng số tiền người mua thanh toán,Phí dịch vụ,Phí thanh toán,"
    "Phí vận chuyển mà người bán trả,Số tiền hoàn lại\n"
    "TEST001,Hoàn thành,21-12-2026 10:00,Bể bạt tròn 3m PVC,BT3PVC,2,\"2.000.000\",\"2.100.000\",\"100.000\",\"30.000\",\"20.000\",0\n"
    "TEST001,Hoàn thành,21-12-2026 10:00,Phụ kiện rốn xả,RX1,1,\"100.000\",\"2.100.000\",\"100.000\",\"30.000\",\"20.000\",0\n"
    "TEST002,Đã hủy,22-12-2026 09:00,Bể bạt tròn 3m PVC,BT3PVC,1,\"1.000.000\",\"0\",\"0\",\"0\",\"0\",\"0\"\n"
)


class OrderImportTests(TestCase):
    def setUp(self):
        self.profile = BrandProfile.objects.create(name="Shop test")

    def test_import_groups_rows_and_computes_net(self):
        result = import_orders(self.profile, "SHOPEE", CSV.encode("utf-8"), "orders.csv")
        self.assertEqual(result["orders_created"], 2)
        order = Order.objects.get(profile=self.profile, external_id="TEST001")
        self.assertEqual(order.lines.count(), 2)
        self.assertEqual(order.buyer_paid, Decimal("2100000"))
        self.assertEqual(order.platform_fee, Decimal("130000"))
        fin = financials(order, list(order.lines.all()))
        self.assertEqual(fin["net"], Decimal("1950000"))
        self.assertTrue(fin["missing_cost"])  # chưa khai báo giá nhập

    def test_cancelled_order_is_not_counted(self):
        import_orders(self.profile, "SHOPEE", CSV.encode("utf-8"), "orders.csv")
        order = Order.objects.get(profile=self.profile, external_id="TEST002")
        self.assertTrue(order.is_cancelled)
        fin = financials(order, list(order.lines.all()))
        self.assertFalse(fin["counted"])
        self.assertEqual(fin["profit"], Decimal("0"))

    def test_cost_price_applies_to_lines_and_profit(self):
        ProductCost.objects.create(profile=self.profile, key="sku:BT3PVC", display_name="Bể PVC", unit_cost=Decimal("600000"))
        import_orders(self.profile, "SHOPEE", CSV.encode("utf-8"), "orders.csv")
        order = Order.objects.get(profile=self.profile, external_id="TEST001")
        fin = financials(order, list(order.lines.all()))
        self.assertTrue(fin["missing_cost"])  # RX1 chưa có giá nhập
        ProductCost.objects.create(profile=self.profile, key="sku:RX1", display_name="Rốn", unit_cost=Decimal("50000"))
        apply_costs(self.profile)
        fin = financials(order, list(order.lines.all()))
        self.assertFalse(fin["missing_cost"])
        self.assertEqual(fin["cost"], Decimal("1250000"))
        self.assertEqual(fin["profit"], Decimal("700000"))

    def test_rejects_unrelated_file(self):
        with self.assertRaises(ValueError):
            import_orders(self.profile, "SHOPEE", b"a,b\n1,2\n", "x.csv")
