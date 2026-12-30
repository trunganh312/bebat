from collections import defaultdict
from decimal import Decimal

from django.db.models import Q
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.models import get_request_profile

from .models import Order, OrderLine, Platform, ProductCost, Stage
from .services import apply_costs, financials, import_orders, line_keys
from .tiktok_shop_api import TikTokShopError, sync_tiktok_shop_orders


def _money(d):
    return float(d or 0)


def _filtered_orders(request, profile, extra=True):
    qs = Order.objects.filter(profile=profile).prefetch_related("lines")
    platform = (request.query_params.get("platform") or "").strip().upper()
    if platform in (Platform.SHOPEE, Platform.TIKTOK):
        qs = qs.filter(platform=platform)
    if extra:
        status_f = (request.query_params.get("status") or "").strip()
        if status_f:
            qs = qs.filter(status=status_f)
        stage = (request.query_params.get("stage") or "").strip().upper()
        if stage in Stage.values:
            qs = qs.filter(stage=stage)
        elif stage == "NORMAL":
            qs = qs.filter(stage="")
    q = (request.query_params.get("q") or "").strip()
    if q:
        qs = qs.filter(Q(external_id__icontains=q) | Q(lines__name__icontains=q) | Q(lines__sku__icontains=q)).distinct()
    date_from = (request.query_params.get("from") or "").strip()
    date_to = (request.query_params.get("to") or "").strip()
    if date_from:
        qs = qs.filter(ordered_at__date__gte=date_from)
    if date_to:
        qs = qs.filter(ordered_at__date__lte=date_to)
    return qs.order_by("-ordered_at", "-created_at")


def _serialize(order, detail=False):
    lines = list(order.lines.all())
    fin = financials(order, lines)
    received = fin["received"]
    deducted = fin["deducted"]
    data = {
        "id": str(order.id),
        "platform": order.platform,
        "platform_label": order.get_platform_display(),
        "external_id": order.external_id,
        "status": order.status,
        "ordered_at": order.ordered_at.isoformat() if order.ordered_at else None,
        "product_names": " | ".join(l.name for l in lines if l.name),
        "skus": ", ".join(sorted({l.sku for l in lines if l.sku})),
        "quantity": sum(l.quantity for l in lines),
        "subtotal": _money(order.subtotal),
        "buyer_paid": _money(order.buyer_paid),
        "platform_fee": _money(order.platform_fee),
        "shipping_fee": _money(order.shipping_fee),
        "refund_amount": _money(order.refund_amount),
        "is_cancelled": order.is_cancelled,
        "is_returned": order.is_returned,
        "stage": order.stage,
        "goods_received_back": order.goods_received_back,
        "stage_label": Stage(order.stage).label if order.stage else "",
        "return_cost": _money(order.return_cost),
        "received": _money(received),
        "deducted": _money(deducted),
        "deducted_manual": _money(order.deducted_manual) if order.deducted_manual is not None else None,
        "net_price": _money(fin["net"]),
        "cost_total": _money(fin["cost"]),
        "profit": _money(fin["profit"]),
        "missing_cost": fin["missing_cost"],
        "counted": fin["counted"],
        "lines": [
            {"sku": l.sku, "name": l.name, "variation": l.variation, "quantity": l.quantity, "line_total": _money(l.line_total),
             "cost_unit": _money(l.cost_unit) if l.cost_unit is not None else None}
            for l in lines
        ],
    }
    if detail:
        data["raw"] = order.raw
    return data


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    pagination_class = None

    def get_queryset(self):
        return _filtered_orders(self.request, get_request_profile(self.request))

    def list(self, request, *args, **kwargs):
        return Response([_serialize(o) for o in self.get_queryset()])

    def retrieve(self, request, *args, **kwargs):
        return Response(_serialize(self.get_object(), detail=True))

    @action(detail=True, methods=["post"], url_path="return-cost")
    def return_cost(self, request, pk=None):
        order = self.get_object()
        try:
            amount = Decimal(str(request.data.get("amount", "0")).replace(".", "").replace(",", ".") or "0")
        except Exception:
            return Response({"detail": "Số tiền không hợp lệ"}, status=status.HTTP_400_BAD_REQUEST)
        if amount < 0:
            return Response({"detail": "Số tiền không được âm"}, status=status.HTTP_400_BAD_REQUEST)
        order.return_cost = amount
        order.save(update_fields=["return_cost", "updated_at"])
        return Response({"id": str(order.id), "return_cost": _money(order.return_cost)})

    @action(detail=True, methods=["post"], url_path="goods-received-back")
    def goods_received_back(self, request, pk=None):
        order = self.get_object()
        if not (order.is_returned or order.stage in (Stage.CANCEL_IN_TRANSIT, Stage.CANCEL_AFTER_DELIVERY)):
            return Response({"detail": "Chỉ đánh dấu được cho đơn hoàn hoặc giao không thành công."}, status=status.HTTP_400_BAD_REQUEST)
        order.goods_received_back = bool(request.data.get("received", True))
        order.save(update_fields=["goods_received_back", "updated_at"])
        return Response({"id": str(order.id), "goods_received_back": order.goods_received_back})


def _empty_bucket():
    return {"orders": 0, "sold_orders": 0, "cancelled": 0, "returned": 0,
            "subtotal": Decimal("0"), "buyer_paid": Decimal("0"), "fees": Decimal("0"),
            "shipping": Decimal("0"), "refund": Decimal("0"), "net": Decimal("0"),
            "cost": Decimal("0"), "return_cost": Decimal("0"), "profit": Decimal("0"), "missing_cost_orders": 0,
            "by_stage": {s.value: 0 for s in Stage}, "by_status": {}}


def _add(bucket, order, fin):
    bucket["orders"] += 1
    bucket["cancelled"] += int(order.is_cancelled)
    if order.stage:
        bucket["by_stage"][order.stage] += 1
    bucket["by_status"][order.status] = bucket["by_status"].get(order.status, 0) + 1
    bucket["returned"] += int(order.is_returned)
    bucket["subtotal"] += order.subtotal
    bucket["buyer_paid"] += order.buyer_paid
    bucket["fees"] += order.platform_fee
    bucket["shipping"] += order.shipping_fee
    bucket["refund"] += order.refund_amount
    bucket["return_cost"] += order.return_cost or Decimal("0")
    bucket["profit"] += fin["profit"]
    if fin["counted"]:
        bucket["sold_orders"] += 1
        bucket["net"] += fin["net"]
        bucket["cost"] += fin["cost"]
        bucket["missing_cost_orders"] += int(fin["missing_cost"])


def _bucket_out(b):
    return {k: (float(v) if isinstance(v, Decimal) else v) for k, v in b.items()}


class OrderSummaryAPIView(APIView):
    def get(self, request):
        profile = get_request_profile(request)
        per_platform = defaultdict(_empty_bucket)
        total = _empty_bucket()
        for order in _filtered_orders(request, profile):
            fin = financials(order, list(order.lines.all()))
            _add(per_platform[order.platform], order, fin)
            _add(total, order, fin)
        out = {p: _bucket_out(per_platform[p]) for p in (Platform.SHOPEE, Platform.TIKTOK) if p in per_platform}
        out["ALL"] = _bucket_out(total)
        # Chi phí quảng cáo theo khoảng ngày đang chọn (chỉ áp dụng cho TikTok).
        from .models import AdSpend
        ads = AdSpend.objects.filter(profile=profile)
        d_from = (request.query_params.get("from") or "").strip()
        d_to = (request.query_params.get("to") or "").strip()
        if d_from:
            ads = ads.filter(spend_date__gte=d_from)
        if d_to:
            ads = ads.filter(spend_date__lte=d_to)
        ad_total = sum((a.amount for a in ads), Decimal("0"))
        out["ALL"]["ad_cost"] = float(ad_total)
        out["ALL"]["profit_after_ad"] = float(total["profit"] - ad_total)
        if "TIKTOK" in out:
            out["TIKTOK"]["ad_cost"] = float(ad_total)
            out["TIKTOK"]["profit_after_ad"] = out["TIKTOK"]["profit"] - float(ad_total)
        # Số đếm theo giai đoạn/trạng thái luôn tính trên sàn + khoảng ngày, không bị lọc bởi lựa chọn đang chọn.
        counts = {"ALL": {"by_stage": {x.value: 0 for x in Stage}, "by_status": {}}}
        for order in _filtered_orders(request, profile, extra=False):
            for key in ("ALL", order.platform):
                c = counts.setdefault(key, {"by_stage": {x.value: 0 for x in Stage}, "by_status": {}})
                if order.stage:
                    c["by_stage"][order.stage] += 1
                c["by_status"][order.status] = c["by_status"].get(order.status, 0) + 1
        for key, c in counts.items():
            if key in out:
                out[key]["by_stage"] = c["by_stage"]
                out[key]["by_status"] = c["by_status"]
        return Response(out)


class OrderImportAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        profile = get_request_profile(request)
        platform = (request.data.get("platform") or "").upper()
        upload = request.FILES.get("file")
        if platform not in (Platform.SHOPEE, Platform.TIKTOK):
            return Response({"detail": "platform phải là SHOPEE hoặc TIKTOK"}, status=status.HTTP_400_BAD_REQUEST)
        if not upload:
            return Response({"detail": "Thiếu file báo cáo đơn (.xlsx hoặc .csv)"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            result = import_orders(profile, platform, upload.read(), upload.name)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)


class UnmappedProductsAPIView(APIView):
    """Sản phẩm trong đơn chưa có giá nhập, để nhập giá ngay trên màn hình."""

    def get(self, request):
        profile = get_request_profile(request)
        groups = {}
        lines = OrderLine.objects.filter(order__profile=profile, cost_unit__isnull=True).select_related("order")
        for line in lines:
            keys = line_keys(line.sku, line.name, line.variation)
            if not keys:
                continue
            key = keys[0]
            g = groups.setdefault(key, {"key": key, "sku": line.sku, "name": line.name, "variation": line.variation,
                                        "quantity": 0, "orders": set()})
            g["quantity"] += line.quantity
            g["orders"].add(line.order_id)
        out = [{"key": g["key"], "sku": g["sku"], "name": g["name"], "variation": g["variation"], "quantity": g["quantity"],
                "order_count": len(g["orders"])} for g in groups.values()]
        out.sort(key=lambda x: -x["order_count"])
        return Response(out)


class ProductCostSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCost
        fields = ["id", "key", "display_name", "unit_cost"]
        read_only_fields = ["id"]


class ProductCostViewSet(viewsets.ModelViewSet):
    serializer_class = ProductCostSerializer
    pagination_class = None

    def get_queryset(self):
        return ProductCost.objects.filter(profile=get_request_profile(self.request)).order_by("display_name", "key")

    def perform_create(self, serializer):
        profile = get_request_profile(self.request)
        serializer.save(profile=profile)
        apply_costs(profile)

    def perform_update(self, serializer):
        serializer.save()
        apply_costs(get_request_profile(self.request))

    def perform_destroy(self, instance):
        profile = instance.profile
        instance.delete()
        apply_costs(profile)


class TikTokShopSyncAPIView(APIView):
    """Kéo đơn TikTok Shop bằng token đã lưu ở kênh TIKTOK_SHOP."""

    def post(self, request):
        profile = get_request_profile(request)
        try:
            days = max(1, min(int(request.data.get("days") or 30), 90))
        except (TypeError, ValueError):
            days = 30
        try:
            return Response(sync_tiktok_shop_orders(profile, days=days))
        except TikTokShopError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)


class SettlementImportAPIView(APIView):
    """Nhập file quyết toán TikTok (Tài chính > Giao dịch) để ghi bị trừ/về tay theo đơn."""
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        from .services import import_settlement
        profile = get_request_profile(request)
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "Thiếu file quyết toán"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            result = import_settlement(profile, upload.read(), upload.name)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)
