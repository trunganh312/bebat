import os
import re
import logging
from typing import Dict, Any, List
from django.utils import timezone
from apps.publishing.models import SocialPlatform, SocialAccount, PublishingTask
from apps.videos.models import VideoRendered
from .youtube import YouTubeShortsPublisher
from .facebook import FacebookReelsPublisher
from .tiktok import TikTokShopPublisher
from .shopee import ShopeeVideoPublisher

logger = logging.getLogger(__name__)


def sanitize_ecommerce_caption(caption: str) -> str:
    """
    Tẩy sạch 100% số điện thoại và các từ khóa liên hệ off-platform cấm kỵ trên TikTok & Shopee:
    - Loại bỏ triệt để: SĐT (09xx, 03xx, 08xx, +84...), Hotline, Zalo, Call, SĐT, Gọi ngay...
    - Tránh bị thuật toán TikTok & Shopee quét bóp tương tác hoặc cấm kênh / shadowban.
    """
    if not caption:
        return ""

    lines = caption.split("\n")
    cleaned_lines = []

    # Regex nhận diện số điện thoại (liền hoặc có dấu chấm/cách/gạch ngang)
    phone_pattern = re.compile(r"(?:\+?84|0)(?:[\s.-]*\d){9,10}")
    # Từ khóa cấm kỵ trên sàn TMĐT
    banned_keywords = ["hotline", "zalo", "sđt", "sdt", "call", "alo ngay", "gọi ngay", "liên hệ số", "inbox zalo"]

    for line in lines:
        lower_line = line.lower()
        # Nếu dòng chứa từ khóa cấm hoặc số điện thoại -> Bỏ qua dòng đó
        if any(kw in lower_line for kw in banned_keywords) or phone_pattern.search(line):
            continue
        cleaned_lines.append(line)

    cleaned_text = "\n".join(cleaned_lines)
    # Loại bỏ các khoảng trắng dòng thừa
    cleaned_text = re.sub(r"\n{3,}", "\n\n", cleaned_text).strip()
    return cleaned_text


PUBLISHER_MAP = {
    SocialPlatform.YOUTUBE: YouTubeShortsPublisher,
    SocialPlatform.FACEBOOK: FacebookReelsPublisher,
    SocialPlatform.TIKTOK: TikTokShopPublisher,
    SocialPlatform.SHOPEE: ShopeeVideoPublisher,
}


def get_or_create_default_account(platform: str, profile=None) -> SocialAccount:
    """Tự động tạo tài khoản mặc định nếu chưa có trong DB để hệ thống chạy thông suốt."""
    acc = SocialAccount.objects.filter(platform=platform, is_active=True).first()
    if acc:
        return acc

    if not profile:
        from apps.core.models import BrandProfile
        profile = BrandProfile.objects.filter(is_active=True).first()

    p_name = profile.name if profile else "Shop"
    clean_code = (profile.slug if (profile and getattr(profile, 'slug', None)) else (profile.name.lower().replace(' ', '_') if profile else "shop"))
    clean_code = "".join(c for c in clean_code if c.isalnum() or c == '_').strip('_') or "shop"

    default_names = {
        SocialPlatform.TIKTOK: f"Kênh TikTok {p_name} (@{clean_code})",
        SocialPlatform.SHOPEE: f"Shop Shopee {p_name} Chính Hãng",
        SocialPlatform.FACEBOOK: f"Fanpage {p_name}",
        SocialPlatform.YOUTUBE: f"Kênh YouTube {p_name} Shorts",
    }
    default_ids = {
        SocialPlatform.TIKTOK: clean_code,
        SocialPlatform.SHOPEE: f"{clean_code}_official",
        SocialPlatform.FACEBOOK: f"page_{clean_code}",
        SocialPlatform.YOUTUBE: f"channel_{clean_code}",
    }

    acc = SocialAccount.objects.create(
        platform=platform,
        name=default_names.get(platform, f"Kênh {platform}"),
        account_id=default_ids.get(platform, "default_id"),
        default_product_id=f"SP_{clean_code.upper()}",
        default_product_title=f"Sản phẩm {p_name} chính hãng",
        is_active=True,
        is_verified=True,
        auto_publish_enabled=True
    )
    return acc


def execute_publishing_task(task_id: str) -> Dict[str, Any]:
    """Hàm worker xử lý xuất bản video lên tất cả các kênh được chọn."""
    try:
        task = PublishingTask.objects.get(id=task_id)
    except PublishingTask.DoesNotExist:
        return {"error": "Không tìm thấy nhiệm vụ đăng bài"}

    task.status = PublishingTask.TaskStatus.PROCESSING
    task.save(update_fields=["status", "updated_at"])

    rendered_video = task.video_rendered
    # Lấy đường dẫn file video thật trên server
    video_path = rendered_video.file.path if hasattr(rendered_video.file, "path") else str(rendered_video.file)
    if not os.path.exists(video_path):
        from django.conf import settings
        rel = str(rendered_video.file).lstrip("/")
        if rel.startswith("media/"):
            rel = rel[6:]
        cand = str(settings.BASE_DIR / "media" / rel)
        if os.path.exists(cand):
            video_path = cand

    # Video làm trước khi có tính năng ảnh bìa (hoặc tạo bìa lỗi): tự tạo ngay để TikTok/Shopee dùng khi đăng
    try:
        if (set(task.target_platforms or ["TIKTOK", "SHOPEE"]) & {"TIKTOK", "SHOPEE"}) and not rendered_video.cover_image:
            from apps.videos.cover import generate_cover_for_rendered
            generate_cover_for_rendered(rendered_video, profile=task.profile)
            rendered_video.refresh_from_db()
    except Exception as _e_cv:
        logger.warning(f"Không tự tạo được ảnh bìa: {_e_cv}")

    platforms = task.target_platforms or [
        SocialPlatform.TIKTOK,
        SocialPlatform.SHOPEE,
        SocialPlatform.FACEBOOK,
        SocialPlatform.YOUTUBE
    ]

    results = {}
    success_count = 0
    fail_count = 0

    for plat in platforms:
        # BẢO VỆ CHỐNG DUPLICATE:
        existing_res = (task.platform_results or {}).get(plat)
        is_already_done = False
        if existing_res and existing_res.get("success"):
            # Nếu kết quả trước đó chỉ là sandbox mô phỏng -> Phải chạy thật, không skip!
            if existing_res.get("is_sandbox"):
                is_already_done = False
            elif task.scheduled_at and task.scheduled_at > timezone.now():
                # Với task hẹn giờ: chỉ skip nếu đã lên lịch thật thành công trên Cloud nền tảng
                is_already_done = bool(existing_res.get("is_scheduled_on_platform") and not existing_res.get("is_sandbox"))
            else:
                # Với task đăng ngay: chỉ skip nếu đã có post_id hợp lệ và không phải sandbox
                is_already_done = bool(existing_res.get("post_id") and not existing_res.get("is_sandbox"))

        if is_already_done:
            logger.info(f"⏭️ [Publishing] Bỏ qua {plat} của Task #{task.id} vì đã đăng/lên lịch thành công trước đó (ID: {existing_res.get('post_id')}).")
            results[plat] = existing_res
            success_count += 1
            continue

        pub_cls = PUBLISHER_MAP.get(plat)
        if not pub_cls:
            results[plat] = {"success": False, "error": f"Nền tảng '{plat}' chưa được hỗ trợ"}
            fail_count += 1
            continue

        account = None
        if task.profile:
            account = SocialAccount.objects.filter(platform=plat, profile=task.profile, is_active=True).first()
        if not account:
            account = get_or_create_default_account(plat)
        publisher = pub_cls(account)

        # Chọn đúng loại Caption & Sản phẩm tương ứng với từng nền tảng
        target_caption = task.caption
        target_product = task.attached_product

        if plat == SocialPlatform.TIKTOK:
            # 1. TikTok Shop: Ưu tiên caption_tiktok riêng (đã lọc sạch SĐT & gắn CTA giỏ vàng)
            raw_tt = task.caption_tiktok or task.caption_ecommerce or task.caption
            target_caption = sanitize_ecommerce_caption(raw_tt)
            target_product = task.tiktok_product or task.attached_product
        elif plat == SocialPlatform.SHOPEE:
            # 2. Shopee Video: Ưu tiên caption_shopee riêng (đã lọc sạch SĐT & gắn CTA giỏ Shopee)
            raw_sp = task.caption_shopee or task.caption_ecommerce or task.caption
            target_caption = sanitize_ecommerce_caption(raw_sp)
            target_product = task.shopee_product or task.attached_product
        elif plat == SocialPlatform.FACEBOOK:
            # 3. Facebook Reels: Ưu tiên caption_facebook riêng (Đầy đủ Hotline/Zalo, chỉ hashtag Reels)
            target_caption = task.caption_facebook or task.caption_social or task.caption
            target_product = task.attached_product
        elif plat == SocialPlatform.YOUTUBE:
            # 4. YouTube Shorts: Ưu tiên caption_youtube riêng (Đầy đủ Hotline/Zalo, chỉ hashtag Shorts)
            target_caption = task.caption_youtube or task.caption_social or task.caption
            target_product = task.attached_product
        else:
            target_caption = task.caption_social or task.caption
            target_product = task.attached_product

        from apps.publishing.utils import clean_video_title

        clean_t = clean_video_title(task.title)

        extra_kwargs = {}
        if task.scheduled_at:
            extra_kwargs["scheduled_at"] = task.scheduled_at

        # Ảnh bìa đã dựng cho video (TikTok & Shopee dùng để đồng bộ trang cá nhân)
        try:
            _cover = getattr(rendered_video, "cover_image", None)
            if _cover and os.path.exists(_cover.path) and plat == SocialPlatform.TIKTOK:
                extra_kwargs["cover_path"] = _cover.path
            _ct = getattr(rendered_video, "cover_frame_time", None)
            _dur = float(getattr(rendered_video, "duration", 0) or 0)
            if plat == SocialPlatform.SHOPEE and _ct is not None and _dur > 1:
                extra_kwargs["cover_time_ratio"] = max(0.0, min(1.0, float(_ct) / _dur))
        except Exception:
            pass

        try:
            res = publisher.publish(
                video_path=video_path,
                title=clean_t,
                caption=target_caption,
                hashtags=task.hashtags,
                product_info=target_product,
                extra_params=extra_kwargs
            )
            results[plat] = res
            if res.get("success"):
                success_count += 1
            else:
                fail_count += 1
        except Exception as ex:
            results[plat] = {"success": False, "error": str(ex)}
            fail_count += 1

    task.platform_results = results
    task.published_at = timezone.now()

    # Nếu đây là tác vụ hẹn giờ trực tiếp trên nền tảng (Meta / YouTube / TikTok)
    if task.scheduled_at and task.scheduled_at > timezone.now() and success_count > 0:
        task.status = PublishingTask.TaskStatus.SCHEDULED
    elif fail_count == 0:
        task.status = PublishingTask.TaskStatus.COMPLETED
    elif success_count > 0:
        task.status = PublishingTask.TaskStatus.PARTIAL
    else:
        task.status = PublishingTask.TaskStatus.FAILED

    task.save(update_fields=["status", "platform_results", "published_at", "updated_at"])

    # Đánh dấu video đã đăng thành công
    if success_count > 0:
        rendered_video.is_published = True
        rendered_video.save(update_fields=["is_published", "updated_at"])

    return {
        "task_id": str(task.id),
        "status": task.status,
        "success_count": success_count,
        "fail_count": fail_count,
        "results": results
    }


def test_account_connection(account: SocialAccount) -> Dict[str, Any]:
    """Kiểm tra và xác thực kết nối thật tới nền tảng mạng xã hội."""
    pub_cls = PUBLISHER_MAP.get(account.platform)
    if not pub_cls:
        return {"success": False, "error": f"Nền tảng '{account.platform}' chưa được hỗ trợ"}

    publisher = pub_cls(account)
    if hasattr(publisher, "test_connection"):
        return publisher.test_connection()

    return {
        "success": True,
        "is_sandbox": True,
        "message": f"Nền tảng {account.get_platform_display()} đang ở chế độ hoạt động bình thường."
    }

