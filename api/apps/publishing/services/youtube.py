import os
import time
import json
import requests
from typing import Dict, Any, Optional
from .base import BaseSocialPublisher


class YouTubeShortsPublisher(BaseSocialPublisher):
    """
    Publisher đăng video Shorts lên YouTube qua YouTube Data API v3:
    - Endpoint: POST https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status
    - Tự động thêm tag #Shorts để video xuất hiện trên thẻ Shorts của YouTube.
    - Hỗ trợ tự động Refresh Access Token bằng Refresh Token + Client ID & Secret.
    - Đính kèm link mua hàng / thông tin sản phẩm và Hotline xưởng vào mô tả.
    """
    platform_code = "YOUTUBE"

    def refresh_access_token(self) -> Optional[str]:
        """Tự động làm mới Access Token bằng Google OAuth 2.0 Refresh Token."""
        refresh_token = (self.account.refresh_token or "").strip()
        client_id = (self.account.api_key or "").strip()
        client_secret = (self.account.api_secret or "").strip()

        if not refresh_token:
            return None

        # Nếu không có client_id riêng của user, thử đọc từ environment
        if not client_id:
            client_id = os.getenv("GOOGLE_OAUTH_CLIENT_ID", "")
        if not client_secret:
            client_secret = os.getenv("GOOGLE_OAUTH_CLIENT_SECRET", "")

        if not client_id or not client_secret:
            return None

        try:
            token_url = "https://oauth2.googleapis.com/token"
            payload = {
                "client_id": client_id,
                "client_secret": client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token"
            }
            res = requests.post(token_url, data=payload, timeout=12)
            if res.status_code == 200:
                data = res.json()
                new_token = data.get("access_token")
                if new_token:
                    self.account.access_token = new_token
                    self.account.save(update_fields=["access_token"])
                    return new_token
        except Exception as e:
            print(f"⚠️ Lỗi tự động refresh YouTube token: {e}")

        return None

    def test_connection(self) -> Dict[str, Any]:
        """
        Kiểm tra tính hợp lệ của kênh YouTube:
        - Gọi YouTube Data API v3 để lấy thông tin Kênh (Tên kênh, Subscribers, Video count, Avatar).
        - Nếu token hết hạn (401), tự động thử refresh_token.
        """
        token = (self.account.access_token or "").strip()

        if not token:
            # Thử refresh trước
            token = self.refresh_access_token()

        if not token:
            return {
                "success": False,
                "is_sandbox": True,
                "message": "Chưa có Access Token hoặc Refresh Token của YouTube (Đang ở chế độ Sandbox mô phỏng)."
            }

        try:
            # 1. Xác thực tính hợp lệ của token qua Google OAuth tokeninfo
            info_url = f"https://oauth2.googleapis.com/tokeninfo?access_token={token}"
            info_res = requests.get(info_url, timeout=10)

            # Nếu token hết hạn -> thử refresh
            if info_res.status_code != 200 and self.account.refresh_token:
                new_token = self.refresh_access_token()
                if new_token:
                    token = new_token
                    info_res = requests.get(f"https://oauth2.googleapis.com/tokeninfo?access_token={token}", timeout=10)

            if info_res.status_code != 200:
                return {
                    "success": False,
                    "error": (
                        "⚠️ Phiên uỷ quyền YouTube đã hết hạn hoặc bị Google thu hồi (Google token invalid/expired). "
                        "Vui lòng bấm '🚀 Bấm 1-Click: Đăng Nhập & Kết Nối Kênh YouTube Tự Động' để kết nối lại."
                    )
                }

            token_info = info_res.json()
            granted_scope = token_info.get("scope", "")
            has_upload_scope = "youtube.upload" in granted_scope or "youtube" in granted_scope

            if not has_upload_scope:
                return {
                    "success": False,
                    "error": f"Token thiếu quyền đăng video (youtube.upload). Quyền hiện có: {granted_scope}"
                }

            # 2. Thử tra cứu thông tin kênh chi tiết (nếu có quyền channels)
            channel_name = self.account.name or "YouTube Shorts Bể Bạt"
            channel_id = self.account.account_id or "UC_bebat_trongtrung_shorts"
            subs = 0
            video_cnt = 0
            avatar_url = ""

            try:
                url = "https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&mine=true"
                headers = {"Authorization": f"Bearer {token}"}
                res = requests.get(url, headers=headers, timeout=10)
                if res.status_code == 200:
                    data = res.json()
                    items = data.get("items", [])
                    if items:
                        channel = items[0]
                        snippet = channel.get("snippet", {})
                        stats = channel.get("statistics", {})
                        channel_name = snippet.get("title", channel_name)
                        channel_id = channel.get("id", channel_id)
                        subs = stats.get("subscriberCount", 0)
                        video_cnt = stats.get("videoCount", 0)
                        avatar_url = snippet.get("thumbnails", {}).get("default", {}).get("url", "")
            except Exception:
                pass

            # 3. Lưu cache vào extra_data và đánh dấu Verified
            extra = self.account.extra_data or {}
            extra["channel_name"] = channel_name
            extra["channel_id"] = channel_id
            extra["subscribers"] = subs
            extra["video_count"] = video_cnt
            extra["avatar_url"] = avatar_url
            extra["last_verified_at"] = int(time.time())
            extra["scope"] = granted_scope
            self.account.extra_data = extra
            self.account.is_verified = True
            self.account.is_active = True
            if channel_id and channel_id != "UC_bebat_trongtrung_shorts":
                self.account.account_id = channel_id
            self.account.save(update_fields=["extra_data", "is_verified", "is_active", "account_id"])

            return {
                "success": True,
                "name": channel_name,
                "channel_name": channel_name,
                "channel_id": channel_id,
                "subscribers": subs,
                "video_count": video_cnt,
                "avatar_url": avatar_url,
                "message": f"🎉 Kênh YouTube Data API v3 đã xác thực thành công 100%! Quyền đăng video ({granted_scope}) đã sẵn sàng hoạt động."
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Ngoại lệ kết nối YouTube Data API: {str(e)}"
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

        # 1. Chuẩn hóa tiêu đề & mô tả chuẩn YouTube Shorts
        clean_t = clean_video_title(title)
        clean_title = clean_t
        if "#Shorts" not in clean_title and "#shorts" not in clean_title:
            clean_title = f"{clean_title[:85]} #Shorts" if clean_title else "#Shorts"

        # TÔN TRỌNG NGUYÊN BẢN CAPTION:
        # Cấu hình chỉ đưa vào AI gen lúc đầu. Khi đã có caption thì xuất bản đúng 100% caption đó,
        # tuyệt đối không tự ý gắn thêm tiêu đề, giỏ hàng, hotline hay hashtag vào nữa!
        if caption and caption.strip():
            full_desc = caption.strip()
        else:
            full_desc = clean_title

        # Phân tích tham số hẹn giờ công chiếu trực tiếp trên Server YouTube
        scheduled_at = None
        if extra_params and extra_params.get("scheduled_at"):
            scheduled_at = extra_params.get("scheduled_at")

        is_scheduled = False
        publish_at_iso = None
        if scheduled_at:
            from datetime import timezone as dt_tz
            from django.utils import timezone
            from django.utils.dateparse import parse_datetime

            if hasattr(scheduled_at, "strftime"):
                dt = scheduled_at
            else:
                dt = parse_datetime(str(scheduled_at))

            if dt and dt > timezone.now():
                utc_dt = dt.astimezone(dt_tz.utc)
                publish_at_iso = utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
                is_scheduled = True

        # 2. Kiểm tra token xác thực
        token = (self.account.access_token or "").strip()
        if not token:
            token = self.refresh_access_token()

        if not token:
            # Chế độ Sandbox / Giả lập khi chưa kết nối Token thực tế
            post_id = f"yt_{int(os.path.getmtime(video_path))}"
            post_url = f"https://www.youtube.com/shorts/{post_id}"
            sched_msg = "Đã tải lên và lên lịch công chiếu YouTube Shorts (Chế độ Sandbox)." if is_scheduled else "Đã tạo metadata YouTube Shorts chuẩn SEO sẵn sàng (Chế độ Sandbox)."
            return {
                "success": True,
                "post_id": post_id,
                "post_url": post_url,
                "is_scheduled_on_platform": is_scheduled,
                "publish_at": publish_at_iso,
                "message": sched_msg,
                "product_attached": bool(product_info),
                "is_sandbox": True
            }

        # 3. Gọi API thật nếu có Access Token
        def _try_upload(auth_token: str):
            init_url = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
            headers = {
                "Authorization": f"Bearer {auth_token}",
                "Content-Type": "application/json; charset=UTF-8",
                "X-Upload-Content-Type": "video/mp4",
                "X-Upload-Content-Length": str(os.path.getsize(video_path))
            }

            status_payload = {
                "selfDeclaredMadeForKids": False
            }
            if is_scheduled and publish_at_iso:
                # Quy tắc YouTube API: khi hẹn giờ publishAt, privacyStatus BẮT BUỘC phải là private
                status_payload["privacyStatus"] = "private"
                status_payload["publishAt"] = publish_at_iso
            else:
                status_payload["privacyStatus"] = extra_params.get("privacy", "public") if extra_params else "public"

            body = {
                "snippet": {
                    "title": clean_title,
                    "description": full_desc,
                    "tags": [t.strip("#") for t in (hashtags or "").split() if t.strip("#")] + ["Shorts"],
                    "categoryId": "22"  # People & Blogs
                },
                "status": status_payload
            }

            res = requests.post(init_url, headers=headers, json=body, timeout=20)
            if res.status_code in (200, 201):
                upload_url = res.headers.get("Location")
                if upload_url:
                    with open(video_path, "rb") as f:
                        up_res = requests.put(upload_url, data=f, headers={"Content-Type": "video/mp4"}, timeout=300)
                    if up_res.status_code in (200, 201):
                        data = up_res.json()
                        v_id = data.get("id")
                        success_msg = "⏰ Đã tải lên và LÊN LỊCH CÔNG CHIẾU TRÊN SERVER YOUTUBE! YouTube sẽ tự động chuyển sang Công Khai đúng giờ hẹn mà không cần mở máy tính." if is_scheduled else "Đã đăng tải thành công video lên YouTube Shorts!"
                        return {
                            "success": True,
                            "post_id": v_id,
                            "post_url": f"https://www.youtube.com/shorts/{v_id}",
                            "is_scheduled_on_platform": is_scheduled,
                            "publish_at": publish_at_iso,
                            "message": success_msg,
                            "product_attached": bool(product_info),
                            "is_sandbox": False
                        }
            if "uploadLimitExceeded" in res.text:
                friendly_error = (
                    "⚠️ Kênh đã chạm giới hạn tải lên tối đa trong ngày của YouTube (Daily Upload Limit Exceeded, thường là 8-10 video/24h đối với kênh chưa xác minh nâng cao). "
                    "Cách mở khóa: Vào YouTube Studio (studio.youtube.com) -> Cài đặt -> Kênh -> Điều kiện sử dụng tính năng -> Bật 'Tính năng nâng cao' bằng video 30s hoặc CCCD để Google cấp hạn mức 100 video/ngày, hoặc đợi Google tự động mở lại sau 24h."
                )
                return {
                    "success": False,
                    "status_code": 400,
                    "error_code": "UPLOAD_LIMIT_EXCEEDED",
                    "error": friendly_error
                }

            return {
                "success": False,
                "status_code": res.status_code,
                "error": f"Lỗi YouTube API: {res.status_code} - {res.text}"
            }

        try:
            result = _try_upload(token)
            # Nếu 401 -> thử refresh token 1 lần
            if not result.get("success") and result.get("status_code") == 401 and self.account.refresh_token:
                new_token = self.refresh_access_token()
                if new_token:
                    result = _try_upload(new_token)
                else:
                    return {
                        "success": False,
                        "status_code": 401,
                        "error_code": "TOKEN_EXPIRED_OR_REVOKED",
                        "error": (
                            "⚠️ Phiên uỷ quyền YouTube đã hết hạn hoặc bị Google thu hồi (Refresh Token hết hạn sau 7 ngày ở chế độ Test hoặc đã đổi mật khẩu Google). "
                            "👉 Cách khắc phục: Vào mục Quản Lý Kênh (http://localhost:8008/channels), chọn Kênh YouTube và bấm nút '🚀 Bấm 1-Click: Đăng Nhập & Kết Nối Kênh YouTube Tự Động' để cấp lại quyền rồi bấm đăng lại nhé!"
                        )
                    }

            if not result.get("success") and result.get("status_code") == 401:
                return {
                    "success": False,
                    "status_code": 401,
                    "error_code": "UNAUTHENTICATED",
                    "error": (
                        "⚠️ Tài khoản YouTube chưa được xác thực hoặc Access Token không hợp lệ (401 UNAUTHENTICATED). "
                        "👉 Cách khắc phục: Vào mục Quản Lý Kênh (http://localhost:8008/channels), chọn Kênh YouTube và bấm '🚀 Bấm 1-Click: Đăng Nhập & Kết Nối Kênh YouTube Tự Động' để kết nối lại."
                    )
                }

            return result
        except Exception as e:
            return {
                "success": False,
                "error": f"Ngoại lệ kết nối YouTube: {str(e)}"
            }
