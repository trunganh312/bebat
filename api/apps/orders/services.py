"""Nhập file xuất đơn từ Shopee / TikTok, tính thực thu, giá nhập và lãi lỗ."""
import csv
import io
import re
import unicodedata
from collections import OrderedDict
from datetime import datetime
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import Order, OrderLine, ProductCost

# Từ khóa nhận diện cột (chữ thường, không dấu hoặc có dấu đều được). Thứ tự = ưu tiên.
FIELD_KEYWORDS = {
    "external_id": ["mã đơn hàng", "order id", "order_id", "mã đơn", "order number", "order no"],
    "status": ["trạng thái đơn hàng", "order status", "trạng thái đơn", "trạng thái"],
    "ordered_at": ["ngày đặt hàng", "thời gian đặt hàng", "created time", "order created", "ngày tạo đơn", "thời gian tạo đơn", "ngày tạo"],
    "product_name": ["tên sản phẩm", "product name"],
    "variation": ["variation", "tên phân loại", "phân loại hàng", "phân loại", "biến thể"],
    "sku": ["sku người bán", "seller sku", "mã sku", "sku sản phẩm", "sku"],
    "quantity": ["số lượng", "quantity", "qty"],
    "subtotal": ["tổng giá bán (sản phẩm)", "tổng giá bán", "sku subtotal after discount", "subtotal", "giá bán sản phẩm"],
    "buyer_paid": ["tổng số tiền người mua thanh toán", "người mua thanh toán", "total amount", "order amount"],
    "shipping_fee": ["phí vận chuyển mà người bán trả", "người bán trả", "seller shipping fee", "shipping fee paid by seller"],
    "refund": ["số tiền hoàn lại", "tổng tiền hoàn", "số tiền hoàn", "refund amount"],
    "shipped_at": ["shipped time", "thời gian giao hàng", "ngày giao hàng"],
    "delivered_at": ["delivered time", "thời gian nhận", "ngày nhận hàng", "ngày giao thành công"],
    "return_type": ["loại hủy/trả", "return type", "cancel type", "cancelation/return type", "cancellation/return type"],
}
# Cột phí sàn: tiêu đề chứa một trong các từ này và KHÔNG chứa từ loại trừ.
FEE_HINTS = ["phí", "fee", "commission", "hoa hồng"]
FEE_EXCLUDE = ["vận chuyển", "shipping", "người bán trả", "người mua", "hoàn", "refund", "tổng số tiền", "order amount", "giá bán"]
ID_HEADER_HINTS = ["mã đơn hàng", "order id", "order_id", "order number"]


def _norm(text):
    text = unicodedata.normalize("NFC", str(text or "")).strip().lower()
    return re.sub(r"\s+", " ", text)


def _money(value):
    if value is None or value == "":
        return Decimal("0")
    if isinstance(value, (int, float, Decimal)):
        return Decimal(str(value))
    s = re.sub(r"[^\d,.\-]", "", str(value))
    if re.fullmatch(r"-?\d{1,3}([.,]\d{3})+", s):
        s = re.sub(r"[.,]", "", s)
    else:
        s = s.replace(",", ".")
    try:
        return Decimal(s) if s not in ("", "-") else Decimal("0")
    except InvalidOperation:
        return Decimal("0")


def _int(value):
    try:
        return max(int(float(str(value).replace(",", ".").strip() or 0)), 0)
    except ValueError:
        return 0


DATE_FORMATS = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%d-%m-%Y %H:%M:%S", "%d-%m-%Y %H:%M",
                "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"]


def _datetime(value):
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        dt = value
    else:
        dt = None
        text = str(value).strip()
        for fmt in DATE_FORMATS:
            try:
                dt = datetime.strptime(text, fmt)
                break
            except ValueError:
                continue
        if dt is None:
            return None
    if timezone.is_naive(dt) and settings.USE_TZ:
        dt = timezone.make_aware(dt, timezone.get_current_timezone())
    return dt


def _read_table(data, filename):
    """Trả về (headers, records) từ xlsx hoặc csv. Tự tìm dòng tiêu đề."""
    name = (filename or "").lower()
    if name.endswith((".xlsx", ".xlsm")):
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        rows = [list(r) for r in wb.worksheets[0].iter_rows(values_only=True)]
    else:
        text = data.decode("utf-8-sig", errors="replace")
        rows = list(csv.reader(io.StringIO(text)))

    header_idx = None
    for i, row in enumerate(rows[:30]):
        cells = [_norm(c) for c in row]
        if any(h in c for c in cells for h in ID_HEADER_HINTS):
            header_idx = i
            break
    if header_idx is None:
        raise ValueError("Không thấy cột Mã đơn hàng / Order ID. File có đúng báo cáo đơn hàng không?")

    headers = [str(c or "").strip() for c in rows[header_idx]]
    records = []
    for row in rows[header_idx + 1:]:
        if not any(str(c or "").strip() for c in row):
            continue
        rec = {}
        for h, v in zip(headers, row):
            if h:
                rec[h] = v
        records.append(rec)
    return headers, records


def _map_columns(headers):
    normed = [(h, _norm(h)) for h in headers if h]
    mapping = {}
    for field, keywords in FIELD_KEYWORDS.items():
        found = None
        for kw in keywords:
            for h, n in normed:
                if n == kw:
                    found = h
                    break
            if found:
                break
        if not found:
            for kw in keywords:
                for h, n in normed:
                    if kw in n:
                        found = h
                        break
                if found:
                    break
        mapping[field] = found
    fee_cols = [h for h, n in normed
                if any(f in n for f in FEE_HINTS) and not any(x in n for x in FEE_EXCLUDE)
                and h not in mapping.values()]
    mapping["fee_cols"] = fee_cols
    return mapping


def _row_value(rec, col):
    return rec.get(col) if col else None


def line_keys(sku, name, variation=""):
    """Khóa giá nhập theo thứ tự ưu tiên: SKU → tên + phân loại → tên (dùng cho dữ liệu cũ)."""
    keys = []
    if sku:
        keys.append(f"sku:{sku.strip().upper()}")
    if name and variation:
        keys.append(f"nv:{_norm(name)}|{_norm(variation)}")
    if name:
        keys.append(f"name:{_norm(name)}")
    return keys


def _cost_lookup(costs, sku, name, variation=""):
    for k in line_keys(sku, name, variation):
        if k in costs:
            return costs[k]
    return None


@transaction.atomic
def import_orders(profile, platform, data, filename):
    headers, records = _read_table(data, filename)
    cols = _map_columns(headers)
    if not cols.get("status") and not cols.get("buyer_paid"):
        raise ValueError("File thiếu cột trạng thái và cột tiền người mua thanh toán — không nhận diện được báo cáo.")

    grouped = OrderedDict()
    for rec in records:
        ext = str(_row_value(rec, cols["external_id"]) or "").strip()
        if ext:
            grouped.setdefault(ext, []).append(rec)

    costs = {c.key: c.unit_cost for c in ProductCost.objects.filter(profile=profile)}
    created = updated = 0
    for ext, rows in grouped.items():
        first = rows[0]
        status = str(_row_value(first, cols["status"]) or "").strip()
        return_type = " ".join(str(_row_value(r, cols["return_type"]) or "") for r in rows)
        refund = max((_money(_row_value(r, cols["refund"])) for r in rows), default=Decimal("0"))
        is_cancelled = "hủy" in _norm(status) or "cancel" in _norm(status) or "hủy" in _norm(return_type)
        is_returned = (not is_cancelled) and (
            "trả hàng" in _norm(status) or "hoàn tiền" in _norm(status) or "return" in _norm(status)
            or "refund" in _norm(status) or "trả" in _norm(return_type) or "return" in _norm(return_type)
            or "refund" in _norm(return_type) or refund > 0
        )
        fee_total = max(
            (sum((_money(r.get(c)) for c in cols["fee_cols"]), Decimal("0")) for r in rows),
            default=Decimal("0"),
        )
        shipped = next((_datetime(_row_value(r, cols["shipped_at"])) for r in rows if _row_value(r, cols["shipped_at"])), None)
        delivered = next((_datetime(_row_value(r, cols["delivered_at"])) for r in rows if _row_value(r, cols["delivered_at"])), None)
        stage = classify_stage(is_cancelled, is_returned, shipped, delivered)
        values = {
            "stage": stage,
            "status": status[:255],
            "ordered_at": _datetime(_row_value(first, cols["ordered_at"])),
            "subtotal": sum((_money(_row_value(r, cols["subtotal"])) for r in rows), Decimal("0")),
            "buyer_paid": max((_money(_row_value(r, cols["buyer_paid"])) for r in rows), default=Decimal("0")),
            "platform_fee": fee_total,
            "shipping_fee": max((_money(_row_value(r, cols["shipping_fee"])) for r in rows), default=Decimal("0")),
            "refund_amount": refund,
            "is_cancelled": is_cancelled,
            "is_returned": is_returned,
            "raw": [{k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in r.items()} for r in rows],
        }
        order, is_new = Order.objects.update_or_create(
            profile=profile, platform=platform, external_id=ext[:64], defaults=values,
        )
        order.lines.all().delete()
        for r in rows:
            sku = str(_row_value(r, cols["sku"]) or "").strip()
            name = str(_row_value(r, cols["product_name"]) or "").strip()
            variation = str(_row_value(r, cols["variation"]) or "").strip()
            qty = _int(_row_value(r, cols["quantity"])) or 1
            line_total = _money(_row_value(r, cols["subtotal"]))
            OrderLine.objects.create(
                order=order, sku=sku[:120], name=name[:500], variation=variation[:300], quantity=qty,
                line_total=line_total, cost_unit=_cost_lookup(costs, sku, name, variation),
            )
        created += int(is_new)
        updated += int(not is_new)

    return {
        "rows_read": len(records),
        "orders_created": created,
        "orders_updated": updated,
        "columns_detected": {k: v for k, v in cols.items() if k != "fee_cols"} | {"fee_cols": cols["fee_cols"]},
    }


def classify_stage(is_cancelled, is_returned, shipped, delivered):
    """Phân nhóm đơn hủy/hoàn theo mốc thời gian: chưa giao, đang giao, hoặc đã nhận."""
    from .models import Stage
    if is_returned:
        return Stage.RETURN_AFTER_RECEIVE
    if not is_cancelled:
        return ""
    if delivered:
        return Stage.CANCEL_AFTER_DELIVERY
    if shipped:
        return Stage.CANCEL_IN_TRANSIT
    return Stage.CANCEL_BEFORE_SHIP


def apply_costs(profile):
    """Gán lại giá nhập cho mọi dòng đơn theo bảng giá nhập hiện tại của shop."""
    costs = {c.key: c.unit_cost for c in ProductCost.objects.filter(profile=profile)}
    lines = list(OrderLine.objects.filter(order__profile=profile))
    for line in lines:
        line.cost_unit = _cost_lookup(costs, line.sku, line.name, line.variation)
    OrderLine.objects.bulk_update(lines, ["cost_unit"], batch_size=500)


def financials(order, lines):
    """Bị trừ, về tay, giá vốn và lãi lỗ của một đơn.
    - Bị trừ = số nhập tay (nếu có) hoặc phí sàn + ship + hoàn + chi phí hoàn/hủy.
    - Về tay = người mua trả − bị trừ (đơn hủy/trả hàng: không có tiền người mua trả, chỉ còn khoản bị trừ âm).
    - Giá vốn chỉ tính cho đơn còn hiệu lực."""
    rc = order.return_cost or Decimal("0")
    counted = not (order.is_cancelled or order.is_returned)
    cost = Decimal("0")
    missing = False
    if counted:
        for line in lines:
            if line.cost_unit is None:
                missing = True
            else:
                cost += line.cost_unit * line.quantity
        computed = order.platform_fee + order.shipping_fee + order.refund_amount + rc
    else:
        computed = rc
    deducted = order.deducted_manual if order.deducted_manual is not None else computed
    received = (order.buyer_paid if counted else Decimal("0")) - deducted
    return {"net": received, "cost": cost, "return_cost": rc, "deducted": deducted, "received": received,
            "profit": received - cost, "missing_cost": missing, "counted": counted}


def import_settlement(profile, data, filename=""):
    """Đọc file quyết toán TikTok (sheet 'Chi tiết đơn hàng') và ghi 'Bị trừ' nhập tay cho từng đơn.
    Về tay = Tổng số tiền quyết toán. Bị trừ = người mua trả − về tay (đơn còn hiệu lực),
    hoặc = −về tay (đơn hủy/hoàn, vì khi đó chỉ còn khoản shop phải chịu)."""
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    ws = None
    for sheet in wb.worksheets:
        first = next(sheet.iter_rows(max_row=1, values_only=True), None)
        if first and first[0] and "ID đơn hàng" in str(first[0]):
            ws = sheet
            break
    if ws is None:
        raise ValueError("Không tìm thấy sheet 'Chi tiết đơn hàng' — đây có đúng file quyết toán (Giao dịch) của TikTok không?")
    rows = list(ws.iter_rows(values_only=True))
    header = [str(h or "").strip() for h in rows[0]]
    idx_id = header.index("ID đơn hàng/điều chỉnh")
    idx_type = header.index("Loại giao dịch")
    idx_settled = header.index("Tổng số tiền quyết toán")
    settled_by_order = {}
    for r in rows[1:]:
        if not r or r[idx_id] is None:
            continue
        if str(r[idx_type] or "").strip() != "Đơn hàng":
            continue
        oid = str(r[idx_id]).strip()
        settled_by_order[oid] = settled_by_order.get(oid, Decimal("0")) + _money(r[idx_settled])

    updated = missing = 0
    for oid, settled in settled_by_order.items():
        order = Order.objects.filter(profile=profile, platform="TIKTOK", external_id=oid).first()
        if order is None:
            missing += 1
            continue
        counted = not (order.is_cancelled or order.is_returned)
        order.deducted_manual = (order.buyer_paid - settled) if counted else -settled
        order.save(update_fields=["deducted_manual", "updated_at"])
        updated += 1
    ads = _import_ad_spend(profile, wb)
    return {"orders_in_file": len(settled_by_order), "updated": updated, "not_found": missing, "ad_rows": ads}


def _import_ad_spend(profile, wb):
    """Đọc dòng 'GMV thanh toán cho Quảng cáo TikTok' trong sheet Lịch sử rút tiền."""
    from datetime import datetime as _dt
    from .models import AdSpend
    sheet = next((sh for sh in wb.worksheets if sh.title.startswith("Lịch sử rút tiền")), None)
    if sheet is None:
        return 0
    rows = list(sheet.iter_rows(values_only=True))
    count = 0
    for r in rows[1:]:
        if not r or not r[0] or "Quảng cáo" not in str(r[0]):
            continue
        try:
            day = _dt.strptime(str(r[5] or r[2]).strip(), "%Y/%m/%d").date()
        except ValueError:
            continue
        amount = abs(_money(r[3]))
        AdSpend.objects.update_or_create(
            profile=profile, platform="TIKTOK", ref_id=str(r[1] or "").strip()[:64], spend_date=day,
            defaults={"amount": amount},
        )
        count += 1
    return count
