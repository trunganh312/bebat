"""Danh mục model AI, giá bằng đồng Việt Nam. Giá đổi thì sửa ở đây.

apivn.vn: bảng giá https://apivn.vn/gia/ xem ngày 30/12/2026. fal.ai: giá USD ngày 29/12/2026, quy đổi 26.000đ.
"""
from decimal import Decimal

# Model ảnh phải nhận ảnh tham chiếu, nếu không sản phẩm vẽ ra sẽ sai. 9router bỏ mất ảnh này (thử ngày 30/12/2026) nên không dùng.
IMAGE_MODELS = {
    "gpt-image-2.5": {
        "name": "GPT Image 2.5", "provider": "apivn", "endpoint": "gpt-image-2.5",
        "price": Decimal("60"), "extra": {},
    },
    "nano-banana": {
        "name": "Nano Banana", "provider": "fal", "endpoint": "fal-ai/nano-banana/edit",
        "price": Decimal("1035"), "extra": {},
    },
    "nano-banana-2": {
        "name": "Nano Banana 2 (đẹp hơn)", "provider": "fal", "endpoint": "fal-ai/nano-banana-2/edit",
        "price": Decimal("2080"), "extra": {"resolution": "1K"},
    },
}

# price là giá mỗi giây; talks: người trong clip nói được, khớp miệng
VIDEO_MODELS = {
    # Veo luôn trả clip 8 giây và tính tiền đủ 8 giây, dù xin ngắn hơn (thử ngày 30/12/2026)
    "veo-3.1-lite": {
        "name": "Veo 3.1 (người nói được)", "provider": "apivn", "endpoint": "veo-3.1-lite",
        "price": Decimal("400"), "durations": [8], "talks": True, "extra": {},
    },
    "kling-4.0": {
        "name": "Kling 4.0", "provider": "apivn", "endpoint": "kling-v4.0",
        "price": Decimal("500"), "durations": [5], "extra": {},
    },
    "kling-2.5-turbo-pro": {
        "name": "Kling 2.5 Turbo Pro", "provider": "fal",
        "endpoint": "fal-ai/kling-video/v2.5-turbo/pro/image-to-video",
        "price": Decimal("1820"), "durations": [5, 10],
        "image_field": "image_url", "duration_type": str, "extra": {},
    },
    "wan-3.0-480p": {
        "name": "Wan 3.0 · 480p", "provider": "fal", "endpoint": "alibaba/wan-3.0/image-to-video",
        "price": Decimal("1300"), "durations": [4, 5, 6, 8, 10],
        "image_field": "start_image_url", "duration_type": int,
        "extra": {"resolution": "480p", "aspect_ratio": "9:16", "audio": False},
    },
    "wan-3.0-720p": {
        "name": "Wan 3.0 · 720p", "provider": "fal", "endpoint": "alibaba/wan-3.0/image-to-video",
        "price": Decimal("2600"), "durations": [4, 5, 6, 8, 10],
        "image_field": "start_image_url", "duration_type": int,
        "extra": {"resolution": "720p", "aspect_ratio": "9:16", "audio": False},
    },
}

MODELS = {"compose": IMAGE_MODELS, "video": VIDEO_MODELS}


def default_model(kind: str) -> str:
    """Model đầu tiên đã có key; chưa có key nào thì lấy model đầu danh mục."""
    from .providers import is_ready

    models = MODELS[kind]
    return next((k for k, m in models.items() if is_ready(m["provider"])), next(iter(models)))


def node_cost(node) -> Decimal:
    data = node.get("data") or {}
    if node["type"] == "compose":
        return IMAGE_MODELS[data["model"]]["price"]
    if node["type"] == "video":
        return VIDEO_MODELS[data["model"]]["price"] * data["duration"]
    return Decimal("0")


def public_catalog() -> dict:
    """Model của fal.ai chỉ hiện khi máy có FAL_KEY; còn lại luôn hiện để xem giá và chạy giả lập."""
    from .providers import is_ready

    def listed(models):
        return [
            {"id": k, "name": m["name"], "price": float(m["price"]), "talks": bool(m.get("talks")),
             **({"durations": m["durations"]} if "durations" in m else {})}
            for k, m in models.items() if m["provider"] != "fal" or is_ready("fal")
        ]

    return {"image": listed(IMAGE_MODELS), "video": listed(VIDEO_MODELS)}
