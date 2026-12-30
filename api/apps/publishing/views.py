import threading
import requests
from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from django.utils import timezone
from apps.videos.models import VideoRendered
from apps.core.models import get_request_profile
from .models import SocialAccount, PublishingTask, SocialPlatform
from .serializers import SocialAccountSerializer, PublishingTaskSerializer
from .services import execute_publishing_task, get_or_create_default_account, test_account_connection


class SocialAccountViewSet(viewsets.ModelViewSet):
    """Quản lý các tài khoản mạng xã hội được cô lập theo từng Shop / Môi trường."""
    serializer_class = SocialAccountSerializer

    def get_queryset(self):
        profile = get_request_profile(self.request)
        return SocialAccount.objects.filter(profile=profile)

    def perform_create(self, serializer):
        profile = get_request_profile(self.request)
        serializer.save(profile=profile)

    @action(detail=True, methods=["post"], url_path="test-connection")
    def test_connection(self, request, pk=None):
        """Xác thực kết nối API thật tới Facebook Fanpage hoặc YouTube Channel."""
        acc = self.get_object()
        res = test_account_connection(acc)
        return Response(res, status=status.HTTP_200_OK if res.get("success") else status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        """Lấy tổng hợp trạng thái các kênh kết nối của Shop hiện tại."""
        profile = get_request_profile(request)
        platforms = [SocialPlatform.TIKTOK, SocialPlatform.TIKTOK_SHOP, SocialPlatform.SHOPEE, SocialPlatform.FACEBOOK, SocialPlatform.YOUTUBE]
        result = []
        for p in platforms:
            acc = SocialAccount.objects.filter(platform=p, profile=profile).first()
            if not acc:
                acc = SocialAccount.objects.create(
                    platform=p,
                    profile=profile,
                    name=f"Kênh {p} - {profile.name}",
                    account_id=f"@{profile.name.lower().replace(' ', '')}",
                    default_product_id=profile.default_product_id or "SP_DEFAULT",
                    default_product_title=profile.default_product_title or f"Sản phẩm {profile.name}"
                )
            result.append({
                "id": str(acc.id),
                "platform": p,
                "platform_display": acc.get_platform_display(),
                "account_name": acc.name,
                "account_id": acc.account_id,
                "has_token": bool(acc.access_token or acc.refresh_token),
                "is_active": acc.is_active,
                "is_verified": acc.is_verified,
                "auto_publish_enabled": acc.auto_publish_enabled,
                "default_product_id": acc.default_product_id,
                "default_product_title": acc.default_product_title,
                "extra_data": acc.extra_data or {}
            })
        return Response(result)

    @action(detail=False, methods=["post"], url_path="fetch-facebook-pages")
    def fetch_facebook_pages(self, request):
        """Quét và trả về danh sách tất cả Fanpage mà Access Token này quản lý."""
        token = request.data.get("token", "").strip()
        if not token:
            profile = get_request_profile(request)
            acc = SocialAccount.objects.filter(platform=SocialPlatform.FACEBOOK, profile=profile).first()
            token = acc.access_token if acc else ""

        if not token:
            return Response({"error": "Vui lòng nhập Access Token từ Meta Graph API Explorer!"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # 1. Lấy thông tin tài khoản cá nhân đang cấp token
            u_res = requests.get("https://graph.facebook.com/v21.0/me", params={"fields": "id,name", "access_token": token}, timeout=10)
            user_info = u_res.json() if u_res.status_code == 200 else {}

            # 2. Lấy danh sách Fanpage (Hỗ trợ cả User Token và Page Token)
            pages = []
            acc_url = "https://graph.facebook.com/v21.0/me/accounts"
            acc_params = {
                "fields": "id,name,category,access_token,followers_count,link,picture.type(large)",
                "access_token": token
            }
            p_res = requests.get(acc_url, params=acc_params, timeout=12)
            if p_res.status_code == 200:
                pages_raw = p_res.json().get("data", [])
                for p in pages_raw:
                    pages.append({
                        "id": p.get("id"),
                        "name": p.get("name"),
                        "category": p.get("category", ""),
                        "followers": p.get("followers_count", 0),
                        "access_token": p.get("access_token", ""),
                        "avatar_url": p.get("picture", {}).get("data", {}).get("url", ""),
                        "link": p.get("link", f"https://facebook.com/{p.get('id')}")
                    })
            else:
                # Nếu là Page Token sẵn, me chính là Page
                m_res = requests.get(
                    "https://graph.facebook.com/v21.0/me",
                    params={"fields": "id,name,category,link,followers_count,picture.type(large)", "access_token": token},
                    timeout=10
                )
                if m_res.status_code == 200:
                    p = m_res.json()
                    pages.append({
                        "id": p.get("id"),
                        "name": p.get("name"),
                        "category": p.get("category", ""),
                        "followers": p.get("followers_count", 0),
                        "access_token": token,
                        "avatar_url": p.get("picture", {}).get("data", {}).get("url", ""),
                        "link": p.get("link", f"https://facebook.com/{p.get('id')}")
                    })
                else:
                    err_data = p_res.json().get("error", {})
                    return Response({
                        "error": f"Lỗi Meta Graph API: {err_data.get('message', p_res.text)}",
                        "details": err_data
                    }, status=status.HTTP_400_BAD_REQUEST)

            return Response({
                "success": True,
                "user_info": user_info,
                "count": len(pages),
                "pages": pages,
                "message": f"Tìm thấy {len(pages)} Fanpage thuộc quyền quản lý của {user_info.get('name', 'Tài khoản')}."
            })
        except Exception as e:
            return Response({"error": f"Ngoại lệ khi gọi Meta API: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=["post"], url_path="sync-products")
    def sync_products(self, request):
        """Đồng bộ sản phẩm mặc định sang cả 2 kênh TikTok Shop và Shopee Video."""
        profile = get_request_profile(request)
        product_id = request.data.get("product_id") or profile.default_product_id or "SP_BEBAT_5ZEM"
        product_title = request.data.get("product_title") or profile.default_product_title or f"Sản phẩm {profile.name}"

        # Cập nhật cho TikTok
        acc_tiktok, _ = SocialAccount.objects.get_or_create(platform=SocialPlatform.TIKTOK, profile=profile)
        acc_tiktok.default_product_id = product_id
        acc_tiktok.default_product_title = product_title
        acc_tiktok.save(update_fields=["default_product_id", "default_product_title"])

        # Cập nhật cho Shopee
        acc_shopee, _ = SocialAccount.objects.get_or_create(platform=SocialPlatform.SHOPEE, profile=profile)
        acc_shopee.default_product_id = product_id
        acc_shopee.default_product_title = product_title
        acc_shopee.save(update_fields=["default_product_id", "default_product_title"])

        return Response({
            "success": True,
            "product_id": product_id,
            "product_title": product_title,
            "message": f"Đã đồng bộ sản phẩm '{product_title}' (Mã: {product_id}) sang cả TikTok Shop & Shopee Video!"
        })


class PublishingTaskViewSet(viewsets.ModelViewSet):
    """Quản lý và theo dõi các nhiệm vụ xuất bản video của từng Shop."""
    serializer_class = PublishingTaskSerializer

    def get_queryset(self):
        profile = get_request_profile(self.request)
        return PublishingTask.objects.filter(profile=profile).order_by("-created_at")

    def perform_create(self, serializer):
        profile = get_request_profile(self.request)
        serializer.save(profile=profile)

    @action(detail=True, methods=["post"], url_path="publish-now")
    def publish_now(self, request, pk=None):
        """Kích hoạt đăng hoặc lên lịch trực tiếp trên nền tảng ngay lập tức."""
        task = self.get_object()
        task.status = PublishingTask.TaskStatus.PROCESSING
        task.save(update_fields=["status"])

        # Chạy ngầm trong Background Thread để không làm treo giao diện Web UI
        thread = threading.Thread(
            target=execute_publishing_task,
            args=(str(task.id),),
            daemon=True
        )
        thread.start()

        msg = f"⏰ Đang mở trình duyệt để lên lịch phát sóng vào lúc {task.scheduled_at.strftime('%H:%M ngày %d/%m/%Y')}!" if task.scheduled_at else f"🚀 Đang tiến hành xuất bản video #{str(task.id)[:8]} ngay lập tức!"
        return Response({
            "message": msg,
            "task_id": str(task.id)
        })

    @action(detail=True, methods=["post"], url_path="cancel-schedule")
    def cancel_schedule(self, request, pk=None):
        """Hủy lịch hẹn giờ đăng bài."""
        task = self.get_object()
        if task.status != PublishingTask.TaskStatus.SCHEDULED:
            return Response({"error": "Chỉ có thể hủy bài đăng đang ở trạng thái hẹn giờ!"}, status=status.HTTP_400_BAD_REQUEST)
        task.status = PublishingTask.TaskStatus.FAILED
        task.error_log = "Người dùng đã chủ động hủy lịch đăng hẹn giờ."
        task.save(update_fields=["status", "error_log"])
        return Response({"message": "✅ Đã hủy lịch hẹn giờ đăng bài thành công!"})

    @action(detail=False, methods=["post"], url_path="check-scheduled")
    def check_scheduled(self, request):
        """Trigger thủ công kiểm tra và đăng các task đến giờ hẹn."""
        from .services.scheduler import check_and_execute_scheduled_tasks
        check_and_execute_scheduled_tasks()
        return Response({"message": "Đã quét và kích hoạt các nhiệm vụ đến hạn!"})


_SLOT_LOCK = __import__("threading").Lock()


class NextSlotAPIView(APIView):
    """Xem trước khung giờ trống kế tiếp của shop hiện tại (cho nút 'Đăng theo khung giờ')."""

    def get(self, request):
        from .services.slots import compute_next_slot, normalize_slots
        profile = get_request_profile(request)
        slots = normalize_slots(getattr(profile, "posting_slots", None))
        raw = request.query_params.get("platforms", "")
        plats = [x.strip().upper() for x in raw.split(",") if x.strip()]
        nxt = compute_next_slot(profile, platforms=plats) if slots else None
        return Response({
            "slots": slots,
            "next_slot": timezone.localtime(nxt).isoformat() if nxt else None,
            "next_slot_label": timezone.localtime(nxt).strftime("%H:%M ngày %d/%m/%Y") if nxt else None,
        })


class PublishNowAPIView(APIView):
    """
    1-Click Xuất Bản Ngay Lập Tức Lên Đa Kênh (TikTok, Shopee, Facebook Reels, YouTube Shorts):
    - Đính kèm giỏ hàng sản phẩm Bể bạt Trọng Trung 5 Zem.
    - Chạy nền trong background thread.
    """
    def post(self, request):
        video_id = request.data.get("video_id")
        if not video_id:
            return Response({"error": "Vui lòng cung cấp video_id cần đăng!"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            rendered = VideoRendered.objects.get(id=video_id)
        except VideoRendered.DoesNotExist:
            return Response({"error": "Không tìm thấy video thành phẩm tương ứng!"}, status=status.HTTP_404_NOT_FOUND)

        # 🛡️ ANTI-DUPLICATE GUARD: Ngăn chặn click đúp và chống trùng lặp tác vụ
        from datetime import timedelta
        recent_duplicate = PublishingTask.objects.filter(
            video_rendered=rendered,
            created_at__gte=timezone.now() - timedelta(seconds=30)
        ).first()
        if recent_duplicate:
            return Response({
                "message": f"⚠️ Video này đã được gửi lệnh xuất bản cách đây vài giây (Task #{str(recent_duplicate.id)[:8]}). Đang xử lý, không tạo trùng lặp!",
                "task": PublishingTaskSerializer(recent_duplicate).data,
                "is_duplicate": True
            }, status=status.HTTP_200_OK)

        platforms = request.data.get("platforms", [
            SocialPlatform.TIKTOK,
            SocialPlatform.SHOPEE,
            SocialPlatform.FACEBOOK,
            SocialPlatform.YOUTUBE
        ])
        if not platforms:
            platforms = [SocialPlatform.TIKTOK, SocialPlatform.SHOPEE, SocialPlatform.FACEBOOK, SocialPlatform.YOUTUBE]

        from apps.publishing.utils import clean_video_title

        raw_title = request.data.get("title") or rendered.title
        clean_t = clean_video_title(raw_title)
        hashtags = request.data.get("hashtags") or rendered.hashtags

        profile = get_request_profile(request)

        # Lấy thông tin giỏ hàng mặc định từ Cấu Hình Shop (BrandProfile) hoặc từ request
        default_tk_id = getattr(profile, "default_product_id", "") or "SP_DEFAULT"
        default_tk_title = getattr(profile, "default_product_title", "") or f"Sản phẩm {profile.name}"
        default_sp_id = getattr(profile, "default_shopee_product_id", "") or default_tk_id
        default_sp_title = getattr(profile, "default_shopee_product_title", "") or default_tk_title

        req_tk = request.data.get("tiktok_product") or {}
        req_sp = request.data.get("shopee_product") or {}
        req_att = request.data.get("attached_product") or {}

        tiktok_product = {
            "product_id": (req_tk.get("product_id") if isinstance(req_tk, dict) else "") or default_tk_id,
            "product_title": (req_tk.get("product_title") if isinstance(req_tk, dict) else "") or default_tk_title,
            "product_url": (req_tk.get("product_url") if isinstance(req_tk, dict) else "") or getattr(profile, "tiktok_shop_url", "") or ""
        }
        shopee_product = {
            "product_id": (req_sp.get("product_id") if isinstance(req_sp, dict) else "") or default_sp_id,
            "product_title": (req_sp.get("product_title") if isinstance(req_sp, dict) else "") or default_sp_title,
            "product_url": (req_sp.get("product_url") if isinstance(req_sp, dict) else "") or getattr(profile, "shopee_shop_url", "") or ""
        }
        attached_product = (req_att if (isinstance(req_att, dict) and req_att.get("product_id")) else tiktok_product)
        # Công tắc gắn giỏ hàng TikTok Shop cho từng bài: tắt thì đăng video thuần, không Product Anchor.
        attach_cart_raw = request.data.get("attach_tiktok_cart", True)
        if str(attach_cart_raw).strip().lower() in ("false", "0", "no", "off"):
            tiktok_product = {"product_id": "", "product_title": "", "product_url": "", "no_cart": True}
            attached_product = tiktok_product

        # TÔN TRỌNG NGUYÊN BẢN CAPTION: Cấu hình chỉ đưa vào AI gen lúc đầu.
        # Khi đăng bài, lấy trực tiếp caption do AI gen từ video_rendered (hoặc user đã sửa trên modal),
        # KHÔNG tự động gắn thêm bất cứ chuỗi text nào vào nữa!
        caption_ecommerce = request.data.get("caption_ecommerce", "").strip()
        if not caption_ecommerce:
            caption_ecommerce = (rendered.caption_ecommerce or rendered.caption or clean_t).strip()

        caption_social = request.data.get("caption_social", "").strip()
        if not caption_social:
            caption_social = (rendered.caption_social or rendered.caption or clean_t).strip()

        # 4 loại caption chuyên biệt cho từng nền tảng
        caption_tiktok = (request.data.get("caption_tiktok", "").strip() or getattr(rendered, "caption_tiktok", "") or caption_ecommerce).strip()
        caption_shopee = (request.data.get("caption_shopee", "").strip() or getattr(rendered, "caption_shopee", "") or caption_ecommerce).strip()
        caption_facebook = (request.data.get("caption_facebook", "").strip() or getattr(rendered, "caption_facebook", "") or caption_social).strip()
        caption_youtube = (request.data.get("caption_youtube", "").strip() or getattr(rendered, "caption_youtube", "") or caption_social).strip()

        # Bảo toàn 100% nội dung & hashtags do người dùng duyệt / nhập từ giao diện, không tự ý cắt bỏ
        # (Nếu caption vượt quá giới hạn thì đã có bộ đếm ký tự cảnh báo trên UI để người dùng chủ động điều chỉnh)

        # Xử lý thời gian hẹn giờ nếu có
        scheduled_at_str = request.data.get("scheduled_at")
        scheduled_dt = None
        if scheduled_at_str:
            from django.utils.dateparse import parse_datetime
            scheduled_dt = parse_datetime(scheduled_at_str)
            if scheduled_dt and timezone.is_naive(scheduled_dt):
                scheduled_dt = timezone.make_aware(scheduled_dt)

        # Chế độ 3: Đăng theo KHUNG GIỜ của shop -> tự tìm khung trống gần nhất (khóa để 2 lần bấm liên tiếp không trùng khung)
        slot_locked = False
        if request.data.get("schedule_mode") == "auto_slot":
            from .services.slots import compute_next_slot
            _SLOT_LOCK.acquire()
            slot_locked = True
            scheduled_dt = compute_next_slot(profile, platforms=platforms)
            if not scheduled_dt:
                _SLOT_LOCK.release()
                return Response(
                    {"error": "Shop chưa cấu hình khung giờ đăng (hoặc đã hết khung trống trong 4 tuần tới). Vào Cấu Hình Shop để thêm khung giờ."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        is_scheduled = bool(scheduled_dt and scheduled_dt > timezone.now())

        # Tạo task đăng bài gắn với Profile Shop hiện tại (lưu clean_t không dính thời lượng 35s)
        try:
            task = PublishingTask.objects.create(
                profile=profile,
                video_rendered=rendered,
                title=clean_t,
                caption=caption_facebook or caption_social,
                caption_ecommerce=caption_ecommerce,
                caption_social=caption_social,
                caption_tiktok=caption_tiktok,
                caption_shopee=caption_shopee,
                caption_facebook=caption_facebook,
                caption_youtube=caption_youtube,
                hashtags=hashtags,
                target_platforms=platforms,
                attached_product=attached_product,
                tiktok_product=tiktok_product,
                shopee_product=shopee_product,
                scheduled_at=scheduled_dt,
                status=PublishingTask.TaskStatus.SCHEDULED if is_scheduled else PublishingTask.TaskStatus.PROCESSING
            )
        finally:
            if slot_locked:
                _SLOT_LOCK.release()

        # 🚀 Đưa việc xuất bản video vào hàng đợi chạy ngầm (Queue / Background Thread),
        # giải phóng người dùng ngay lập tức, không bắt ngồi chờ upload
        import threading
        thread = threading.Thread(
            target=execute_publishing_task,
            args=(str(task.id),),
            daemon=True
        )
        thread.start()

        if is_scheduled:
            return Response({
                "message": f"⏰ Đã đưa vào hàng đợi: Video đang được tải lên và đặt lịch phát sóng trực tiếp trên Cloud Server của nền tảng vào lúc {scheduled_dt.strftime('%H:%M ngày %d/%m/%Y')}!",
                "task": PublishingTaskSerializer(task).data,
                "is_scheduled": True
            }, status=status.HTTP_200_OK)

        return Response({
            "message": f"🚀 Đã đưa vào hàng đợi xuất bản ngầm! Hệ thống đang tự động tải video lên {len(platforms)} nền tảng, bạn có thể tắt hoặc làm việc khác thoải mái.",
            "task": PublishingTaskSerializer(task).data,
            "is_scheduled": False
        }, status=status.HTTP_200_OK)


class GenerateCaptionsAPIView(APIView):
    """
    AI Tự Động Viết 4 Caption Chuẩn Kênh (TikTok, Shopee, FB Reels, YT Shorts)
    hoặc viết lại riêng cho 1 kênh cụ thể (channel = tiktok | shopee | facebook | youtube).
    """
    def post(self, request):
        video_id = request.data.get("video_id")
        target_channel = str(request.data.get("channel") or "all").strip().lower()
        if not video_id:
            return Response({"error": "Vui lòng cung cấp video_id!"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            rendered = VideoRendered.objects.get(id=video_id)
        except VideoRendered.DoesNotExist:
            return Response({"error": "Không tìm thấy video thành phẩm!"}, status=status.HTTP_404_NOT_FOUND)

        from apps.core.views import get_request_profile
        from apps.videos.content_engine import generate_quad_captions
        from apps.publishing.utils import clean_video_title

        profile = get_request_profile(request)
        clean_t = clean_video_title(rendered.title)
        script_text = rendered.script.content if rendered.script else ""
        topic = rendered.script.topic if rendered.script else clean_t

        cap_tt, cap_sp, cap_fb, cap_yt = generate_quad_captions(
            topic=topic,
            hook_title=clean_t,
            profile=profile,
            script_text=script_text
        )

        # Nếu chỉ định viết lại riêng 1 kênh thì chỉ cập nhật kênh đó, giữ nguyên 3 kênh còn lại
        if target_channel == "tiktok":
            rendered.caption_tiktok = cap_tt
            rendered.caption_ecommerce = cap_tt
            rendered.save(update_fields=["caption_tiktok", "caption_ecommerce", "updated_at"])
        elif target_channel == "shopee":
            rendered.caption_shopee = cap_sp
            rendered.save(update_fields=["caption_shopee", "updated_at"])
        elif target_channel == "facebook":
            rendered.caption_facebook = cap_fb
            rendered.caption_social = cap_fb
            rendered.caption = cap_fb
            rendered.save(update_fields=["caption_facebook", "caption_social", "caption", "updated_at"])
        elif target_channel == "youtube":
            rendered.caption_youtube = cap_yt
            rendered.save(update_fields=["caption_youtube", "updated_at"])
        else:
            rendered.caption_tiktok = cap_tt
            rendered.caption_shopee = cap_sp
            rendered.caption_facebook = cap_fb
            rendered.caption_youtube = cap_yt
            rendered.caption_ecommerce = cap_tt
            rendered.caption_social = cap_fb
            rendered.caption = cap_fb
            rendered.save(update_fields=[
                "caption_tiktok", "caption_shopee", "caption_facebook",
                "caption_youtube", "caption_ecommerce", "caption_social", "caption", "updated_at"
            ])

        return Response({
            "message": "✨ AI đã viết lại Caption chuẩn SEO!",
            "channel": target_channel,
            "caption_tiktok": rendered.caption_tiktok,
            "caption_shopee": rendered.caption_shopee,
            "caption_facebook": rendered.caption_facebook,
            "caption_youtube": rendered.caption_youtube,
            "captions": {
                "tiktok": rendered.caption_tiktok,
                "shopee": rendered.caption_shopee,
                "facebook": rendered.caption_facebook,
                "youtube": rendered.caption_youtube
            }
        })


class YouTubeOAuthCallbackView(APIView):
    """
    Endpoint tiếp nhận kết quả Google OAuth 2.0 (Authorization Code Callback):
    - Tự động đổi 'code' lấy 'refresh_token' & 'access_token' từ Google.
    - Lưu trực tiếp Refresh Token vào database của Kênh YouTube.
    - Cập nhật Channel ID và tên Kênh từ YouTube Data API.
    - Tự động Redirect về Dashboard Kênh (http://localhost:3008/channels?youtube_connected=true).
    """
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        import os
        from django.shortcuts import redirect
        from django.http import HttpResponse

        code = request.GET.get("code")
        error = request.GET.get("error")

        if error:
            return HttpResponse(
                f"<div style='font-family: sans-serif; padding: 40px; text-align: center;'>"
                f"<h2 style='color: #ef4444;'>❌ Lỗi uỷ quyền từ Google: {error}</h2>"
                f"<p><a href='http://localhost:3008/channels' style='color: #3b82f6;'>Quay lại Quản lý Kênh</a></p>"
                f"</div>",
                status=400
            )

        if not code:
            return HttpResponse(
                "<div style='font-family: sans-serif; padding: 40px; text-align: center;'>"
                "<h2 style='color: #ef4444;'>❌ Không tìm thấy authorization code từ Google!</h2>"
                "<p><a href='http://localhost:3008/channels' style='color: #3b82f6;'>Quay lại Quản lý Kênh</a></p>"
                "</div>",
                status=400
            )

        # Tài khoản đúng shop đang chọn lúc bấm kết nối (state = id shop); không dùng first() toàn hệ thống
        state_profile_id = (request.GET.get("state") or "").strip()
        yt_accounts = SocialAccount.objects.filter(platform=SocialPlatform.YOUTUBE)
        acc = None
        if state_profile_id:
            acc = yt_accounts.filter(profile_id=state_profile_id).first()
        else:
            acc = yt_accounts.first()
        # Lấy thông tin Client ID & Secret
        client_id = (acc.api_key if acc else "") or os.getenv("GOOGLE_OAUTH_CLIENT_ID", "")
        client_secret = (acc.api_secret if acc else "") or os.getenv("GOOGLE_OAUTH_CLIENT_SECRET", "")

        host = request.get_host()
        if "bebat-trongtrung" in host:
            redirect_uri = "https://bebat-trongtrung.io.vn/api/v1/publishing/accounts/youtube/callback/"
            frontend_url = "https://app.bebat-trongtrung.io.vn/channels?youtube_connected=true"
        else:
            redirect_uri = "http://localhost:8008/api/v1/publishing/accounts/youtube/callback/"
            frontend_url = f"http://{host}/channels?youtube_connected=true"

        try:
            token_url = "https://oauth2.googleapis.com/token"
            payload = {
                "client_id": client_id,
                "client_secret": client_secret,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": redirect_uri
            }
            res = requests.post(token_url, data=payload, timeout=15)
            if res.status_code != 200:
                # Nếu thử redirect_uri kia mà lỗi, thử fallback sang redirect_uri còn lại
                alt_redirect_uri = "https://bebat-trongtrung.io.vn/api/v1/publishing/accounts/youtube/callback/" if redirect_uri.startswith("http://localhost") else "http://localhost:8008/api/v1/publishing/accounts/youtube/callback/"
                payload["redirect_uri"] = alt_redirect_uri
                res_alt = requests.post(token_url, data=payload, timeout=15)
                if res_alt.status_code == 200:
                    res = res_alt
                else:
                    return HttpResponse(
                        f"<div style='font-family: sans-serif; padding: 40px;'>"
                        f"<h2 style='color: #ef4444;'>❌ Lỗi khi đổi token với Google ({res.status_code}):</h2>"
                        f"<pre style='background: #f1f5f9; padding: 16px; border-radius: 8px;'>{res.text}</pre>"
                        f"<p><a href='{frontend_url}' style='color: #3b82f6;'>Quay lại Quản lý Kênh</a></p>"
                        f"</div>",
                        status=400
                    )

            token_data = res.json()
            refresh_token = token_data.get("refresh_token")
            access_token = token_data.get("access_token")

            # Tra cứu thông tin Kênh thật từ YouTube API
            channel_name = None
            channel_id = None
            if access_token:
                try:
                    yt_res = requests.get(
                        "https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&mine=true",
                        headers={"Authorization": f"Bearer {access_token}"},
                        timeout=12
                    )
                    if yt_res.status_code == 200:
                        items = yt_res.json().get("items", [])
                        if items:
                            channel_id = items[0].get("id")
                            channel_name = items[0].get("snippet", {}).get("title")
                except Exception as e:
                    print(f"Lỗi lấy thông tin kênh YouTube: {e}")

            # Lưu vào Database
            if acc:
                if refresh_token:
                    acc.refresh_token = refresh_token
                if access_token:
                    acc.access_token = access_token
                if channel_id:
                    acc.account_id = channel_id
                if channel_name:
                    acc.name = f"YouTube Shorts - {channel_name}"
                acc.is_active = True
                acc.is_verified = True
                acc.save()

            # Chuyển hướng mượt mà về trang quản lý Kênh Dashboard
            return redirect(frontend_url)
        except Exception as e:
            return HttpResponse(
                f"<div style='font-family: sans-serif; padding: 40px;'>"
                f"<h2 style='color: #ef4444;'>❌ Lỗi hệ thống: {e}</h2>"
                f"<p><a href='http://localhost:3008/channels' style='color: #3b82f6;'>Quay lại Quản lý Kênh</a></p>"
                f"</div>",
                status=500
            )


class TikTokOAuthCallbackView(APIView):
    """
    Endpoint tiếp nhận kết quả TikTok OAuth 2.0 (Authorization Code Callback):
    - Tự động đổi 'code' lấy 'access_token' & 'refresh_token' từ TikTok Open API.
    - Cập nhật thông tin Kênh TikTok (@username, avatar) trong Database.
    - Tự động Redirect về Dashboard: http://localhost:3008/channels?tiktok_connected=true
    """
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        import os
        from django.shortcuts import redirect
        from django.http import HttpResponse

        code = request.GET.get("code")
        error = request.GET.get("error")

        if error:
            return HttpResponse(
                f"<div style='font-family: sans-serif; padding: 40px; text-align: center;'>"
                f"<h2 style='color: #ef4444;'>❌ Lỗi uỷ quyền từ TikTok: {error}</h2>"
                f"<p><a href='http://localhost:3008/channels' style='color: #3b82f6;'>Quay lại Quản lý Kênh</a></p>"
                f"</div>",
                status=400
            )

        if not code:
            return HttpResponse(
                "<div style='font-family: sans-serif; padding: 40px; text-align: center;'>"
                "<h2 style='color: #ef4444;'>❌ Không tìm thấy authorization code từ TikTok!</h2>"
                "<p><a href='http://localhost:3008/channels' style='color: #3b82f6;'>Quay lại Quản lý Kênh</a></p>"
                "</div>",
                status=400
            )

        acc = SocialAccount.objects.filter(platform=SocialPlatform.TIKTOK).first()
        client_key = (acc.api_key if acc else "") or os.getenv("TIKTOK_CLIENT_KEY", "")
        client_secret = (acc.api_secret if acc else "") or os.getenv("TIKTOK_CLIENT_SECRET", "")
        
        # Tự động nhận diện redirect_uri linh hoạt theo domain đang truy cập
        redirect_uri = request.build_absolute_uri(request.path)
        if redirect_uri.startswith("http://") and "trycloudflare.com" in redirect_uri:
            redirect_uri = redirect_uri.replace("http://", "https://")

        try:
            token_url = "https://open.tiktokapis.com/v2/oauth/token/"
            headers = {"Content-Type": "application/x-www-form-urlencoded"}
            payload = {
                "client_key": client_key,
                "client_secret": client_secret,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": redirect_uri
            }
            res = requests.post(token_url, data=payload, headers=headers, timeout=15)
            if res.status_code != 200:
                return HttpResponse(
                    f"<div style='font-family: sans-serif; padding: 40px;'>"
                    f"<h2 style='color: #ef4444;'>❌ Lỗi khi đổi token với TikTok ({res.status_code}):</h2>"
                    f"<pre style='background: #f1f5f9; padding: 16px; border-radius: 8px;'>{res.text}</pre>"
                    f"<p><a href='http://localhost:3008/channels' style='color: #3b82f6;'>Quay lại Quản lý Kênh</a></p>"
                    f"</div>",
                    status=400
                )

            res_json = res.json()
            data = res_json.get("data", {})
            access_token = data.get("access_token")
            refresh_token = data.get("refresh_token")
            open_id = data.get("open_id")

            # Tra cứu thông tin User TikTok thật
            username = None
            avatar_url = None
            if access_token:
                try:
                    user_url = "https://open.tiktokapis.com/v2/user/info/"
                    u_headers = {"Authorization": f"Bearer {access_token}"}
                    u_params = {"fields": "open_id,union_id,avatar_url,display_name,username"}
                    u_res = requests.get(user_url, headers=u_headers, params=u_params, timeout=10)
                    if u_res.status_code == 200:
                        u_data = u_res.json().get("data", {}).get("user", {})
                        username = u_data.get("username") or u_data.get("display_name")
                        avatar_url = u_data.get("avatar_url")
                except Exception as e:
                    print(f"Lỗi đọc user info TikTok: {e}")

            if acc:
                if access_token:
                    acc.access_token = access_token
                if refresh_token:
                    acc.refresh_token = refresh_token
                if username:
                    acc.name = f"TikTok - @{username}"
                    acc.account_id = f"@{username}"
                extra = acc.extra_data or {}
                if open_id:
                    extra["open_id"] = open_id
                if avatar_url:
                    extra["avatar_url"] = avatar_url
                acc.extra_data = extra
                acc.is_active = True
                acc.is_verified = True
                acc.save()

            return redirect(f"http://{request.get_host()}/channels?tiktok_connected=true")
        except Exception as e:
            return HttpResponse(
                f"<div style='font-family: sans-serif; padding: 40px;'>"
                f"<h2 style='color: #ef4444;'>❌ Lỗi hệ thống: {e}</h2>"
                f"<p><a href='http://{request.get_host()}/channels' style='color: #3b82f6;'>Quay lại Quản lý Kênh</a></p>"
                f"</div>",
                status=500
            )


class RetryTaskAPIView(APIView):
    """
    Thử lại việc đăng video cho 1 task đã có (hỗ trợ thử lại riêng kênh YouTube hoặc tất cả kênh lỗi).
    """
    def post(self, request, task_id):
        try:
            task = PublishingTask.objects.get(id=task_id)
        except PublishingTask.DoesNotExist:
            return Response({"error": "Không tìm thấy PublishingTask!"}, status=status.HTTP_404_NOT_FOUND)

        platform = request.data.get("platform", "YOUTUBE")
        
        # Chạy trong background thread
        import threading
        from apps.publishing.services.manager import execute_publishing_task

        # Nếu chỉ retry 1 platform cụ thể
        if platform:
            task.target_platforms = [platform]
            task.status = PublishingTask.TaskStatus.PROCESSING
            task.save(update_fields=["target_platforms", "status", "updated_at"])

        thread = threading.Thread(
            target=execute_publishing_task,
            args=(str(task.id),),
            daemon=True
        )
        thread.start()

        return Response({
            "message": f"🚀 Đã kích hoạt thử lại đăng video lên {platform} trong nền!",
            "task_id": str(task.id)
        }, status=status.HTTP_200_OK)
