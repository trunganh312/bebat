"""
=============================================================================
CỖ MÁY ĐẺ CONTENT VÔ HẠN (INFINITE CONTENT ENGINE) — HỖ TRỢ ĐA SHOP / ĐA NGÀNH
100% ĐỘNG THEO TỪNG BRAND PROFILE TRONG DATABASE (KHÔNG HARDCODE NGÀNH HÀNG):
- Trụ cột nội dung (Content Pillars) được lưu trong BrandProfile.content_pillars
- Người dùng toàn quyền cấu hình, sửa, thêm, xóa trên giao diện /ideas
- AI Gemini tự động thiết kế trụ cột riêng biệt cho bất kỳ ngành hàng nào
=============================================================================
"""

import os
import re
import random
import logging
from typing import List, Dict, Tuple, Optional, Any
from django.conf import settings
from apps.core.models import get_dynamic_constant, get_active_profile, BrandProfile

logger = logging.getLogger(__name__)

WORDS_PER_SECOND = 2.6

# KHUNG TRỤ CỘT ĐA NĂNG ĐỘNG (DÙNG LÀM FALLBACK BAN ĐẦU NẾU SHOP CHƯA CÓ CẤU HÌNH TRONG DB)
DEFAULT_UNIVERSAL_PILLARS_FRAMEWORK: List[Dict[str, Any]] = [
    {
        "key": "myth_busting",
        "icon": "🔥",
        "title": "🔥 1. Giật Tít & Phá Vỡ Định Kiến Sai Lầm (Myth Busting)",
        "desc": "Vạch trần những sai lầm phổ biến, kích thích tò mò tột độ người xem.",
        "topics": [
            "Đừng bao giờ mua {product} nếu bạn chưa biết 3 sự thật này về {brand}!",
            "Sai lầm tai hại mà 90% khách hàng thường mắc phải khiến tiền mất tật mang!",
            "Tại sao {product} của {brand} lại gây sốt rần rần trên mạng suốt thời gian qua?",
            "Sự thật đằng sau mức giá ưu đãi tận gốc của {brand}: Liệu có thực sự tốt như lời đồn?",
            "Xem ngay thử thách thực tế này bạn sẽ ngã ngửa về chất lượng thật của {product}!",
        ]
    },
    {
        "key": "pain_points",
        "icon": "⚡",
        "title": "⚡ 2. Đánh Trúng Nỗi Đau & Nhu Cầu Cấp Bách (Pain Points)",
        "desc": "Nhắc đúng phiền toái thường nhật và đưa ra giải pháp xử lý triệt để.",
        "topics": [
            "Bạn đang đau đầu vì vấn đề này mỗi ngày? Giải pháp cứu cánh từ {brand} giải quyết trong 1 nốt nhạc!",
            "Mỗi lần gặp phải phiền toái này bạn cảm thấy bực mình? Hãy thử ngay giải pháp này!",
            "Tốn bao nhiêu tiền bạc và thời gian mà không hiệu quả? Đổi sang {product} của {brand} ngay!",
            "Đừng để sự bất tiện làm ảnh hưởng chất lượng cuộc sống: Giải pháp tối ưu đây rồi!",
        ]
    },
    {
        "key": "quality_test",
        "icon": "🛡️",
        "title": "🛡️ 3. Thử Nghiệm Độ Bền & Chất Lượng Thực Tế (Quality Test)",
        "desc": "Kiểm chứng trực tiếp trên video thực tế: {usp}.",
        "topics": [
            "Thử thách thực tế để kiểm tra chất lượng {product}: Kết quả khiến ai cũng phải trầm trồ!",
            "Soi cận cảnh chi tiết {product} của {brand}: Đường nét sắc sảo, chất liệu cao cấp {usp}!",
            "Test thực tế so với các loại hàng giá rẻ trôi nổi trên thị trường: Khác nhau một trời một vực!",
            "Kiểm chứng độ bền thực tế của {product}: Dùng bền bỉ, an tâm tuyệt đối!",
        ]
    },
    {
        "key": "tips_hacks",
        "icon": "🛠️",
        "title": "🛠️ 4. Bí Quyết & Mẹo Nhà Nghề Tối Ưu (Tips & Hacks)",
        "desc": "Chia sẻ kinh nghiệm thực tế giúp khách hàng khai thác tối đa công năng {product}.",
        "topics": [
            "Bật mí 3 mẹo cực hay khi sử dụng {product} mà ít người biết!",
            "Cách bảo quản và giữ gìn {product} luôn mới và bền bỉ suốt nhiều năm!",
            "Hướng dẫn từng bước sử dụng đơn giản cho người mới bắt đầu tại nhà!",
            "Kỹ thuật tối ưu hiệu quả gấp đôi khi sử dụng {product} từ chuyên gia {brand}!",
        ]
    },
    {
        "key": "roi_economics",
        "icon": "💰",
        "title": "💰 5. Bài Toán Kinh Tế & Giá Trị Vượt Trội (ROI & Value)",
        "desc": "Đầu tư xứng đáng, tiết kiệm tối đa chi phí, mua giá tận gốc.",
        "topics": [
            "Bảng tính chi tiết: Tại sao đầu tư {product} giúp bạn tiết kiệm được hàng triệu đồng?",
            "Mua trực tiếp từ {brand} không qua trung gian: Tiết kiệm tới 50% chi phí!",
            "Ưu đãi độc quyền duy nhất hôm nay trên giỏ hàng video: Quà tặng giới hạn cho khách chốt đơn!",
            "So sánh chi phí và lợi ích nhận được: Đầu tư nhỏ giá trị vượt xa mong đợi!",
        ]
    },
    {
        "key": "guarantee",
        "icon": "🤝",
        "title": "🤝 6. Cam Kết Uy Tín & Bảo Hành Tận Tâm (Guarantee)",
        "desc": "Chính sách đổi trả minh bạch, kiểm tra ưng ý mới thanh toán.",
        "topics": [
            "Cam kết chất lượng thực tế từ {brand}: {usp}, nhận hàng mở hộp kiểm tra thoải mái!",
            "Nhận hàng mở hộp kiểm tra ưng ý chuẩn chất lượng rồi mới thanh toán tiền!",
            "Cam kết chính hãng từ xưởng {brand}: Đồng hành hỗ trợ kỹ thuật và tư vấn trọn đời!",
        ]
    }
]


def get_initial_template_pillars(profile: Optional[BrandProfile] = None) -> List[Dict[str, Any]]:
    """
    Sinh danh sách Trụ cột nội dung mẫu chuẩn ban đầu được cá nhân hóa 100% theo Shop.
    Tuyệt đối không hardcode bất kỳ ngành hàng nào trong code Python.
    """
    if not profile:
        profile = get_active_profile()

    brand_name = profile.name if profile else "Shop"
    main_prods = profile.main_products if profile else "sản phẩm chất lượng cao"
    usp = profile.usp_highlights if profile else "chuẩn chỉ tận tâm, kiểm tra thoải mái"

    pillars_list = []
    for data in DEFAULT_UNIVERSAL_PILLARS_FRAMEWORK:
        topics = [
            t.replace("{brand}", brand_name)
             .replace("{product}", main_prods)
             .replace("{usp}", usp)
            for t in data["topics"]
        ]
        title = data["title"].replace("{brand}", brand_name).replace("{product}", main_prods)
        desc = data["desc"].replace("{brand}", brand_name).replace("{product}", main_prods).replace("{usp}", usp)
        pillars_list.append({
            "key": data["key"],
            "title": title,
            "desc": desc,
            "icon": data.get("icon", "💡"),
            "topics": topics
        })
    return pillars_list


def get_pillars_for_profile(profile: Optional[BrandProfile] = None) -> Dict[str, Dict[str, Any]]:
    """
    Lấy danh sách trụ cột nội dung của Profile (ƯU TIÊN 100% CẤU HÌNH TRONG DATABASE profile.content_pillars).
    Người dùng có toàn quyền sửa/thêm/xóa trụ cột và chủ đề trên UI Dashboard.
    Trả về Dict[key -> pillar_dict] để phục vụ các hàm sinh kịch bản và API.
    """
    if not profile:
        profile = get_active_profile()

    # 1. Nếu Shop đã có cấu hình trụ cột riêng trong DB -> Dùng 100% từ DB!
    if profile and profile.content_pillars and isinstance(profile.content_pillars, list) and len(profile.content_pillars) > 0:
        result = {}
        for idx, p in enumerate(profile.content_pillars):
            k = p.get("key") or f"pillar_{idx+1}"
            result[k] = p
        return result

    # 2. Nếu Shop chưa có cấu hình trong DB -> nạp template ban đầu và lưu luôn vào DB của Shop
    template_list = get_initial_template_pillars(profile)
    if profile:
        try:
            profile.content_pillars = template_list
            profile.save(update_fields=["content_pillars", "updated_at"])
        except Exception:
            pass

    result = {}
    for idx, p in enumerate(template_list):
        k = p.get("key") or f"pillar_{idx+1}"
        result[k] = p
    return result


# Biến tương thích ngược cho các module cũ
CONTENT_PILLARS = {}


def ai_generate_content_pillars(profile: BrandProfile, count: int = 6, api_key: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Dùng AI (Gemini / 9Router) để tự động thiết kế bộ 5-7 trụ cột nội dung chiến lược kèm kịch bản mẫu
    dành riêng cho ngành hàng và thương hiệu của Profile.
    """
    import json
    import logging
    from apps.core.ai_client import call_ai_chat

    logger = logging.getLogger(__name__)

    prompt = f"""Bạn là Giám đốc Chiến lược Nội dung Video Ngắn TikTok Shop / Shopee Video / Reels hàng đầu.
Hãy xây dựng bộ TRỤ CỘT NỘI DUNG CHIẾN LƯỢC (Content Pillars) hoàn chỉnh dành riêng cho thương hiệu sau:
- Tên shop / Thương hiệu: {profile.name}
- Ngành hàng: {profile.niche}
- Slogan: {profile.slogan}
- Sản phẩm kinh doanh chủ lực: {profile.main_products}
- Điểm mạnh khác biệt (USP): {profile.usp_highlights}
- Khách hàng mục tiêu: {profile.target_audience}
- Phong cách: {profile.get_tone_of_voice_display()}
{f"- Lời dặn dò từ chủ shop: {profile.custom_prompt_instructions}" if profile.custom_prompt_instructions else ""}

YÊU CẦU ĐẦU RA:
- Tạo chính xác từ 5 đến 7 Trụ Cột Nội Dung chuyên sâu (ví dụ: Myth Busting phá vỡ định kiến, Nỗi đau khách hàng, Thử thách độ bền & chất lượng, Bài toán chi phí / ROI, Hướng dẫn mẹo hay, Cam kết & Bảo hành...).
- Mỗi Trụ Cột bắt buộc phải có từ 4 đến 6 tiêu đề / kịch bản video cụ thể, giật tít, đánh trúng tâm lý người mua hàng của ngành {profile.niche}.
- Trả về DUY NHẤT một mảng JSON hợp lệ (Valid JSON Array), không bọc văn bản giải thích.

CẤU TRÚC JSON MỖI TRỤ CỘT:
[
  {{
    "key": "pillar_unique_key",
    "icon": "🔥",
    "title": "Tên Trụ Cột (Ví dụ: 🔥 1. Đập Tan Định Kiến)",
    "desc": "Mô tả ngắn gọn mục tiêu của trụ cột này trong 1 câu",
    "topics": [
      "Tiêu đề kịch bản 1...",
      "Tiêu đề kịch bản 2...",
      "Tiêu đề kịch bản 3...",
      "Tiêu đề kịch bản 4..."
    ]
  }}
]
"""
    try:
        sys_prompt = profile.get_effective_system_prompt()
        raw_res = call_ai_chat(prompt=prompt, system_prompt=sys_prompt, timeout=45, api_key=api_key)
        if raw_res:
            cleaned = re.sub(r"^```json\s*", "", raw_res.strip(), flags=re.IGNORECASE)
            cleaned = re.sub(r"^```\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\s*```$", "", cleaned.strip())
            data = json.loads(cleaned)
            if isinstance(data, list) and len(data) > 0:
                valid_pillars = []
                for idx, item in enumerate(data):
                    if isinstance(item, dict) and item.get("title") and item.get("topics"):
                        valid_pillars.append({
                            "key": item.get("key") or f"pillar_ai_{idx+1}",
                            "icon": item.get("icon") or "💡",
                            "title": str(item["title"]).strip(),
                            "desc": str(item.get("desc", "")).strip(),
                            "topics": [str(t).strip() for t in item["topics"] if str(t).strip()]
                        })
                if len(valid_pillars) >= 3:
                    return valid_pillars
    except Exception as parse_err:
        logger.warning(f"⚠️ Không parse được JSON trụ cột từ AI: {parse_err}")

    # Fallback nếu AI lỗi: trả về template ban đầu
    return get_initial_template_pillars(profile)


def get_all_preset_topics(profile: Optional[BrandProfile] = None) -> List[str]:
    """Lấy danh sách tất cả các chủ đề kinh điển sẵn có theo Profile Shop."""
    pillars = get_pillars_for_profile(profile)
    all_topics = []
    for key, data in pillars.items():
        all_topics.extend(data["topics"])
    return all_topics


def clean_text(raw_text: str) -> str:
    """Làm sạch văn bản."""
    text = re.sub(r"\[.*?\]", "", raw_text)
    text = re.sub(r"\(.*?\)", "", text)
    text = re.sub(r"[#*`_~]", "", text)
    text = re.sub(r"^\s*[-*•]\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


ANIMAL_ICONS_REGEX = r"[🐌🐟🐸🦐🦀🦆🦞🦪🐢🐍🐛🦎🐬🐳🐠🦈🐙🦑🐊🐅🐖🐂🐄🐓🐔🐣🐤🐥🐦🐧🕊️🦅🦢🦉🦤🦩🦚🦜]"


def remove_animal_icons(text: str) -> str:
    """Lọc bỏ toàn bộ icon con vật theo yêu cầu của xưởng."""
    if not text:
        return ""
    cleaned = re.sub(ANIMAL_ICONS_REGEX, "", text)
    cleaned = re.sub(r"[ ]{2,}", " ", cleaned)
    return cleaned.strip()


def sanitize_for_tiktok(text: str) -> str:
    """Lọc bỏ số điện thoại, các từ khóa cấm kỵ và icon con vật trên TikTok."""
    cleaned = re.sub(r"(?:\+84|0)[35789]\d{8,9}", "", text)
    cleaned = re.sub(r"(?i)\b(hotline|zalo|sđt|số điện thoại|alo|gọi điện|nháy máy)\b", "nhắn tin", cleaned)
    cleaned = remove_animal_icons(cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip()


def get_existing_topics_for_profile(profile: Optional[BrandProfile] = None, limit: int = 50) -> List[str]:
    """
    Truy vấn toàn bộ các chủ đề đã từng được sinh hoặc đã từng cook video trong database:
    - Từ VideoRendered (video thành phẩm)
    - Từ VideoScript (kịch bản đã gen)
    - Từ VideoFlow (các từ khóa trong các luồng tự động)
    Nhằm phục vụ cơ chế CHỐNG TRÙNG LẶP NỘI DUNG 100%.
    """
    topics_set = set()
    try:
        from apps.videos.models import VideoRendered, VideoScript, VideoFlow
        from apps.publishing.utils import clean_video_title

        # 1. Từ VideoRendered
        vr_qs = VideoRendered.objects.all()
        if profile:
            vr_qs = vr_qs.filter(profile=profile)
        for vr in vr_qs.order_by("-created_at")[:limit]:
            if vr.title:
                clean_t = clean_video_title(vr.title)
                if len(clean_t) > 10:
                    topics_set.add(clean_t)
            if vr.script and vr.script.topic:
                t = vr.script.topic.strip()
                if len(t) > 10:
                    topics_set.add(t)

        # 2. Từ VideoScript
        vs_qs = VideoScript.objects.all()
        if profile:
            vs_qs = vs_qs.filter(profile=profile)
        for vs in vs_qs.order_by("-created_at")[:limit]:
            if vs.topic and len(vs.topic.strip()) > 10:
                topics_set.add(vs.topic.strip())

        # 3. Từ VideoFlow
        vf_qs = VideoFlow.objects.all()
        if profile:
            vf_qs = vf_qs.filter(profile=profile)
        for vf in vf_qs.order_by("-created_at")[:20]:
            if vf.keywords_list:
                for line in vf.keywords_list.split("\n"):
                    line = line.strip()
                    if len(line) > 10:
                        topics_set.add(line)

    except Exception as e:
        logger.warning(f"⚠️ Lỗi truy vấn existing topics: {e}")

    return list(topics_set)


def generate_unlimited_content_ideas(
    api_key: str,
    pillar_key: Optional[str] = None,
    count: int = 10,
    custom_keyword: Optional[str] = None,
    profile: Optional[BrandProfile] = None,
    exclude_topics: Optional[List[str]] = None
) -> List[str]:
    """
    CỖ MÁY ĐẺ CONTENT ĐA NGÀNH: Dùng Gemini sáng tạo hàng loạt ý tưởng video ngắn mới lạ,
    được cá nhân hóa 100% theo từng Shop (BrandProfile) đang kích hoạt!
    Tích hợp cơ chế CHỐNG TRÙNG LẶP NỘI DUNG TUYỆT ĐỐI (Anti-Duplicate Content Engine).
    """
    if not profile:
        profile = get_active_profile()

    # Tự động lấy danh sách chủ đề đã từng làm trong database nếu chưa truyền
    if exclude_topics is None:
        exclude_topics = get_existing_topics_for_profile(profile, limit=40)

    brand_name = profile.name if profile else get_dynamic_constant("BRAND_NAME", BRAND_NAME)
    niche = profile.niche if profile else "Bán hàng đa kênh"
    main_products = profile.main_products if profile else ""
    usp = profile.usp_highlights if profile else ""
    audience = profile.target_audience if profile else "Khách hàng mua sắm online"
    custom_instructions = profile.custom_prompt_instructions if profile else ""
    tone = profile.get_tone_of_voice_display() if profile else "Tự nhiên, chân thật"

    # Lấy pillars tương ứng với Shop hiện tại
    active_pillars = get_pillars_for_profile(profile)
    pillar_info = active_pillars.get(pillar_key) if pillar_key else None

    if pillar_info:
        pillar_context = f'Trọng tâm khai thác trụ cột: "{pillar_info["title"]}" — {pillar_info["desc"]}'
    else:
        pillar_context = f"Khai thác đa dạng góc nhìn: Đập tan định kiến sai lầm, đánh trúng nỗi đau khách hàng, bài toán kinh tế tiết kiệm chi phí, thử nghiệm chất lượng thực tế, câu chuyện thực tế khách hàng."

    keyword_context = f'Từ khóa bổ trợ mong muốn: "{custom_keyword.strip()}"' if custom_keyword and custom_keyword.strip() else ""

    # Tạo ngữ cảnh chống trùng lặp từ danh sách đã làm
    exclude_context = ""
    if exclude_topics and len(exclude_topics) > 0:
        sample_excludes = exclude_topics[:30]
        angle_hints = (
            f"  + Khai thác các khía cạnh sử dụng thực tế và lợi ích vượt trội của {main_products} cho {audience}.\n"
            f"  + Mẹo chọn mua, hướng dẫn phân biệt thật giả, cách bảo quản và tối ưu công năng của {main_products}.\n"
            f"  + Thử thách thực tế kiểm chứng độ bền, chất lượng và điểm mạnh khác biệt ({usp}).\n"
            f"  + Giải đáp các câu hỏi thường gặp, nỗi đau hoặc lo lắng lớn nhất của {audience}.\n"
            f"  + Bài toán kinh tế, chi phí đầu tư và giá trị thực tế nhận được khi mua tại {brand_name}.\n"
        )

        exclude_context = (
            f"\n⚠️ DANH SÁCH {len(sample_excludes)} CHỦ ĐỀ SHOP ĐÃ TỪNG SẢN XUẤT (TUYỆT ĐỐI BẮT BUỘC KHÔNG ĐƯỢC TRÙNG HOẶC TƯƠNG TỰ):\n"
            + "\n".join([f"- {t}" for t in sample_excludes])
            + "\n\nQUY TẮC ĐỘC NHẤT 100%:\n"
            + "- TUYỆT ĐỐI BẮT BUỘC KHÔNG sáng tạo lại các chủ đề hoặc góc nhìn tương tự danh sách trên!\n"
            + f"- AI PHẢI mở rộng sáng tạo các góc khai thác hoàn toàn mới lạ cho ngành {niche}:\n"
            + angle_hints
            + "- Chỉ khi nào đã khai thác cạn kiệt toàn bộ mọi ngóc ngách thì mới được phép nhắc lại với góc độ hoàn toàn khác.\n"
        )

    prompt = f"""Bạn là Giám đốc Sáng tạo nội dung video ngắn triệu view trên TikTok cho thương hiệu: "{brand_name}".
Ngành hàng cốt lõi: {niche}.
Sản phẩm chủ lực của shop: {main_products}.
Điểm mạnh khác biệt (USP): {usp}.
Khách hàng mục tiêu: {audience}.
Phong cách / Giọng điệu: {tone}.
{f"Lời dặn riêng từ chủ shop: {custom_instructions}" if custom_instructions else ""}

{pillar_context}
{keyword_context}
{exclude_context}

NHIỆM VỤ: Hãy sáng tạo chính xác {count} tiêu đề / ý tưởng kịch bản video ngắn ĐỘC ĐÁO, CÂU VIEW MẠNH, HOÀN TOÀN MỚI LẠ KHÔNG TRÙNG LẶP.
Yêu cầu bắt buộc:
- Bám sát ngành hàng "{niche}" và sản phẩm của shop "{brand_name}".
- Tập trung vào tính thực tế, chất lượng vượt trội, giải quyết vấn đề của khách hàng.
- Câu Hook 3 giây đầu giật gân, khơi gợi tò mò hoặc đánh trúng nỗi đau khách hàng.
- Ngắn gọn, súc tích (12 - 25 từ mỗi ý tưởng).
- Giọng điệu chân thật, gần gũi, kích thích hành vi xem tiếp và nhấp giỏ hàng.
- TUYỆT ĐỐI KHÔNG chứa số điện thoại hay từ ngữ cấm kỵ trên TikTok.
- TUYỆT ĐỐI KHÔNG chứa từ "bảo hành" dưới mọi hình thức (tránh bị nền tảng quét cam kết quá đà). Thay bằng: nhận hàng mở hộp kiểm tra thoải mái, hàng chuẩn xưởng.
- TUYỆT ĐỐI KHÔNG sáng tạo ý tưởng đâm chọc nguy hiểm (cầm đũa nhọn, dao kéo, vật nhọn đâm thử bạt). Thay vào đó tập trung vào thử sức căng chứa nước, độ bền nắng mưa thực tế, độ dẻo dai nguyên sinh.

QUY CÁCH ĐẦU RA:
- Trả về đúng {count} dòng, mỗi dòng là 1 ý tưởng video hoàn chỉnh.
- KHÔNG đánh số đầu dòng (1., 2.), KHÔNG gạch đầu dòng (-), KHÔNG thêm lời giải thích dẫn dắt.
"""

    from apps.core.ai_client import call_ai_chat
    try:
        sys_prompt = profile.get_effective_system_prompt() if profile else ""
        raw_res = call_ai_chat(prompt=prompt, system_prompt=sys_prompt, timeout=35, api_key=api_key)
        if raw_res:
            lines = [l.strip().lstrip("0123456789.-*• ") for l in raw_res.split("\n") if l.strip()]
            valid_lines = [clean_text(l) for l in lines if len(clean_text(l)) > 15]
            
            # Lọc chống trùng lặp với exclude_topics
            clean_existing = [e.lower().strip() for e in (exclude_topics or [])]
            unique_lines = []
            for l in valid_lines:
                l_lower = l.lower().strip()
                is_dup = any(ex in l_lower or l_lower in ex for ex in clean_existing if len(ex) > 15)
                if not is_dup:
                    unique_lines.append(l)
                elif len(unique_lines) < count:
                    unique_lines.append(l)

            if len(unique_lines) >= max(3, count // 2):
                return unique_lines[:count]
    except Exception as exc:
        logger.warning(f"⚠️ generate_unlimited_content_ideas lỗi: {exc}")

    # Fallback chất lượng cao: Ưu tiên chọn các topic chưa từng xuất hiện trong DB
    if pillar_info and pillar_info.get("topics"):
        source = list(pillar_info["topics"])
    else:
        source = get_all_preset_topics(profile)

    clean_existing = set(e.lower().strip() for e in (exclude_topics or []))
    unused_sources = [s for s in source if s.lower().strip() not in clean_existing]
    if len(unused_sources) >= count:
        source = unused_sources

    random.shuffle(source)
    return source[:count]


def generate_full_script_with_hook(
    api_key: str = "",
    topic: str = "",
    target_seconds: int = 40,
    profile: Optional[BrandProfile] = None
) -> Tuple[str, str, int]:
    """
    Sinh Kịch Bản Voiceover chuẩn xác độ dài số giây & Hook Title in lên Banner đầu video
    được cá nhân hóa theo từng Profile Shop.
    Trả về: (hook_title, script_text, word_count)
    """
    if not profile:
        profile = get_active_profile()

    brand_name = profile.name if profile else get_dynamic_constant("BRAND_NAME", BRAND_NAME)
    niche = profile.niche if profile else ""
    main_products = profile.main_products if profile else ""
    usp = profile.usp_highlights if profile else ""
    audience = profile.target_audience if profile else ""
    tone = profile.get_tone_of_voice_display() if profile else ""
    custom_instructions = profile.custom_prompt_instructions if profile else ""
    cta = profile.default_cta if profile else get_dynamic_constant("BRAND_CTA", BRAND_CTA)

    target_words = int(target_seconds * WORDS_PER_SECOND)
    min_words = max(20, target_words - 8)
    max_words = target_words + 8

    from apps.core.ai_client import call_ai_chat, build_creative_video_prompt
    prompt = build_creative_video_prompt(
        topic=topic,
        brand_name=brand_name,
        niche=niche,
        main_products=main_products,
        usp_highlights=usp,
        target_audience=audience,
        tone_of_voice=tone,
        custom_instructions=custom_instructions,
        cta=cta,
        min_words=min_words,
        max_words=max_words,
        include_hook_title=True
    )
    try:
        sys_prompt = profile.get_effective_system_prompt() if profile else ""
        raw_res = call_ai_chat(prompt=prompt, system_prompt=sys_prompt, timeout=35, api_key=api_key)
        if raw_res:
            lines = [l.strip() for l in raw_res.split("\n") if l.strip()]
            if len(lines) >= 2:
                hook = clean_text(lines[0])
                hook = re.sub(r"^(TIÊU ĐỀ|HOOK|TITLE):\s*", "", hook, flags=re.IGNORECASE)
                hook = sanitize_for_tiktok(hook)
                script = clean_text(" ".join(lines[1:]))
                script = sanitize_for_tiktok(script)
                word_count = len(script.split())
                return hook.strip(), script, word_count
            else:
                script = sanitize_for_tiktok(clean_text(raw_res))
                word_count = len(script.split())
                fallback_hook = (topic.strip() or f"{brand_name.upper()} CHÍNH HÃNG").upper()
                return fallback_hook, script, word_count
    except Exception as exc:
        raise RuntimeError(f"Lỗi tạo kịch bản AI: {exc}")

    raise RuntimeError("Không thể tạo nội dung kịch bản AI. Vui lòng bấm 'Thử Lại'!")


def clean_channel_hashtags(tags_str: str, remove_tags: list) -> str:
    """Loại bỏ các hashtag không thuộc về nền tảng đang chọn."""
    if not tags_str:
        return ""
    words = tags_str.split()
    filtered = []
    removes_lower = [t.lower().lstrip("#") for t in remove_tags]
    for w in words:
        clean_w = w.lower().lstrip("#")
        if clean_w not in removes_lower:
            filtered.append(w)
    return " ".join(filtered)


def fit_caption_with_tags(body_text: str, tags_str: str, max_limit: int = 150) -> str:
    """
    Ghép nội dung câu văn với danh sách hashtags sao cho tổng độ dài <= max_limit:
    - NGUYÊN TẮC VÀNG: BẢO VỆ NGUYÊN VẸN 100% CÂU TỪ CỦA AI, TUYỆT ĐỐI KHÔNG CẮT CỤT TỪ HAY DÙNG DẤU '...'!
    - Nếu tổng độ dài vượt quá max_limit: Giữ nguyên vẹn câu văn, giảm dần các hashtag phụ ở cuối cho tới khi vừa vặn.
    """
    body = body_text.strip().rstrip(".").rstrip("…").rstrip("...")
    if not body:
        return tags_str[:max_limit].strip()

    # Đảm bảo câu kết thúc bằng dấu chấm than hoặc chấm
    if not body.endswith(("!", ".", "?")):
        body += "!"

    # Nếu câu gốc đã quá dài gần bằng max_limit (cực hiếm)
    if len(body) >= max_limit:
        words = body.split()
        trimmed = ""
        for w in words:
            if len((trimmed + " " + w).strip()) <= (max_limit - 1):
                trimmed = (trimmed + " " + w).strip()
            else:
                break
        return trimmed + "!"

    tags_list = [t for t in tags_str.split() if t.startswith("#")]
    selected_tags = []
    current_len = len(body)

    for tag in tags_list:
        if current_len + 1 + len(tag) <= max_limit:
            selected_tags.append(tag)
            current_len += 1 + len(tag)
        else:
            # Bỏ qua tag không vừa để không vượt quá 150
            continue

    if selected_tags:
        return f"{body} {' '.join(selected_tags)}".strip()
    return body


def fit_shopee_caption(body_text: str, tags_str: str, lo: int = 100, hi: int = 110) -> str:
    """
    Caption Shopee: tổng (câu + hashtag) nằm trong khoảng lo..hi ký tự (mặc định 100–110).
    - Giữ nguyên câu của AI (không cắt cụt). Thêm hashtag theo thứ tự cho tới khi gần hi.
    - Nếu câu đã dài hơn hi thì rút gọn theo ranh giới từ và thêm dấu chấm than (không dùng '...').
    """
    body = (body_text or "").strip().rstrip("…").rstrip("...").rstrip(".").strip()
    if not body:
        body = "Săn ưu đãi tại Giỏ Hàng Shopee Video ngay"
    if not body.endswith(("!", "?")):
        body += "!"
    if len(body) > hi:
        words, out = body.split(), ""
        for w in words:
            cand = (out + " " + w).strip()
            if len(cand) <= hi - 1:
                out = cand
            else:
                break
        body = (out.rstrip("!?.,") or body[: hi - 1]) + "!"
    tags = [t for t in (tags_str or "").split() if t.startswith("#")]
    picked, total = [], len(body)
    for tag in tags:
        if total + 1 + len(tag) <= hi:
            picked.append(tag)
            total += 1 + len(tag)
    return f"{body} {' '.join(picked)}".strip()


def clean_social_body_text(text: str) -> str:
    """
    Làm sạch nội dung mô tả video social do AI sinh ra:
    - Loại bỏ triệt để các nhãn thô như Tiêu đề:, Mô tả:, Title:, Description:
    - Loại bỏ các dòng thông tin liên hệ thuần túy (VD: "- Hotline/Zalo: 0353...", "📞 Hotline: ...", "Kho hàng: ...")
      để đảm bảo chỉ có đúng 1 khối liên hệ duy nhất ở cuối.
    """
    if not text:
        return ""
    lines = []
    # Pattern nhận diện số điện thoại VN (ví dụ: 0353.106.446 hoặc 0977 348 396)
    phone_pattern = re.compile(r'(?:0\d{2,3}[.\s-]?\d{3}[.\s-]?\d{3,4})')

    for line in text.split("\n"):
        line_str = line.strip()
        if not line_str:
            continue
        # Bỏ các nhãn tiêu đề / mô tả thô
        clean_line = re.sub(r'^(Tiêu đề|Mô tả|Title|Description|Chủ đề|Nội dung|Shorts)\s*:\s*', '', line_str, flags=re.IGNORECASE).strip()
        lower_line = clean_line.lower()

        # Nếu dòng bắt đầu bằng dấu gạch ngang / bullet hoặc icon và chứa thông tin liên hệ
        is_contact_line = (
            lower_line.startswith(("-", "*", "•", "📞", "🏢", "👉", "lien he", "liên hệ"))
            and any(k in lower_line for k in ["hotline", "zalo", "tổng kho", "kho hàng", "tư vấn", "điện thoại", "sđt"])
        )
        # Hoặc dòng chứa số điện thoại cụ thể và từ khóa hotline/zalo
        has_phone_contact = bool(phone_pattern.search(clean_line) and any(k in lower_line for k in ["hotline", "zalo", "kho", "liên hệ", "tư vấn"]))

        # Hoặc tiêu đề khối "Thông tin liên hệ xưởng..."
        is_contact_header = any(lower_line.startswith(k) for k in [
            "thông tin liên hệ", "thông tin tư vấn", "liên hệ xưởng", "kho hàng:", "tổng kho:"
        ])

        if is_contact_line or has_phone_contact or is_contact_header:
            continue

        # Bỏ các hashtag nếu AI vô tình viết vào cuối bài (vì hệ thống tự nối hashtags)
        if clean_line.startswith("#"):
            continue

        if clean_line:
            lines.append(clean_line)

    return "\n\n".join(lines).strip()


def generate_quad_captions(
    topic: str,
    hook_title: Optional[str] = None,
    hashtags: Optional[str] = None,
    profile: Optional[BrandProfile] = None,
    script_text: Optional[str] = None,
    api_key: str = ""
) -> Tuple[str, str, str, str]:
    """
    AI TỰ ĐỘNG SINH 4 LOẠI CAPTION ĐỘC NHẤT, CHUẨN THUẬT TOÁN SEO CHO 4 KÊNH:
    1. TikTok Shop: Viết đúng 1 câu giật tít, tò mò, CTA giỏ hàng + BẢO TOÀN 100% HASHTAGS SHOP (KHÔNG CẮT BỚT).
       - TUYỆT ĐỐI KHÔNG DÙNG DẤU '...' CẮT CỤT TỪ! Câu từ phải trọn vẹn, chuẩn tiếng Việt. Không SĐT.
    2. Shopee Video: Viết đúng 1 câu voucher/freeship sàn, CTA giỏ Shopee + BẢO TOÀN 100% HASHTAGS SHOP (KHÔNG CẮT BỚT).
       - TUYỆT ĐỐI KHÔNG DÙNG DẤU '...' CẮT CỤT TỪ! Câu từ hoàn chỉnh 100%. Không SĐT.
    3. Facebook Reels: Thuyết phục, uy tín, ĐÚNG 1 KHỐI Hotline/Zalo + địa chỉ kho để chốt đơn, gắn độc quyền #facebookreels.
    4. YouTube Shorts: Chuẩn SEO tìm kiếm YouTube, đặt câu hỏi tương tác bình luận, ĐÚNG 1 KHỐI Hotline/Zalo, gắn #shorts.
       - TUYỆT ĐỐI KHÔNG lặp lại 2 lần liên hệ, KHÔNG dính chữ nhãn "Tiêu đề: ... Mô tả: ...".
    """
    if not profile:
        profile = get_active_profile()

    b_name = profile.name if profile else get_dynamic_constant("BRAND_NAME", BRAND_NAME)
    hotline = profile.hotline if (profile and profile.hotline) else ""
    address = profile.address if (profile and profile.address) else (f"Tổng kho {b_name}" if b_name else "")
    prod_info = (
        profile.main_products if (profile and profile.main_products)
        else (profile.niche if (profile and profile.niche) else "sản phẩm chính hãng")
    )
    usp_info = (
        profile.usp_highlights if (profile and profile.usp_highlights)
        else (profile.slogan if (profile and profile.slogan) else "chất lượng vượt trội, giá xưởng tận gốc")
    )
    clean_hook = remove_animal_icons((hook_title or topic).strip()).upper()

    # Hashtags chung (Thương hiệu & Ngành hàng)
    if hashtags:
        common_tags = hashtags.strip()
    elif profile:
        common_tags = (getattr(profile, 'hashtags_common', None) or getattr(profile, 'default_hashtags', None) or DEFAULT_HASHTAGS).strip()
    else:
        common_tags = DEFAULT_HASHTAGS

    # Hashtags riêng từng nền tảng cấu hình trong BrandProfile
    tt_specific = (getattr(profile, 'hashtags_tiktok', None) or "#tiktokshop #xuhuong").strip() if profile else "#tiktokshop #xuhuong"
    sp_specific = (getattr(profile, 'hashtags_shopee', None) or "#shopeevideo #shopeecheck").strip() if profile else "#shopeevideo #shopeecheck"
    fb_specific = (getattr(profile, 'hashtags_facebook', None) or "#facebookreels #reelsvn").strip() if profile else "#facebookreels #reelsvn"
    yt_specific = (getattr(profile, 'hashtags_youtube', None) or "#shorts #youtubeshorts").strip() if profile else "#shorts #youtubeshorts"

    tt_tags = clean_channel_hashtags(f"{common_tags} {tt_specific}".strip(), ["facebookreels", "youtubeshorts", "shopeevideo", "reelsvn"])
    sp_tags = clean_channel_hashtags(f"{common_tags} {sp_specific}".strip(), ["facebookreels", "youtubeshorts", "tiktokshop", "reelsvn"])
    fb_tags = clean_channel_hashtags(f"{common_tags} {fb_specific}".strip(), ["youtubeshorts", "shorts", "shortsfeed", "shopeevideo", "tiktokshop"])
    yt_tags = clean_channel_hashtags(f"{common_tags} {yt_specific}".strip(), ["facebookreels", "reelsvn", "viralreels", "shopeevideo", "tiktokshop"])

    # 1. GỌI AI ĐỂ VIẾT 4 CAPTION SÁNG TẠO ĐỘC NHẤT BÁM SÁT KỊCH BẢN
    try:
        from apps.core.ai_client import call_ai_chat
        import json

        ai_prompt = f"""Bạn là chuyên gia Sáng Tạo Nội Dung & Viral Video cho thương hiệu {b_name}.
Chủ đề video: "{topic}"
Tiêu đề Hook: "{clean_hook}"
Nội dung video: "{script_text or topic}"
Sản phẩm: {prod_info}. Cam kết/Điểm nổi bật: {usp_info}.

Hãy viết 4 CAPTION KHÁC BIỆT HOÀN TOÀN cho 4 nền tảng mạng xã hội:

1. "tiktok": Viết ĐÚNG 1 CÂU HOÀN CHỈNH tiếng Việt (khoảng 10-15 từ, 50-70 ký tự), giật tít, tò mò, bắt trend hoặc đánh trúng nhu cầu khách hàng, kêu gọi bấm xem giỏ hàng ở video.
QUY TẮC BẮT BUỘC TIKTOK:
- Câu từ phải TRỌN VẸN CÂU, CHUẨN NGỮ PHÁP, kết thúc bằng dấu '.' hoặc '!'.
- TUYỆT ĐỐI KHÔNG VIẾT DỞ DANG, TUYỆT ĐỐI KHÔNG ĐƯỢC CÓ DẤU BA CHẤM '...'.
- TUYỆT ĐỐI KHÔNG chứa số điện thoại, hotline, zalo, địa chỉ hay link ngoài.
- KHÔNG tự viết hashtags trong câu này (hệ thống sẽ tự ghép hashtags).

2. "shopee": Viết ĐÚNG 1 CÂU HOÀN CHỈNH tiếng Việt (khoảng 45-65 ký tự, để sau khi thêm hashtag tổng đạt 100-110 ký tự), nhấn mạnh ưu đãi giá tốt hoặc freeship sàn, kêu gọi bấm Giỏ Hàng Shopee Video.
QUY TẮC BẮT BUỘC SHOPEE:
- Câu từ phải TRỌN VẸN CÂU, CHUẨN NGỮ PHÁP, kết thúc bằng dấu '.' hoặc '!'.
- TUYỆT ĐỐI KHÔNG VIẾT DỞ DANG, TUYỆT ĐỐI KHÔNG ĐƯỢC CÓ DẤU BA CHẤM '...'.
- TUYỆT ĐỐI KHÔNG chứa số điện thoại, hotline, zalo, địa chỉ hay link ngoài.
- KHÔNG tự viết hashtags trong câu này (hệ thống sẽ tự ghép hashtags).

3. "facebook": ĐÚNG 1-2 CÂU NGẮN GỌN (tối đa 20-25 từ, dưới 110 ký tự) thuyết phục về {prod_info}, kêu gọi bình luận hoặc nhắn tin nhận ưu đãi.
QUY TẮC BẮT BUỘC FACEBOOK:
- Ngắn gọn súc tích, KHÔNG viết văn dài dòng.
- KHÔNG tự ghi khối Hotline/Zalo/Địa chỉ kho (hệ thống sẽ tự động gắn ở cuối).
- KHÔNG ghi các nhãn như "Tiêu đề:", "Mô tả:".

4. "youtube": ĐÚNG 1-2 CÂU NGẮN GỌN (tối đa 20-25 từ, dưới 110 ký tự) chuẩn SEO YouTube Shorts, nêu bật giá trị thực tế và kêu gọi bình luận.
QUY TẮC BẮT BUỘC YOUTUBE:
- Ngắn gọn súc tích, KHÔNG viết văn dài dòng.
- TUYỆT ĐỐI KHÔNG viết các chữ nhãn như "Tiêu đề:", "Mô tả:", "Title:", "Description:".
- TUYỆT ĐỐI KHÔNG tự viết khối thông tin liên hệ, hotline, địa chỉ kho.

Trả về DUY NHẤT một JSON hợp lệ (không kèm markdown ngoài):
{{"tiktok": "...", "shopee": "...", "facebook": "...", "youtube": "..."}}"""

        res_raw = call_ai_chat(prompt=ai_prompt, timeout=25, api_key=api_key)
        if res_raw:
            clean_json = res_raw.strip()
            if "```json" in clean_json:
                clean_json = clean_json.split("```json")[1].split("```")[0].strip()
            elif "```" in clean_json:
                clean_json = clean_json.split("```")[1].split("```")[0].strip()
            data = json.loads(clean_json)

            ai_tt = str(data.get("tiktok", "")).strip().rstrip("…").rstrip("...")
            ai_sp = str(data.get("shopee", "")).strip().rstrip("…").rstrip("...")
            ai_fb = str(data.get("facebook", "")).strip()
            ai_yt = str(data.get("youtube", "")).strip()

            if ai_tt and ai_fb:
                # Đảm bảo câu kết thúc lịch sự
                if not ai_tt.endswith(("!", ".", "?")):
                    ai_tt += "!"
                if not ai_sp.endswith(("!", ".", "?")):
                    ai_sp += "!"

                # Giữ chuẩn <= 150 ký tự cho TikTok & Shopee
                full_tt = fit_caption_with_tags(ai_tt, tt_tags, 150)
                full_sp = fit_shopee_caption(ai_sp, sp_tags, 100, 110)

                contact_line = f"📞 {hotline}" if hotline else ""
                shopee_url = (getattr(profile, "shopee_shop_url", None) or "").strip() if profile else ""
                tiktok_url = (getattr(profile, "tiktok_shop_url", None) or "").strip() if profile else ""
                shop_links = []
                if shopee_url:
                    shop_links.append(f"🛒 Shopee: {shopee_url}")
                if tiktok_url:
                    shop_links.append(f"🎵 TikTok: {tiktok_url}")
                links_line = "\n".join(shop_links)

                # Làm sạch và giữ ngắn gọn cho FB & YT (chỉ lấy 1-2 câu đầu nếu AI viết dài)
                clean_fb = clean_social_body_text(ai_fb).replace("\n\n", " ")
                if len(clean_fb) > 130:
                    sents = [s.strip() for s in re.split(r'(?<=[.!?])\s+', clean_fb) if s.strip()]
                    clean_fb = " ".join(sents[:2]) if sents else clean_fb[:130]

                clean_yt = clean_social_body_text(ai_yt).replace("\n\n", " ")
                if len(clean_yt) > 130:
                    sents = [s.strip() for s in re.split(r'(?<=[.!?])\s+', clean_yt) if s.strip()]
                    clean_yt = " ".join(sents[:2]) if sents else clean_yt[:130]

                fb_short_tags = " ".join(fb_tags.split()[:5])
                yt_short_tags = " ".join(yt_tags.split()[:5])

                full_fb = "\n".join(filter(None, [clean_fb, contact_line, links_line, fb_short_tags])).strip()
                full_yt = "\n".join(filter(None, [clean_yt, contact_line, links_line, yt_short_tags])).strip()

                return full_tt, full_sp, full_fb, full_yt
    except Exception as e:
        logger.warning(f"⚠️ Lỗi sinh caption bằng AI, dùng fallback đa dạng: {e}")

    # 2. FALLBACK NGẮN GỌN SÚC TÍCH KÈM LINK SHOPEE & TIKTOK CHO FB/YT
    fallback_tt_body = f"{clean_hook[:50]}! Bấm giỏ hàng nhận ưu đãi ngay!"
    cap_tiktok = fit_caption_with_tags(fallback_tt_body, tt_tags, 150)

    fallback_sp_body = f"{clean_hook[:50]}! Săn ưu đãi tại Giỏ Hàng Shopee Video ngay!"
    cap_shopee = fit_shopee_caption(fallback_sp_body, sp_tags, 100, 110)

    contact_line = f"📞 {hotline}" if hotline else ""
    shopee_url = (getattr(profile, "shopee_shop_url", None) or "").strip() if profile else ""
    tiktok_url = (getattr(profile, "tiktok_shop_url", None) or "").strip() if profile else ""
    shop_links = []
    if shopee_url:
        shop_links.append(f"🛒 Shopee: {shopee_url}")
    if tiktok_url:
        shop_links.append(f"🎵 TikTok: {tiktok_url}")
    links_line = "\n".join(shop_links)

    fb_short_tags = " ".join(fb_tags.split()[:5])
    yt_short_tags = " ".join(yt_tags.split()[:5])

    cap_facebook = "\n".join(filter(None, [
        f"{clean_hook}! {prod_info} bền đẹp, giao tận nơi.",
        contact_line,
        links_line,
        fb_short_tags
    ])).strip()

    cap_youtube = "\n".join(filter(None, [
        f"{clean_hook}! Giải pháp {prod_info} hiệu quả từ {b_name}.",
        contact_line,
        links_line,
        yt_short_tags
    ])).strip()

    return cap_tiktok, cap_shopee, cap_facebook, cap_youtube


def generate_dual_captions(
    topic: str,
    hook_title: Optional[str] = None,
    hashtags: Optional[str] = None,
    profile: Optional[BrandProfile] = None
) -> Tuple[str, str]:
    """
    Tương thích ngược: Trả về caption_ecommerce và caption_social sạch sẽ.
    """
    cap_tiktok, _, cap_facebook, _ = generate_quad_captions(topic, hook_title, hashtags, profile)
    return cap_tiktok, cap_facebook


def generate_tiktok_caption(
    topic: str,
    hook_title: Optional[str] = None,
    hashtags: Optional[str] = None,
    profile: Optional[BrandProfile] = None
) -> str:
    """Tương thích ngược: Mặc định trả về caption E-commerce chuẩn sàn."""
    ecom, _ = generate_dual_captions(topic, hook_title, hashtags, profile)
    return ecom


def generate_ai_hook_for_script(
    script_text: str,
    topic: str = "",
    profile: Optional[BrandProfile] = None
) -> str:
    """
    Sử dụng AI tự động đọc kịch bản và sáng tác 1 câu Hook CapCut giật tít 3-7 từ
    chuẩn ĐA NGÀNH HÀNG (thời trang, mỹ phẩm, gia dụng, nông sản, bể bạt...),
    tuyệt đối không cắt cụt chuỗi, không hardcode bất kỳ ngành hàng nào!
    """
    if not profile:
        profile = get_active_profile()

    b_name = profile.name if profile else "Cửa hàng"
    b_niche = profile.niche if profile else "Sản phẩm đời sống"

    from apps.core.ai_client import call_ai_chat

    prompt = f"""Bạn là một chuyên gia sáng tạo video ngắn TikTok Shop / Reels triệu view cho thương hiệu: "{b_name}" ({b_niche}).
Dựa vào nội dung kịch bản sau, hãy sáng tạo đúng 1 CÂU HOOK GIẬT TÍT (In lên banner đầu video).

Nội dung kịch bản:
\"\"\"{script_text[:600]}\"\"\"

Yêu cầu bắt buộc:
1. Câu hook CỰC KỲ NGẮN GỌN (Từ 3 đến tối đa 7 từ tiếng Việt).
2. Viết hoa toàn bộ, đánh trúng tâm lý tò mò, bất ngờ hoặc lợi ích lớn nhất của người xem theo đúng ngành hàng "{b_niche}".
3. KHÔNG dùng ngoặc kép, KHÔNG để nhãn "HOOK:", KHÔNG viết thêm bất kỳ câu giải thích nào. Chỉ trả về duy nhất 1 câu hook hoàn chỉnh.
"""
    try:
        raw = call_ai_chat(prompt=prompt, timeout=12)
        if raw:
            lines = [l.strip() for l in raw.splitlines() if l.strip()]
            if lines:
                h = re.sub(r'^(HOOK|TIÊU ĐỀ|TITLE)\s*[:\-]?\s*', '', lines[0], flags=re.IGNORECASE).strip()
                h = h.replace('"', '').replace("'", "")
                if h and len(h.split()) <= 10:
                    return h.upper()
    except Exception as e:
        logger.warning(f"AI gen hook fallback: {e}")

    # Fallback động hoàn toàn theo Profile nếu AI timeout
    if topic and len(topic.strip()) >= 5:
        clean_top = re.sub(r'^(Video|Clip|Giới thiệu)\s*[:\-]?\s*', '', topic.strip(), flags=re.IGNORECASE).strip()
        words = clean_top.split()
        return " ".join(words[:7]).upper()

    if profile and profile.main_products:
        return f"{profile.name.upper()} - {profile.main_products.split(',')[0].strip().upper()}"
    return f"{b_name.upper()} CHÍNH HÃNG"


def generate_ai_topic_for_script(
    script_text: str,
    profile: Optional[BrandProfile] = None
) -> str:
    """
    Sử dụng AI tự động tóm tắt nội dung kịch bản thành 1 tiêu đề chủ đề ngắn gọn (4-8 từ)
    chuẩn ĐA NGÀNH HÀNG, tuyệt đối không cắt cụt ký tự mù quáng hay hardcode ngành hàng nào!
    """
    if not profile:
        profile = get_active_profile()

    b_name = profile.name if profile else "Cửa hàng"
    b_niche = profile.niche if profile else "Sản phẩm"

    from apps.core.ai_client import call_ai_chat

    prompt = f"""Dựa vào kịch bản video sau của thương hiệu "{b_name}" ({b_niche}), hãy tóm tắt thành đúng 1 TIÊU ĐỀ CHỦ ĐỀ ngắn gọn (từ 4 đến 8 từ tiếng Việt).
Nội dung kịch bản:
\"\"\"{script_text[:600]}\"\"\"

Yêu cầu: Chỉ trả về duy nhất tiêu đề chủ đề, không thêm ngoặc kép hay từ thừa.
"""
    try:
        raw = call_ai_chat(prompt=prompt, timeout=12)
        if raw:
            lines = [l.strip() for l in raw.splitlines() if l.strip()]
            if lines:
                top = re.sub(r'^(CHỦ ĐỀ|TIÊU ĐỀ|TITLE|TOPIC)\s*[:\-]?\s*', '', lines[0], flags=re.IGNORECASE).strip()
                top = top.replace('"', '').replace("'", "")
                if top and 3 <= len(top.split()) <= 12:
                    return top
    except Exception as e:
        logger.warning(f"AI gen topic fallback: {e}")

    # Fallback động theo Profile
    if profile and profile.main_products:
        return f"{profile.name} - {profile.main_products.split(',')[0].strip()}"
    return f"Giới thiệu sản phẩm {b_name}"
