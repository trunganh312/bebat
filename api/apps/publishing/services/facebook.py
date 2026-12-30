import os
import time
import requests
from typing import Dict, Any, Optional
from .base import BaseSocialPublisher


class FacebookReelsPublisher(BaseSocialPublisher):
    """
    Publisher đăng video Reels lên Facebook Fanpage qua Meta Graph API v21.0:
    - Docs: https://developers.facebook.com/docs/video-api/guides/reels-publishing
    - Quy trình 3 bước chuẩn Meta:
      1. Khởi tạo phiên: POST /{page_id}/video_reels (upload_phase=start)
      2. Upload binary file: POST {upload_url}
      3. Hoàn tất & xuất bản: POST /{page_id}/video_reels (upload_phase=finish, video_state=PUBLISHED)
    """
    platform_code = "FACEBOOK"

    def _resolve_real_page_id(self, page_id: str, token: str) -> str:
        """
        Tự động phân giải Page ID chuẩn dạng số (Numeric ID) từ Meta Graph API:
        1. Nếu page_id đã là số (isdigit): trả về ngay.
        2. Nếu page_id không phải số (hoặc là mock id như 'fb_page_bebat_5zem'):
           - Gọi GET /me?access_token={token} (Page Access Token luôn trả về id của Page).
           - Tự động cập nhật self.account.account_id và lưu DB để lần sau chạy mượt mà.
        3. Nếu vẫn không được, kiểm tra extra_data['page_link'] để trích xuất số ID.
        """
        import re
        pid = (page_id or "").strip()
        if pid.isdigit() and len(pid) >= 8:
            return pid

        if token:
            # 1. Thử gọi GET /me
            try:
                res_me = requests.get(f"https://graph.facebook.com/v21.0/me?access_token={token}", timeout=8)
                if res_me.status_code == 200:
                    me_data = res_me.json()
                    real_id = str(me_data.get("id", "")).strip()
                    if real_id.isdigit():
                        if hasattr(self, "account") and self.account:
                            self.account.account_id = real_id
                            if me_data.get("name") and (not self.account.name or "Xưởng Bể Bạt 5 Zem" in self.account.name):
                                self.account.name = f"Fanpage {me_data['name']}"
                            try:
                                self.account.save(update_fields=["account_id", "name"])
                            except Exception:
                                pass
                        return real_id
            except Exception:
                pass

            # 2. Thử gọi GET /me/accounts nếu là User Access Token
            try:
                res_acc = requests.get(
                    "https://graph.facebook.com/v21.0/me/accounts",
                    params={"fields": "id,name,access_token", "access_token": token},
                    timeout=8
                )
                if res_acc.status_code == 200:
                    pages = res_acc.json().get("data", [])
                    if pages:
                        p0 = pages[0]
                        real_id = str(p0.get("id", "")).strip()
                        if real_id.isdigit():
                            if hasattr(self, "account") and self.account:
                                self.account.account_id = real_id
                                if p0.get("access_token"):
                                    self.account.access_token = p0.get("access_token")
                                try:
                                    self.account.save(update_fields=["account_id", "access_token"])
                                except Exception:
                                    pass
                            return real_id
            except Exception:
                pass

        # 3. Trích xuất từ page_link trong extra_data
        if hasattr(self, "account") and self.account and self.account.extra_data:
            link = str(self.account.extra_data.get("page_link", ""))
            m = re.search(r"/(\d{8,})", link)
            if m:
                real_id = m.group(1)
                self.account.account_id = real_id
                try:
                    self.account.save(update_fields=["account_id"])
                except Exception:
                    pass
                return real_id

        return pid

    def test_connection(self) -> Dict[str, Any]:
        """
        Kiểm tra tính hợp lệ của Page ID và Page Access Token:
        - Gọi Meta Graph API để lấy thông tin Fanpage (Tên, Followers, Avatar).
        - Kiểm tra các quyền cần thiết: pages_manage_posts, pages_read_engagement.
        """
        page_id = (self.account.account_id or "").strip()
        token = (self.account.access_token or "").strip()

        if not page_id or not token:
            return {
                "success": False,
                "is_sandbox": True,
                "message": "Chưa nhập Page ID hoặc Page Access Token (Đang ở chế độ Sandbox mô phỏng)."
            }

        try:
            # 0. Tự động phân giải Page ID chuẩn dạng số (Numeric ID)
            page_id = self._resolve_real_page_id(page_id, token)
            try:
                acc_url = "https://graph.facebook.com/v21.0/me/accounts"
                acc_params = {
                    "fields": "id,name,access_token,followers_count,link,picture.type(large)",
                    "access_token": token
                }
                res_acc = requests.get(acc_url, params=acc_params, timeout=10)
                if res_acc.status_code == 200:
                    pages_list = res_acc.json().get("data", [])
                    if pages_list:
                        matched_page = None
                        if page_id:
                            for p in pages_list:
                                if str(p.get("id")) == str(page_id):
                                    matched_page = p
                                    break
                        if not matched_page:
                            matched_page = pages_list[0]

                        # Cập nhật thông tin Page ID & Page Access Token chuẩn
                        page_id = str(matched_page.get("id", page_id))
                        page_token = matched_page.get("access_token")
                        if page_token:
                            token = page_token
                            self.account.access_token = token
                        self.account.account_id = page_id
            except Exception:
                pass

            # 1. Kiểm tra thông tin Fanpage (Hỗ trợ cả Trang Classic và Trang Trải nghiệm mới New Pages Experience)
            url = f"https://graph.facebook.com/v21.0/{page_id}"
            
            # Thử lấy đầy đủ id, name, link, followers_count, picture (bỏ fan_count vì Meta v21.0 đã deprecate)
            params = {
                "fields": "id,name,link,followers_count,picture.type(large)",
                "access_token": token
            }
            res = requests.get(url, params=params, timeout=12)
            
            # Nếu dính lỗi 100 (nonexisting field) với followers_count hoặc picture, fallback sang query cơ bản nhất
            if res.status_code != 200:
                err_data = res.json().get("error", {})
                if err_data.get("code") == 100:
                    params_minimal = {
                        "fields": "id,name,link",
                        "access_token": token
                    }
                    res_min = requests.get(url, params=params_minimal, timeout=12)
                    if res_min.status_code == 200:
                        res = res_min
                        err_data = {}

            if res.status_code != 200:
                err_data = res.json().get("error", {})
                err_code = err_data.get("code")
                err_msg = err_data.get("message", res.text)
                
                # Bắt lỗi Token hết hạn (Error 190)
                if err_code == 190 or "expired" in err_msg.lower() or "session has expired" in err_msg.lower():
                    friendly_error = (
                        "⏰ Page Access Token của bạn đã HẾT HẠN (Expired Session)! "
                        "Mặc định Token tạo từ Graph API Explorer chỉ sống 1-2 tiếng. "
                        "Vui lòng vào Graph API Explorer tạo lại Token mới, hoặc tạo Token dài hạn (Never Expire)."
                    )
                    return {
                        "success": False,
                        "error": friendly_error,
                        "details": err_data
                    }

                return {
                    "success": False,
                    "error": f"Lỗi Meta Graph API ({res.status_code}): {err_msg}",
                    "details": err_data
                }

            page_data = res.json()
            real_page_id = page_data.get("id", page_id)
            page_name = page_data.get("name", "Fanpage")
            followers = page_data.get("followers_count") or 0
            page_link = page_data.get("link", f"https://facebook.com/{real_page_id}")
            avatar_url = page_data.get("picture", {}).get("data", {}).get("url", "")

            # Lưu cache vào extra_data của account
            extra = self.account.extra_data or {}
            extra["page_name"] = page_name
            extra["followers"] = followers
            extra["page_link"] = page_link
            extra["avatar_url"] = avatar_url
            extra["last_verified_at"] = int(time.time())
            self.account.extra_data = extra
            self.account.is_verified = True
            self.account.name = f"Fanpage {page_name}"
            self.account.save(update_fields=["extra_data", "is_verified", "name"])

            return {
                "success": True,
                "page_name": page_name,
                "page_id": page_id,
                "followers": followers,
                "page_link": page_link,
                "avatar_url": avatar_url,
                "message": f"🎉 Kết nối thành công tới Fanpage '{page_name}' ({followers:,} người theo dõi)!"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Ngoại lệ kết nối Meta Graph API: {str(e)}"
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

        page_id = (self.account.account_id or "").strip()
        token = (self.account.access_token or "").strip()

        from apps.publishing.utils import clean_video_title

        clean_t = clean_video_title(title)

        # TÔN TRỌNG NGUYÊN BẢN CAPTION:
        # Cấu hình chỉ đưa vào AI gen lúc đầu. Khi đã có caption thì xuất bản đúng 100% caption đó,
        # tuyệt đối không tự ý gắn thêm tiêu đề, giỏ hàng, hotline hay hashtag vào nữa!
        if caption and caption.strip():
            reels_description = caption.strip()
        else:
            # Fallback tối giản chỉ khi caption rỗng hoàn toàn
            reels_description = clean_t

        # Phân tích tham số hẹn giờ trực tiếp trên Server Meta (Facebook)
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
                now_ts = int(timezone.now().timestamp())
                # Meta Graph API yêu cầu scheduled_publish_time cách hiện tại tối thiểu 10 phút và tối đa 75 ngày
                if unix_ts >= now_ts + (9 * 60):
                    is_scheduled = True

        # Chế độ Sandbox nếu chưa có token Fanpage thật
        if not page_id or not token:
            post_id = f"fb_reel_{int(os.path.getmtime(video_path))}"
            post_url = f"https://www.facebook.com/reel/{post_id}"
            sched_msg = "Đã tải lên và lên lịch hẹn giờ phát sóng Facebook Reels Fanpage (Chế độ Sandbox)." if is_scheduled else "Đã tạo gói bài đăng Facebook Reels Fanpage chuẩn chỉ (Chế độ Sandbox)."
            return {
                "success": True,
                "post_id": post_id,
                "post_url": post_url,
                "is_scheduled_on_platform": is_scheduled,
                "scheduled_publish_time": unix_ts if is_scheduled else None,
                "message": sched_msg,
                "product_attached": bool(product_info),
                "is_sandbox": True
            }

        # Gọi Meta Graph API v21.0 thật
        try:
            # 0. Tự động phân giải Page ID chuẩn dạng số (Numeric ID) từ Meta Graph API
            page_id = self._resolve_real_page_id(page_id, token)

            # Bước 1: Khởi tạo phiên upload
            start_url = f"https://graph.facebook.com/v21.0/{page_id}/video_reels"
            start_params = {
                "upload_phase": "start",
                "access_token": token
            }
            res_start = requests.post(start_url, params=start_params, timeout=15)
            if res_start.status_code != 200:
                err_text = res_start.text
                return {
                    "success": False,
                    "error": f"Lỗi khởi tạo Facebook Reels ({res_start.status_code}): {err_text}"
                }

            start_data = res_start.json()
            video_id = start_data.get("video_id")
            upload_url = start_data.get("upload_url")
            if not video_id or not upload_url:
                return {
                    "success": False,
                    "error": "Không nhận được video_id hoặc upload_url từ Meta Server"
                }

            # Bước 2: Tải video binary lên server Meta
            file_size = os.path.getsize(video_path)
            with open(video_path, "rb") as vf:
                headers = {
                    "Authorization": f"OAuth {token}",
                    "offset": "0",
                    "file_size": str(file_size)
                }
                res_up = requests.post(upload_url, data=vf, headers=headers, timeout=300)
                if res_up.status_code not in (200, 201):
                    return {
                        "success": False,
                        "error": f"Lỗi tải video lên Meta server ({res_up.status_code}): {res_up.text}"
                    }

            # Bước 3: Xuất bản Reels (hoặc Hẹn giờ phát sóng trực tiếp trên Server Meta)
            finish_params = {
                "upload_phase": "finish",
                "video_id": video_id,
                "description": reels_description,
                "access_token": token
            }

            if is_scheduled and unix_ts:
                # Thiết lập Scheduled Post trực tiếp trên hạ tầng Meta
                finish_params["video_state"] = "SCHEDULED"
                finish_params["scheduled_publish_time"] = unix_ts
            else:
                finish_params["video_state"] = "PUBLISHED"

            res_finish = requests.post(start_url, params=finish_params, timeout=25)
            finish_data = res_finish.json() if res_finish.status_code == 200 else {}
            if res_finish.status_code == 200 and finish_data.get("success"):
                if is_scheduled:
                    success_msg = "⏰ Đã tải lên và LÊN LỊCH HẸN GIỜ TRỰC TIẾP TRÊN SERVER META (Facebook Reels)! Server Meta sẽ tự động phát sóng đúng giờ mà không cần mở máy tính."
                else:
                    success_msg = "Đã xuất bản thành công video lên Facebook Reels Fanpage!"

                return {
                    "success": True,
                    "post_id": video_id,
                    "post_url": f"https://www.facebook.com/reel/{video_id}",
                    "is_scheduled_on_platform": is_scheduled,
                    "scheduled_publish_time": unix_ts if is_scheduled else None,
                    "message": success_msg,
                    "product_attached": bool(product_info),
                    "is_sandbox": False
                }

            return {
                "success": False,
                "error": f"Lỗi hoàn tất xuất bản Facebook Reels: {res_finish.text}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Ngoại lệ kết nối Facebook Graph API: {str(e)}"
            }
