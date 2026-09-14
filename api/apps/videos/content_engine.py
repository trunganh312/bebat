"""
=============================================================================
CỖ MÁY ĐẺ CONTENT VÔ HẠN (INFINITE CONTENT ENGINE)
Chuyên biệt: BỂ BẠT PVC XANH BỘ ĐỘI 2 LỚP (DÀY 5 ZEM / 0.5MM) & THỦY SẢN
Thương hiệu: BỂ BẠT TRỌNG TRUNG — Kêu gọi nhấp giỏ hàng TikTok Shop
=============================================================================
"""

import os
import re
import random
from typing import List, Dict, Tuple, Optional
import google.generativeai as genai
from django.conf import settings
from apps.core.constants import (
    BRAND_NAME, DEFAULT_THICKNESS, WORDS_PER_SECOND, BRAND_CTA,
    DEFAULT_HASHTAGS, SEO_TITLES_BOSS, ORDER_CONTACT_TEXT
)
from apps.core.models import get_dynamic_constant

# 11 TRỤ CỘT CONTENT THỰC CHIẾN (CONTENT PILLARS)
CONTENT_PILLARS: Dict[str, Dict[str, any]] = {
    "seo_boss": {
        "title": "🎯 1. Tiêu Đề Chuẩn SEO Theo Yêu Cầu Của Sếp (Tặng Kèm Van Xả Đáy)",
        "desc": "Bộ từ khóa tìm kiếm có nhu cầu cao: Nuôi cá, ốc, ếch, lươn đủ size, may sẵn đóng khoen, tặng kèm van xả đáy tiện lợi.",
        "icon": "🎯",
        "topics": SEO_TITLES_BOSS
    },
    "myth_busting": {
        "title": "🔥 1. Hook Giật Tít & Phá Vỡ Định Kiến (Myth Busting)",
        "desc": "Đập tan định kiến hồ xi măng tốt hơn, vạch trần chi phí ngầm, kích thích tò mò tột độ.",
        "icon": "🔥",
        "topics": [
            "Đừng dại xây hồ xi măng nếu chưa biết 3 sự thật này về bể bạt PVC 5 zem xanh bộ đội!",
            "Nuôi lươn bằng bể bạt: Trò lừa đảo hay cơ hội làm giàu thật sự của bà con nông dân?",
            "Sự thật về độ bền bể bạt PVC mà các thợ xây hồ xi măng không bao giờ muốn bạn biết!",
            "Tại sao hàng ngàn trang trại nuôi thủy sản miền Tây đồng loạt đập bỏ hồ xây chuyển sang bể bạt?",
            "Bể bạt mỏng manh sao nuôi được cá lớn? Xem ngay thử thách thực tế này bạn sẽ ngã ngửa!",
            "Đừng mua bể bạt nuôi thủy sản nếu bạn chưa biết cách phân biệt bạt 2 lớp 5 zem và bạt tái chế!",
            "Có phải bể bạt chỉ xài được 1-2 năm là rách? Sự thật về độ bền 3-5 năm của bạt PVC Trọng Trung!",
        ]
    },
    "pain_points": {
        "title": "⚡ 2. Đánh Trúng Nỗi Đau Khách Hàng (Pain Points)",
        "desc": "Nước ao nóng, hồ xi măng nứt xì phèn lươn nấm bệnh, thay nước mệt mỏi.",
        "icon": "⚡",
        "topics": [
            "Nắng nóng gay gắt cá chết hàng loạt vì nước ao quá nóng? Cách hạ nhiệt cứu ao trong 5 phút!",
            "Hồ xi măng bị nứt nẻ, xì phèn làm lươn bị bệnh nấm da chết dần? Đây là cách khắc phục triệt để!",
            "Mỗi lần thay nước ao cá mất cả buổi chiều mệt đứt hơi? Giải pháp rốn xả đáy chỉ 30 giây là sạch bóng!",
            "Đào ao đất nuôi tôm cá sợ nhất mưa lũ tràn bờ mất trắng? Bể bạt nổi giải quyết dứt điểm nỗi lo!",
            "Bỏ ra hàng chục triệu xây hồ cố định, lúc muốn chuyển vị trí hay trả đất thì chỉ biết đập bỏ?",
            "Ao đất nuôi lâu năm bị ô nhiễm đáy bùn hôi thối, vi khuẩn tích tụ làm cá chậm lớn? Đổi sang bể bạt ngay!",
            "Nuôi lươn trong bể xi măng lươn cọ xát rách da chảy máu? Giải pháp bể bạt mềm êm ái!",
        ]
    },
    "roi_economics": {
        "title": "💰 3. Bài Toán Kinh Tế & Thu Hồi Vốn (ROI & Cost)",
        "desc": "So sánh chi phí, vốn ít lời nhanh, tận dụng đất trống sau nhà thu tiền triệu.",
        "icon": "💰",
        "topics": [
            "Bảng tính chi tiết vốn đầu tư 1 vụ nuôi ốc nhồi trong bể bạt PVC: Vốn 5 triệu thu về bao nhiêu?",
            "So sánh chi phí nuôi 1.000 con lươn: Xây hồ xi măng tốn 15 triệu, bể bạt chỉ mất 3 triệu đồng!",
            "Khởi nghiệp với số vốn 10 triệu đồng: Nên chọn nuôi con gì trong bể bạt để có lãi nhanh nhất?",
            "Tại sao làm bể bạt PVC 5 zem giúp bà con tiết kiệm được 70% chi phí đầu tư ban đầu?",
            "Chỉ với 20m2 đất sau nhà, chàng trai thu về 25 triệu mỗi tháng nhờ mô hình bể bạt nuôi lươn không bùn!",
            "Chi phí thay nước và điện nước nuôi thủy sản: Bể bạt tiết kiệm hơn ao đất truyền thống như thế nào?",
            "Nuôi ốc nhồi bể bạt: Vốn mua bạt Trọng Trung 1 lần dùng 3-5 năm, mỗi năm thu 3 lứa ốc lãi ròng!",
        ]
    },
    "tech_hacks": {
        "title": "🛠️ 4. Bí Quyết Kỹ Thuật & Mẹo Nhà Nghề (Tips & Hacks)",
        "desc": "Chỉnh rốn xả đáy, tạo giá thể lươn, thuần nước, cân bằng nhiệt độ mùa hè.",
        "icon": "🛠️",
        "topics": [
            "Bí quyết chỉnh rốn xả đáy thông minh: Tự động gom sạch 100% phân và thức ăn thừa đáy bể!",
            "Cách xử lý mùi bạt mới chỉ trong 24 giờ cực đơn giản trước khi thả con giống an toàn tuyệt đối!",
            "Kỹ thuật làm chùm dây nilon tạo giá thể cho lươn bám không bao giờ lo trầy xước da!",
            "Cách che lưới lan và cân bằng nhiệt độ nước trong bể bạt vào những ngày hè nắng nóng 40 độ!",
            "Mẹo thuần nước và cân bằng độ pH chuẩn chỉ trước khi thả ốc nhồi giống vào bể bạt!",
            "Thiết kế hệ thống cấp thoát nước tuần hoàn cho dàn 5 bể bạt chỉ tốn chưa tới 1 triệu đồng!",
            "Kỹ thuật tạo rốn phễu lòng chảo đáy bể bạt để chất thải tự trôi về miệng xả không cần quét!",
        ]
    },
    "durability": {
        "title": "🛡️ 5. Độ Bền Thực Tế & Chất Lượng Bạt 5 Zem",
        "desc": "Bạt PVC 5 zem 2 lớp dẻo dai, chống thấm tuyệt đối, chịu nắng mưa tốt 3-5 năm ngoài trời (không phóng đại).",
        "icon": "🛡️",
        "topics": [
            "Kiểm tra độ dẻo dai và lực đàn hồi của bạt PVC 2 lớp 5 zem xanh bộ đội: Chịu sức căng nước cực tốt!",
            "Bạt PVC 5 zem tráng nhựa chống tia cực tím UV: Bỏ ngoài trời nắng mưa suốt 3-5 năm vẫn bền bỉ chống thấm tốt!",
            "Khung sắt ống kẽm phi 27 kết hợp bạt PVC Trọng Trung: Chịu tải hàng chục tấn nước an toàn tuyệt đối!",
            "Phân biệt bạt PVC 5 zem nguyên sinh của Trọng Trung và các loại bạt nhựa tái chế trôi nổi giá rẻ!",
            "Hướng dẫn bảo quản bể bạt bền bỉ: Tránh để gần cành cây gai nhọn hay đinh ốc và cách bảo dưỡng dùng 3-5 năm!",
            "Tại sao bạt phải dày đúng 5 zem (0.5mm)? Đừng ham bạt mỏng 3 zem giá rẻ vài tháng là rò nước!",
        ]
    },
    "eel_farming": {
        "title": "🌾 6. Nuôi Lươn Không Bùn Năng Suất Cao",
        "desc": "Mật độ nuôi, thay nước nhàn tênh, phòng bệnh xuất huyết, thịt vàng óng bán giá cao.",
        "icon": "🌾",
        "topics": [
            "Mô hình nuôi lươn không bùn bể bạt Trọng Trung: Mật độ 300 con/m2, lươn ăn khỏe lớn nhanh như thổi!",
            "Quy trình thay nước bể lươn mỗi ngày: Nhàn tênh chỉ cần rút ống xả, không cần lội vào bể!",
            "Cách phòng tránh bệnh xuất huyết và nấm mang cho lươn khi nuôi trong môi trường bể bạt sạch!",
            "Kinh nghiệm chọn lươn giống sạch bệnh và cách tập cho lươn ăn thức ăn công nghiệp trong bể bạt!",
            "Tại sao nuôi lươn không bùn bằng bể bạt lại cho thịt thơm ngon, da vàng óng, thương lái tranh nhau mua?",
            "Lịch cho lươn ăn và thay nước chuẩn khoa học giúp lươn tăng trọng gấp đôi sau 3 tháng!",
        ]
    },
    "snail_farming": {
        "title": "🐌 7. Nuôi Ốc Nhồi & Ba Ba Làm Giàu",
        "desc": "Nuôi ốc bươu đen vốn ít tận dụng cỏ rác, ấp trứng nở 90%, bổ sung khoáng mòn vỏ.",
        "icon": "🐌",
        "topics": [
            "Nuôi ốc bươu đen (ốc nhồi) trong bể bạt PVC: Vốn ít, thức ăn tận dụng rau củ cỏ quanh vườn!",
            "Cách ấp trứng ốc nhồi đạt tỷ lệ nở trên 90% ngay bên cạnh bể bạt nuôi thương phẩm!",
            "Kỹ thuật tạo vi sinh và nuôi bèo cám làm nguồn thức ăn dồi dào cho ốc nhồi trong bể bạt!",
            "Mô hình nuôi ba ba gai trong bể bạt PVC: Kiểm soát nguồn nước tốt, ba ba nhanh lớn da bóng đẹp!",
            "Ốc nhồi bị thủng vỏ hoặc mòn đít khi nuôi bể bạt? Nguyên nhân và cách bổ sung khoáng cấp tốc!",
            "Thiết kế giàn leo và thả lục bình tạo bóng mát cho ốc nhồi đẻ sai trong bể bạt Trọng Trung!",
        ]
    },
    "fish_farming": {
        "title": "🐟 8. Nuôi Cá Trê, Cá Lóc, Cá Chạch Quế",
        "desc": "Nuôi cá trê lai mật độ dày 3 tháng thu hoạch, cá sạch không mùi bùn hôi.",
        "icon": "🐟",
        "topics": [
            "Nuôi cá trê lai mật độ siêu dày trong bể bạt tròn: 3 tháng xuất bán lứa đầu tiên thu tiền triệu!",
            "Mô hình nuôi cá chạch quế trong bể bạt di động: Dễ quản lý dịch bệnh, đầu ra bao tiêu giá cao!",
            "Nuôi cá lóc trong bể bạt chữ nhật: Cách hạn chế cá nhảy ra ngoài và giữ nước luôn sạch!",
            "Tận dụng góc vườn nhà lắp 2 bể bạt nuôi cá rô đồng: Mỗi tuần có cá sạch ăn, dư bán kiếm tiền chợ!",
            "So sánh nuôi cá trê trong bể bạt và nuôi ao bùn: Bể bạt sạch sẽ, không mùi tanh, thương lái chuộng hơn!",
            "Mẹo cho cá ăn bằng máng nổi trong bể bạt giúp kiểm soát lượng thức ăn, không thừa ô nhiễm nước!",
        ]
    },
    "diy_setup": {
        "title": "🏠 9. Hướng Dẫn Tự Lắp Đặt Tại Nhà (Do It Yourself)",
        "desc": "Tự dựng bể tròn/chữ nhật trong 30 phút, đặt nền cát chống chuột, lắp mặt bích rốn xả.",
        "icon": "🏠",
        "topics": [
            "Tự tay dựng xong một chiếc bể bạt tròn khung sắt mạ kẽm tại nhà chỉ trong 30 phút một mình!",
            "Nên chọn bể bạt hình tròn hay hình chữ nhật? Kích thước nào tối ưu nhất cho diện tích vườn nhà bạn?",
            "Cách đặt nền cát hoặc lót bạt cũ trước khi dựng bể để chống chuột cắn và đá nhọn làm rách đáy!",
            "Hướng dẫn khoét lỗ và gắn mặt bích rốn xả đáy chống rò rỉ nước 100% cực kỳ đơn giản!",
            "Có thể tháo gỡ và gấp gọn bể bạt chuyển sang khu đất khác trong bao lâu? Xem video thực tế này!",
            "Bí quyết dựng khung ống kẽm vững như bàn thạch chịu 10m3 nước không rung lắc!",
        ]
    },
    "qa_guarantee": {
        "title": "🤝 10. Giải Đáp Thắc Mắc & Cam Kết Xưởng (Q&A & Guarantee)",
        "desc": "Bảo hành 5 năm, may ép kích thước theo yêu cầu, giao tận nơi, quà tặng rốn xả.",
        "icon": "🤝",
        "topics": [
            "Bể bạt để ngoài trời nắng gắt nước có bị nóng làm chết cá không? Giải đáp thắc mắc của bà con!",
            "Đất nhà tôi dốc hoặc không bằng phẳng thì có lắp đặt được bể bạt PVC không? Cách xử lý mặt bằng!",
            "Bạt PVC 5 zem xưởng Trọng Trung bảo hành bao nhiêu năm? Chính sách bảo hành và hỗ trợ kỹ thuật trọn đời!",
            "Xưởng nhận may gia công bể bạt theo kích thước yêu cầu của bà con: Giao hàng tận nhà toàn quốc!",
            "Mua bể bạt hôm nay được tặng ngay trọn bộ rốn xả đáy và keo dán bạt chuyên dụng tận tay!",
            "Khách hàng ở xa đặt mua bể bạt Trọng Trung nhận hàng kiểm tra thử nước rồi mới thanh toán!",
        ]
    }
}


def get_all_preset_topics() -> List[str]:
    """Lấy danh sách tất cả các chủ đề kinh điển sẵn có."""
    all_topics = []
    for key, data in CONTENT_PILLARS.items():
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


def sanitize_for_tiktok(text: str) -> str:
    """Lọc bỏ số điện thoại và các từ khóa cấm kỵ trên TikTok."""
    # Xóa số điện thoại dạng 09xx, 08xx, 03xx, 07xx, 05xx
    cleaned = re.sub(r"(?:\+84|0)[35789]\d{8,9}", "", text)
    cleaned = re.sub(r"(?i)\b(hotline|zalo|sđt|số điện thoại|alo|gọi điện|nháy máy)\b", "nhắn tin", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip()


def generate_unlimited_content_ideas(
    api_key: str,
    pillar_key: Optional[str] = None,
    count: int = 10,
    custom_keyword: Optional[str] = None
) -> List[str]:
    """
    CỖ MÁY ĐẺ CONTENT: Dùng Gemini sáng tạo hàng loạt ý tưởng video ngắn mới lạ,
    đánh trúng tâm lý bà con chăn nuôi thủy sản, phù hợp thuật toán TikTok/Reels.
    """
    brand_name = get_dynamic_constant("BRAND_NAME", BRAND_NAME)
    thickness = get_dynamic_constant("DEFAULT_THICKNESS", DEFAULT_THICKNESS)

    pillar_info = CONTENT_PILLARS.get(pillar_key) if pillar_key else None
    pillar_context = f'Trọng tâm khai thác trụ cột: "{pillar_info["title"]}" — {pillar_info["desc"]}' if pillar_info else "Khai thác đa dạng góc nhìn: Đập tan định kiến hồ xi măng, nỗi đau ao bùn nước nóng, bài toán kinh tế tiết kiệm 70%, kỹ thuật rốn xả đáy gom phân 1 phút, bạt 5 zem bền bỉ 3-5 năm (thực tế, không phóng đại), mô hình lươn/ốc/cá thực chiến."

    keyword_context = f'Từ khóa bổ trợ mong muốn: "{custom_keyword.strip()}"' if custom_keyword and custom_keyword.strip() else ""

    prompt = f"""Bạn là Giám đốc Sáng tạo nội dung video ngắn triệu view trên TikTok cho thương hiệu: "{brand_name}".
Ngành hàng cốt lõi: BỂ BẠT PVC XANH BỘ ĐỘI 2 LỚP ĐỘ DÀY {thickness}, CHUYÊN NUÔI THỦY SẢN (Lươn không bùn, ốc nhồi, cá trê, cá lóc, cá chạch, trữ nước...).

{pillar_context}
{keyword_context}

NHIỆM VỤ: Hãy sáng tạo chính xác {count} tiêu đề / ý tưởng kịch bản video ngắn ĐỘC ĐÁO, CÂU VIEW MẠNH, KHÔNG TRÙNG LẶP.
Yêu cầu bắt buộc:
- Độ bền bạt: Chuẩn thực tế 3-5 năm ngoài trời (TUYỆT ĐỐI KHÔNG PHÓNG ĐẠI, KHÔNG nói 8-10 năm hay vĩnh viễn).
- CẤM TUYỆT ĐỐI: KHÔNG được bảo khách cầm đồ nhọn xiên bạt, KHÔNG xúi lấy dao kéo rạch chọc bạt hay làm trò nguy hiểm.
- Tập trung vào tính thực tế: Chống thấm nước tuyệt đối, dẻo dai đàn hồi tốt, van xả đáy gom cặn thay nước nhàn, chi phí rẻ hơn hồ xi măng 70%.
- Câu Hook 3 giây đầu giật gân, khơi gợi tò mò hoặc đánh trúng nỗi đau người nông dân.
- Ngắn gọn, súc tích (15 - 28 từ mỗi ý tưởng).
- Giọng điệu chân chất, thực chiến, đáng tin cậy.
- TUYỆT ĐỐI KHÔNG chứa số điện thoại hay từ ngữ cấm kỵ trên TikTok.

QUY CÁCH ĐẦU RA:
- Trả về đúng {count} dòng, mỗi dòng là 1 ý tưởng video hoàn chỉnh.
- KHÔNG đánh số đầu dòng (1., 2.), KHÔNG gạch đầu dòng (-), KHÔNG thêm lời giải thích dẫn dắt.
"""

    if api_key:
        genai.configure(api_key=api_key)
        for model_name in ["gemini-2.5-flash", "gemini-1.5-flash", "gemini-flash-latest", "gemini-3.6-flash"]:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                if response and response.text:
                    lines = [l.strip().lstrip("0123456789.-*• ") for l in response.text.split("\n") if l.strip()]
                    valid_lines = [clean_text(l) for l in lines if len(clean_text(l)) > 15]
                    if len(valid_lines) >= max(3, count // 2):
                        return valid_lines[:count]
            except Exception:
                continue

    # Fallback chất lượng cao từ kho mẫu
    if pillar_info and pillar_info.get("topics"):
        source = list(pillar_info["topics"])
    else:
        source = get_all_preset_topics()

    random.shuffle(source)
    return source[:count]


def generate_full_script_with_hook(
    api_key: str,
    topic: str,
    target_seconds: int = 40
) -> Tuple[str, str, int]:
    """
    Sinh Kịch Bản Voiceover chuẩn xác độ dài số giây & Hook Title in lên Banner đầu video.
    Trả về: (hook_title, script_text, word_count)
    """
    brand_name = get_dynamic_constant("BRAND_NAME", BRAND_NAME)
    thickness = get_dynamic_constant("DEFAULT_THICKNESS", DEFAULT_THICKNESS)
    cta = get_dynamic_constant("BRAND_CTA", BRAND_CTA)

    target_words = int(target_seconds * WORDS_PER_SECOND)
    min_words = max(20, target_words - 8)
    max_words = target_words + 8

    prompt = f"""Bạn là một biên kịch hàng đầu chuyên viết kịch bản video ngắn TikTok Shop triệu view cho thương hiệu "{brand_name}".
Chủ đề video này: "{topic}".
Sản phẩm: BỂ BẠT PVC 2 LỚP XANH BỘ ĐỘI ĐỘ DÀY ĐÚNG {thickness}.

CẤU TRÚC KỊCH BẢN CHUẨN VIRAL TIKTOK SHOP:
1. MỞ ĐẦU (Giây 1-3): Hook câu view cực mạnh, đặt câu hỏi hoặc nêu nỗi đau khiến bà con dừng lại xem ngay.
2. THÂN BÀI: Giới thiệu giải pháp Bể bạt PVC xanh bộ đội của {brand_name}: Bạt dày {thickness} siêu dẻo dai, bền 3-5 năm ngoài trời nắng mưa (thực tế, không phóng đại), rẻ hơn hồ xi măng 70%, lắp ráp 30 phút, rốn xả đáy gom phân thay nước chỉ 1 phút.
3. KẾT BÀI (CTA): "{cta}"

QUY TẮC TUÂN THỦ TIKTOK BẮT BUỘC:
- ĐỘ BỀN THỰC TẾ: Bạt bền 3 đến 5 năm ngoài trời. TUYỆT ĐỐI KHÔNG PHÓNG ĐẠI, KHÔNG nói quá sự thật, KHÔNG bảo bền 8-10 năm.
- CẤM TUYỆT ĐỐI: KHÔNG được bảo khách cầm đồ nhọn xiên bạt, KHÔNG xúi lấy dao kéo chọc thủng bạt.
- TUYỆT ĐỐI KHÔNG đọc số điện thoại, KHÔNG đọc chuỗi số, KHÔNG nhắc từ "hotline", "Zalo", "gọi điện", "SĐT".
- Chỉ nhắc thương hiệu: "{brand_name}".
- Dòng 1: TIÊU ĐỀ HOOK VIẾT HOA (Dưới 7 từ, in lên banner trên đầu video). Ví dụ: BỂ BẠT TRỌNG TRUNG 5 ZEM
- Dòng 2 trở đi: Lời đọc Voiceover liền mạch, ĐÚNG TỪ {min_words} ĐẾN {max_words} TỪ TIẾNG VIỆT (rất quan trọng để khớp video {target_seconds}s).
- Tuyệt đối KHÔNG ghi chú thích cảnh [Cảnh 1], [Hình ảnh], KHÔNG dùng dấu ngoặc.
"""

    if api_key:
        genai.configure(api_key=api_key)
        for model_name in ["gemini-2.5-flash", "gemini-1.5-flash", "gemini-flash-latest", "gemini-3.6-flash"]:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                if response and response.text:
                    lines = [l.strip() for l in response.text.split("\n") if l.strip()]
                    if len(lines) >= 2:
                        hook = clean_text(lines[0])
                        hook = re.sub(r"^(TIÊU ĐỀ|HOOK|TITLE):\s*", "", hook, flags=re.IGNORECASE)
                        hook = sanitize_for_tiktok(hook)
                        script = clean_text(" ".join(lines[1:]))
                        script = sanitize_for_tiktok(script)
                        word_count = len(script.split())
                        return hook[:35], script, word_count
                    else:
                        script = sanitize_for_tiktok(clean_text(response.text))
                        word_count = len(script.split())
                        return topic[:30].upper(), script, word_count
            except Exception:
                continue

    # Fallback chất lượng cao chuẩn thương hiệu Trọng Trung
    hook = f"{brand_name.upper()} 5 ZEM BỀN BỈ"
    script = (
        f"Bà con đang muốn nuôi thủy sản nhưng sợ chi phí xây hồ xi măng quá tốn kém? "
        f"Hãy tham khảo ngay giải pháp bể bạt PVC xanh bộ đội 2 lớp của {brand_name}. "
        f"Chất liệu bạt dày chuẩn {thickness} tráng nhựa dẻo dai, chịu nắng mưa ngoài trời suốt ba đến năm năm bền bỉ, chống thấm tuyệt đối không lo rò rỉ. "
        f"Hệ thống rốn xả đáy thông minh tự gom sạch phân cặn thức ăn, thay nước chỉ mất một phút mỗi ngày cực nhàn. "
        f"Chi phí tiết kiệm đến bảy mươi phần trăm so với xây hồ cố định, lắp đặt ba mươi phút là thả giống được ngay. "
        f"{cta}"
    )
    script = sanitize_for_tiktok(script)
    word_count = len(script.split())
    return hook, script, word_count


def generate_tiktok_caption(
    topic: str,
    hook_title: Optional[str] = None,
    hashtags: Optional[str] = None
) -> str:
    """
    Tự động sinh Caption đăng bài hoàn chỉnh chuẩn SEO TikTok:
    Bao gồm Tiêu đề giật tít, mô tả quà tặng van xả đáy, độ bền bạt 5 zem, lời kêu gọi giỏ hàng và bộ hashtags bắt buộc.
    """
    thickness = get_dynamic_constant("DEFAULT_THICKNESS", DEFAULT_THICKNESS)
    tags = hashtags or get_dynamic_constant("DEFAULT_HASHTAGS", DEFAULT_HASHTAGS)
    order_contact = get_dynamic_constant("ORDER_CONTACT_TEXT", ORDER_CONTACT_TEXT)

    title_part = (hook_title or topic).strip()
    caption = (
        f"🐟 {title_part.upper()}\n"
        f"✅ Bể bạt PVC {thickness} siêu bền 3-5 năm - Tặng kèm van xả đáy tiện lợi\n"
        f"📞 {order_contact}\n"
        f"🛒 Nhấp giỏ hàng góc dưới video để đặt mua trực tiếp tận xưởng!\n"
        f"{tags}"
    )
    return caption

