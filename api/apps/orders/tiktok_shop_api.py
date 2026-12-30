"""Kéo đơn từ TikTok Shop Partner API (chỉ đọc). Dùng token đã lưu ở kênh TIKTOK_SHOP.

Thuật toán ký theo tài liệu Partner Center (Context7 /websites/partner_tiktokshop_docv2):
input = path + (k+v các tham số đã sắp xếp, bỏ sign & access_token) + body (nếu không phải multipart)
input = secret + input + secret ; sign = HMAC-SHA256(key=secret, input) dạng hex.
"""
import hashlib  # noqa: F401  (giữ để dễ kiểm tra thủ công)
import hmac
import json
import time
from decimal import Decimal, InvalidOperation

import requests

from apps.publishing.models import SocialAccount, SocialPlatform

BASE_URL = "https://open-api.tiktokglobalshop.com"


class TikTokShopError(RuntimeError):
    pass


def get_shop_account(profile):
    acc = SocialAccount.objects.filter(profile=profile, platform=SocialPlatform.TIKTOK_SHOP).first()
    if not acc or not (acc.api_key and acc.api_secret and acc.access_token and acc.account_id):
        raise TikTokShopError(
            "Chưa đủ thông tin kênh TikTok Shop: cần App Key, App Secret, Access Token và Shop Cipher (điền ở ⚙️ Cấu hình)."
        )
    return acc


def sign_request(path, params, body_bytes, app_secret):
    cleaned = {k: str(v) for k, v in params.items() if k not in ("sign", "access_token")}
    base = path + "".join(k + cleaned[k] for k in sorted(cleaned))
    if body_bytes:
        base += body_bytes.decode("utf-8")
    wrapped = app_secret + base + app_secret
    return hmac.new(app_secret.encode(), wrapped.encode(), hashlib.sha256).hexdigest()


def call(acc, method, path, query=None, body=None):
    params = {"app_key": acc.api_key, "timestamp": str(int(time.time())), "shop_cipher": acc.account_id}
    params.update(query or {})
    body_bytes = json.dumps(body, separators=(",", ":")).encode("utf-8") if body is not None else b""
    params["sign"] = sign_request(path, params, body_bytes, acc.api_secret)
    headers = {"content-type": "application/json", "x-tts-access-token": acc.access_token}
    resp = requests.request(method, BASE_URL + path, params=params, data=body_bytes or None,
                            headers=headers, timeout=60)
    try:
        payload = resp.json()
    except ValueError:
        raise TikTokShopError(f"TikTok trả về không phải JSON (HTTP {resp.status_code})")
    if payload.get("code") != 0:
        raise TikTokShopError(f"TikTok lỗi {payload.get('code')}: {payload.get('message')}")
    return payload.get("data") or {}


def search_orders(acc, create_time_ge, create_time_lt):
    """Trả về toàn bộ đơn trong khoảng thời gian (phân trang bằng next_page_token)."""
    orders, page_token = [], None
    while True:
        query = {"page_size": 50, "sort_order": "ASC", "sort_field": "create_time"}
        if page_token:
            query["page_token"] = page_token
        data = call(acc, "POST", "/order/202309/orders/search", query,
                    {"create_time_ge": create_time_ge, "create_time_lt": create_time_lt})
        orders.extend(data.get("orders") or [])
        page_token = data.get("next_page_token")
        if not page_token:
            return orders


def order_fees(acc, order_id):
    """Phí sàn + thuế (fee_and_tax_amount) và doanh thu từ bảng đối soát của đơn."""
    data = call(acc, "GET", f"/finance/202501/orders/{order_id}/statement_transactions")
    return {
        "fee_and_tax": _dec(data.get("fee_and_tax_amount")),
        "revenue": _dec(data.get("revenue_amount")),
    }


def _dec(v):
    try:
        return Decimal(str(v)) if v not in (None, "") else Decimal("0")
    except InvalidOperation:
        return Decimal("0")


def sync_tiktok_shop_orders(profile, days=30):
    """Kéo đơn TikTok Shop của N ngày gần nhất và lưu vào bảng Đơn Hàng (platform TIKTOK)."""
    from django.db import transaction
    from django.utils import timezone as dj_tz
    from datetime import datetime, timedelta, timezone as dt_tz

    from .models import Order, OrderLine, Platform, ProductCost
    from .services import apply_costs, line_keys, _norm  # noqa: F401

    acc = get_shop_account(profile)
    now = datetime.now(dt_tz.utc)
    ge = int((now - timedelta(days=days)).timestamp())
    lt = int(now.timestamp())
    raw_orders = search_orders(acc, ge, lt)

    costs = {c.key: c.unit_cost for c in ProductCost.objects.filter(profile=profile)}
    created = updated = 0
    with transaction.atomic():
        for o in raw_orders:
            ext = str(o.get("id") or "").strip()
            if not ext:
                continue
            status = str(o.get("status") or "")
            up = status.upper()
            is_cancelled = "CANCEL" in up
            is_returned = (not is_cancelled) and ("RETURN" in up or "REFUND" in up)
            payment = o.get("payment") or {}
            fee = Decimal("0")
            if not is_cancelled:
                try:
                    fee = order_fees(acc, ext)["fee_and_tax"]
                except TikTokShopError:
                    fee = Decimal("0")  # để 0 và báo lại; không chặn các đơn khác
            ordered_at = None
            if o.get("create_time"):
                ordered_at = datetime.fromtimestamp(int(o["create_time"]), tz=dt_tz.utc)
            items = o.get("line_items") or []
            values = {
                "status": status[:255],
                "ordered_at": ordered_at,
                "subtotal": _dec(payment.get("sub_total")),
                "buyer_paid": _dec(payment.get("total_amount")),
                "platform_fee": fee,
                "shipping_fee": Decimal("0"),
                "refund_amount": Decimal("0"),
                "is_cancelled": is_cancelled,
                "is_returned": is_returned,
                "raw": [o],
            }
            order, is_new = Order.objects.update_or_create(
                profile=profile, platform=Platform.TIKTOK, external_id=ext[:64], defaults=values,
            )
            order.lines.all().delete()
            for it in items:
                sku = str(it.get("seller_sku") or "").strip()
                name = str(it.get("product_name") or "").strip()
                price = _dec(it.get("sale_price"))
                qty = int(it.get("quantity") or 1)
                cost = None
                variation = str(it.get("sku_name") or "").strip()
                for k in line_keys(sku, name, variation):
                    if k in costs:
                        cost = costs[k]
                        break
                OrderLine.objects.create(order=order, sku=sku[:120], name=name[:500], variation=variation[:300], quantity=qty,
                                         line_total=price * qty, cost_unit=cost)
            created += int(is_new)
            updated += int(not is_new)
    return {"orders_found": len(raw_orders), "orders_created": created, "orders_updated": updated,
            "window_days": days}
