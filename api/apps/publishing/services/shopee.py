import os
import sys
import time
import logging
from typing import Dict, Any, Optional

from .base import BaseSocialPublisher

logger = logging.getLogger(__name__)


def _profile_key(account) -> str:
    profile = getattr(account, "profile", None)
    if not profile:
        return "default"
    return str(getattr(profile, "slug", None) or getattr(profile, "id", None) or "default")


class ShopeeVideoPublisher(BaseSocialPublisher):
    """
    Đăng Shopee Video thật qua Kênh Người Bán (banhang.shopee.vn) bằng trình duyệt tự động:
    - Mỗi shop 1 phiên đăng nhập riêng (shop mới tự mở cửa sổ để người dùng đăng nhập 1 lần).
    - Tiêu đề (<=150 ký tự) với hashtag thật, gắn đúng sản phẩm theo Item ID (hoặc tên), đăng ngay hoặc hẹn giờ.
    - Chỉ báo thành công khi Shopee xác nhận ("Đăng thành công").
    """
    platform_code = "SHOPEE"

    def test_connection(self) -> Dict[str, Any]:
        """Mở cửa sổ để người dùng đăng nhập Kênh Người Bán Shopee của shop (nếu chưa đăng nhập)."""
        from .shopee_video_automator import ShopeeVideoAutomator
        automator = ShopeeVideoAutomator(headless=False, profile_key=_profile_key(self.account))
        if automator.is_connected():
            res = {"success": True, "message": "Shop đã kết nối Kênh Người Bán Shopee."}
        else:
            res = automator.connect()
        if res.get("success"):
            self.account.is_verified = True
            self.account.is_active = True
            self.account.save(update_fields=["is_verified", "is_active"])
        return res

    def publish(
        self,
        video_path: str,
        title: str,
        caption: str = "",
        hashtags: str = "",
        product_info: Optional[Dict[str, Any]] = None,
        extra_params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        if not os.path.exists(video_path):
            return {"success": False, "error": f"Không tìm thấy file video tại: {video_path}"}

        from .tiktok import _merge_caption_hashtags
        from apps.publishing.utils import clean_video_title

        text = _merge_caption_hashtags((caption or "").strip() or clean_video_title(title), hashtags)

        profile = getattr(self.account, "profile", None)
        product_id = ""
        product_title = ""
        if product_info:
            product_id = str(product_info.get("product_id") or "")
            product_title = product_info.get("product_title") or ""
        if not product_id and profile:
            product_id = getattr(profile, "default_shopee_product_id", "") or ""
        if not product_title and profile:
            product_title = getattr(profile, "default_shopee_product_title", "") or ""

        # Giờ hẹn (nếu có và ở tương lai) -> Shopee hẹn giờ trực tiếp trên máy chủ của họ
        schedule_dt = None
        scheduled_at = (extra_params or {}).get("scheduled_at")
        if scheduled_at:
            from django.utils import timezone
            from django.utils.dateparse import parse_datetime
            dt = scheduled_at if hasattr(scheduled_at, "timestamp") else parse_datetime(str(scheduled_at))
            if dt and dt > timezone.now():
                schedule_dt = timezone.localtime(dt).replace(tzinfo=None)

        extra = extra_params or {}
        dry_run = bool(extra.get("dry_run", False))
        default_headless = sys.platform.startswith("linux") and not bool(os.environ.get("DISPLAY"))
        headless = bool(extra["headless"]) if "headless" in extra else default_headless

        try:
            from .shopee_video_automator import ShopeeVideoAutomator
            res = ShopeeVideoAutomator(headless=headless, profile_key=_profile_key(self.account)).publish(
                video_path=video_path,
                caption=text,
                product_title=product_title,
                product_id=product_id,
                schedule_datetime=schedule_dt,
                dry_run=dry_run,
                cover_time_ratio=extra.get("cover_time_ratio"),
            )
        except Exception as e:
            logger.error(f"❌ Ngoại lệ chạy ShopeeVideoAutomator: {e}")
            return {"success": False, "error": f"Lỗi hệ thống Shopee Video: {e}"}

        if not res.get("success"):
            return {"success": False, "error": res.get("error") or "Shopee Video thất bại mà không có thông báo chi tiết.", "screenshot": res.get("screenshot", "")}
        return {
            "success": True,
            "post_id": f"shopee_studio_{int(time.time())}",
            "post_url": "https://banhang.shopee.vn/creator-center/video-upload/manage/posted",
            "is_scheduled_on_platform": res.get("is_scheduled", False),
            "message": res.get("message", "Đã đăng Shopee Video."),
            "product_attached": res.get("product_attached", False),
            "cover_applied": res.get("cover_applied", False),
            "screenshot": res.get("screenshot", ""),
            "is_browser_automated": True,
        }
