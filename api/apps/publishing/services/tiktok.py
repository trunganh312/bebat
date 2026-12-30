import os
import sys
import time
import logging
import requests
from typing import Dict, Any, Optional
from .base import BaseSocialPublisher

logger = logging.getLogger(__name__)


def _merge_caption_hashtags(caption: str, hashtags: str) -> str:
    """Ghép caption + hashtag, bỏ hashtag trùng (caption AI thường đã chứa sẵn hashtag) và bỏ hashtag lặp trong chính caption."""
    import re
    seen = set()

    def dedupe_tag(m):
        key = m.group(0).lower()
        if key in seen:
            return ""
        seen.add(key)
        return m.group(0)

    text = re.sub(r"#[\w]+", dedupe_tag, caption or "")
    text = re.sub(r"[ \t]{2,}", " ", text).strip()
    extra = [h for h in re.findall(r"#[\w]+", hashtags or "") if h.lower() not in seen]
    for h in extra:
        seen.add(h.lower())
    return (text + (" " + " ".join(extra) if extra else "")).strip()


class TikTokShopPublisher(BaseSocialPublisher):
    """
    Publisher đăng video lên TikTok kèm gắn Giỏ Hàng TikTok Shop (Product Anchor):
    - Docs: https://developers.tiktok.com/doc/content-posting-api-get-started/
    - Hỗ trợ gắn Product Anchor giỏ hàng màu vàng trực tiếp trên video TikTok.
    """
    platform_code = "TIKTOK"

    def test_connection(self) -> Dict[str, Any]:
        """
        Kiểm tra tính hợp lệ của Kênh TikTok:
        - Gọi TikTok Open API v2 user info để lấy username, avatar.
        - Nếu có token -> Live API thật.
        - Nếu chưa có token -> Sandbox mô phỏng.
        """
        token = (self.account.access_token or "").strip()
        if not token:
            # Chưa có token API -> kết nối bằng trình duyệt: mở cửa sổ để người dùng tự đăng nhập TikTok của shop
            from .tiktok_studio_automator import TikTokStudioAutomator
            profile = getattr(self.account, "profile", None)
            key = (getattr(profile, "slug", None) or getattr(profile, "id", None) or "default") if profile else "default"
            res = TikTokStudioAutomator(headless=False, profile_key=str(key)).connect()
            if res.get("success"):
                self.account.is_verified = True
                self.account.is_active = True
                self.account.save(update_fields=["is_verified", "is_active"])
            return res

        try:
            url = "https://open.tiktokapis.com/v2/user/info/"
            headers = {"Authorization": f"Bearer {token}"}
            params = {"fields": "open_id,union_id,avatar_url,display_name,username"}
            res = requests.get(url, headers=headers, params=params, timeout=12)

            if res.status_code != 200:
                return {
                    "success": False,
                    "error": f"Lỗi TikTok API ({res.status_code}): {res.text}"
                }

            data = res.json().get("data", {}).get("user", {})
            username = data.get("username") or data.get("display_name") or self.account.account_id
            avatar_url = data.get("avatar_url") or ""

            extra = self.account.extra_data or {}
            if avatar_url:
                extra["avatar_url"] = avatar_url
            self.account.extra_data = extra
            self.account.is_verified = True
            self.account.is_active = True
            self.account.name = f"TikTok - @{username}"
            self.account.save(update_fields=["extra_data", "is_verified", "is_active", "name"])

            return {
                "success": True,
                "name": f"@{username}",
                "username": username,
                "avatar_url": avatar_url,
                "message": f"🎉 Kênh TikTok '@{username}' đã kết nối API thành công 100%! Sẵn sàng xuất bản video + giỏ hàng."
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Ngoại lệ kết nối TikTok API: {str(e)}"
            }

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
            return {
                "success": False,
                "error": f"Không tìm thấy file video tại: {video_path}"
            }

        from apps.publishing.utils import clean_video_title

        token = self.account.access_token.strip()

        # Tiêu đề bài đăng TikTok: ưu tiên caption nguyên bản do AI sinh (cắt gọn 150 ký tự), không tự ý chèn text thừa
        clean_t = clean_video_title(title)
        if caption and caption.strip():
            c_text = caption.strip()
            tt_title = c_text if len(c_text) <= 150 else (c_text[:147] + "...")
        else:
            tt_title = clean_t[:150]

        # Thông tin giỏ hàng TikTok Shop (Lấy động theo cấu hình của Shop hiện tại)
        profile = getattr(self.account, "profile", None)
        product_id = ""
        product_title = ""
        if product_info:
            product_id = product_info.get("product_id") or ""
            product_title = product_info.get("product_title") or ""
        no_cart = bool(product_info and product_info.get("no_cart"))
        if no_cart:
            product_id = ""
            product_title = ""
        if not no_cart and not product_id:
            product_id = (profile.default_product_id if profile and profile.default_product_id else "") or self.account.default_product_id
        if not no_cart and not product_title:
            product_title = (profile.default_product_title if profile and profile.default_product_title else "") or self.account.default_product_title

        # Phân tích tham số hẹn giờ trực tiếp trên Server TikTok
        scheduled_at = None
        if extra_params and extra_params.get("scheduled_at"):
            scheduled_at = extra_params.get("scheduled_at")

        is_scheduled = False
        unix_ts = None
        if scheduled_at:
            from django.utils import timezone
            from django.utils.dateparse import parse_datetime

            if hasattr(scheduled_at, "timestamp"):
                dt = scheduled_at
            else:
                dt = parse_datetime(str(scheduled_at))

            if dt and dt > timezone.now():
                unix_ts = int(dt.timestamp())
                is_scheduled = True

        # Tự động hóa qua TikTok Studio Web nếu chưa có Token API hoặc được yêu cầu
        use_browser = (extra_params and extra_params.get("use_browser")) or not token
        if use_browser:
            dry_run = bool(extra_params and extra_params.get("dry_run", False))
            default_headless = sys.platform.startswith("linux") and not bool(os.environ.get("DISPLAY"))
            headless_mode = bool(extra_params.get("headless", default_headless)) if extra_params and "headless" in extra_params else default_headless
            try:
                from .tiktok_studio_automator import TikTokStudioAutomator
                profile_key = (getattr(profile, "slug", None) or getattr(profile, "id", None) or "default") if profile else "default"
                automator = TikTokStudioAutomator(headless=headless_mode, profile_key=str(profile_key))
                should_attach = bool(product_id or product_title)
                auto_res = automator.publish(
                    video_path=video_path,
                    caption=_merge_caption_hashtags(tt_title, hashtags),
                    product_id=product_id,
                    product_title=product_title,
                    product_query=product_id or product_title,
                    schedule_datetime=dt if is_scheduled else None,
                    dry_run=dry_run,
                    attach_product=should_attach,
                    cover_path=(extra_params or {}).get("cover_path", "")
                )
                if auto_res.get("success"):
                    return {
                        "success": True,
                        "post_id": f"tt_studio_{int(time.time()) if 'time' in globals() else 1}",
                        "post_url": "https://www.tiktok.com/tiktokstudio",
                        "is_scheduled_on_platform": auto_res.get("is_scheduled", False),
                        "message": auto_res.get("message", "Đã xuất bản qua TikTok Studio thành công."),
                        "product_attached": auto_res.get("product_attached", False),
                        "product_title": auto_res.get("product_title", ""),
                        "cover_applied": auto_res.get("cover_applied", False),
                        "screenshot": auto_res.get("screenshot", ""),
                        "is_browser_automated": True
                    }
                else:
                    err_msg = auto_res.get("error") or "TikTok Studio tự động hóa thất bại mà không có thông báo chi tiết."
                    logger.error(f"❌ TikTokStudioAutomator thất bại: {err_msg}")
                    return {
                        "success": False,
                        "error": err_msg,
                        "screenshot": auto_res.get("screenshot", "")
                    }
            except Exception as e_auto:
                logger.error(f"❌ Ngoại lệ chạy TikTokStudioAutomator: {e_auto}")
                return {
                    "success": False,
                    "error": f"Lỗi hệ thống TikTok Studio: {e_auto}"
                }

        # Chế độ Sandbox nếu không dùng trình duyệt và chưa có Token thật
        if not token:
            post_id = f"tt_publish_{int(os.path.getmtime(video_path))}"
            post_url = f"https://www.tiktok.com/@shop/video/{post_id}"
            sched_msg = f"Đã đóng gói và lên lịch hẹn giờ video TikTok + Giỏ hàng (Mã SP: {product_id or 'Chính Hãng'}) sẵn sàng xuất bản!" if is_scheduled else f"Đã đóng gói video TikTok + Giỏ hàng TikTok Shop (Mã SP: {product_id or 'Chính Hãng'}) sẵn sàng xuất bản!"
            return {
                "success": True,
                "post_id": post_id,
                "post_url": post_url,
                "is_scheduled_on_platform": is_scheduled,
                "schedule_time": unix_ts,
                "message": sched_msg,
                "product_attached": bool(product_id),
                "is_sandbox": True
            }

        # Gọi API TikTok thật
        try:
            init_url = "https://open.tiktokapis.com/v2/post/publish/video/init/"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json; charset=UTF-8"
            }

            # Mặc định lấy timestamp 50ms để TikTok bắt trọn Frame bìa có chữ Hook đẹp mắt ngoài Profile
            cover_ms = int(kwargs.get("cover_timestamp_ms", 50))
            post_info: Dict[str, Any] = {
                "title": tt_title,
                "privacy_level": "PUBLIC_TO_EVERYONE",
                "disable_duet": False,
                "disable_comment": False,
                "disable_stitch": False,
                "video_cover_timestamp_ms": cover_ms
            }

            if is_scheduled and unix_ts:
                post_info["schedule_time"] = unix_ts

            # Gắn giỏ hàng TikTok Shop nếu có Product ID
            if product_id:
                post_info["anchor_info"] = {
                    "anchor_type": "TIKTOK_SHOP",
                    "anchor_content": {
                        "product_id": str(product_id),
                        "product_title": str(product_title or "Bể bạt PVC 5 zem")
                    }
                }

            file_size = os.path.getsize(video_path)
            body = {
                "post_info": post_info,
                "source_info": {
                    "source": "FILE_UPLOAD",
                    "video_size": file_size,
                    "chunk_size": file_size,
                    "total_chunk_count": 1
                }
            }

            res = requests.post(init_url, json=body, headers=headers, timeout=20)
            if res.status_code == 200:
                data = res.json().get("data", {})
                publish_id = data.get("publish_id")
                upload_url = data.get("upload_url")
                if upload_url:
                    with open(video_path, "rb") as vf:
                        up_headers = {
                            "Content-Type": "video/mp4",
                            "Content-Range": f"bytes 0-{file_size - 1}/{file_size}"
                        }
                        requests.put(upload_url, data=vf, headers=up_headers, timeout=300)

                    success_msg = "⏰ Đã tải lên và LÊN LỊCH HẸN GIỜ TRÊN SERVER TIKTOK! TikTok sẽ tự động phát sóng video + giỏ hàng đúng giờ hẹn mà không cần mở máy tính." if is_scheduled else "Đã tải lên và gửi phê duyệt bài đăng TikTok + Giỏ hàng thành công!"
                    return {
                        "success": True,
                        "post_id": publish_id,
                        "post_url": f"https://www.tiktok.com/@bebat.trongtrung/video/{publish_id}",
                        "is_scheduled_on_platform": is_scheduled,
                        "schedule_time": unix_ts,
                        "message": success_msg,
                        "product_attached": bool(product_id)
                    }

            return {
                "success": False,
                "error": f"Lỗi TikTok API: {res.status_code} - {res.text}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Ngoại lệ kết nối TikTok: {str(e)}"
            }
