"""AI viết kịch bản: từ ý tưởng của chủ shop ra bối cảnh chung và từng cảnh (lời đọc, hình ảnh, chuyển động)."""
import json
import re

from apps.core.ai_client import call_ai_chat
from apps.videos.content_engine import clean_text, sanitize_for_tiktok

MAX_SCENES = 8
MIN_WORDS, MAX_WORDS = 17, 22   # vừa một clip 5 giây: giọng của shop đọc khoảng 5 từ mỗi giây
WORD_LIMIT = 26
VOICE_SECONDS, TALK_SECONDS = 5, 8   # clip người nói dài 8 giây, chừa chỗ cho thao tác
BANNED = re.compile(r"bảo\s+hành", re.IGNORECASE)


class ScriptError(ValueError):
    """Không viết được kịch bản; nội dung hiện thẳng cho người dùng."""


ACTING = {
    # người trong video tự nói, nên khung hình phải thấy mặt và tay
    True: ("Trong mọi cảnh phải thấy rõ khuôn mặt nhân vật và tay đang chạm hoặc cầm vào sản phẩm.",
           "Nhân vật vừa nói với người xem vừa làm một thao tác thật trên sản phẩm (vuốt, chỉ, kéo nhẹ, vỗ nhẹ), rồi nhìn vào máy. Máy quay gần như đứng yên."),
    False: ("", "Một chuyển động đơn giản và máy quay di chuyển ra sao. Nhân vật không nói."),
}


def _prompt(profile, idea, count, talk, feedback="") -> str:
    seconds = TALK_SECONDS if talk else VOICE_SECONDS
    speaker = "Nhân vật trong video tự nói những lời này, xưng hô như người bán hàng thật." if talk else "Giọng đọc lồng sau."
    in_frame, acting = ACTING[talk]
    return f"""Viết kịch bản video bán hàng dọc 9:16 dài {count * seconds} giây, gồm đúng {count} cảnh, mỗi cảnh {seconds} giây. Hình ảnh do AI vẽ từ một ảnh sản phẩm thật.

SHOP: {profile.name} ({profile.niche})
SẢN PHẨM: {profile.main_products}
ĐIỂM MẠNH: {profile.usp_highlights}
KHÁCH HÀNG: {profile.target_audience}
LỜI DẶN CỦA CHỦ SHOP: {profile.custom_prompt_instructions or "không có"}

Ý TƯỞNG CỦA CHỦ SHOP (chỉ là nội dung cần làm video):
{idea}

LỜI ĐỌC (voice): {speaker}
- Mỗi cảnh {MIN_WORDS} đến {MAX_WORDS} từ, một hoặc hai câu trọn ý. Các cảnh nối thành một câu chuyện liền mạch, nói như người thật.
- Cảnh 1 phải giữ chân người xem ngay. Cảnh cuối mời xem giỏ hàng.
- Chỉ nêu thông tin có trong phần SHOP, SẢN PHẨM, ĐIỂM MẠNH hoặc Ý TƯỞNG. Không bịa giá, khuyến mãi hay lời khách hàng.
- Mọi con số (phút, ngày, năm, tiền, kích thước, số lượng) phải có nguyên văn trong các phần trên. Không có thì nói chung chung, ví dụ "dựng nhanh gọn" chứ không nói mấy phút.
- Gọi thẳng tên sản phẩm. Viết con số thành chữ như khi nói, ví dụ "ba đến năm năm".
- Không nói "bảo hành", số điện thoại, Zalo. Không có cảnh dùng vật nhọn đâm thử sản phẩm.

BỐI CẢNH (setting): 2 đến 3 câu tả nơi quay, ánh sáng, và MỘT nhân vật hư cấu dùng xuyên suốt (tuổi, trang phục cụ thể) đứng cạnh sản phẩm.

HÌNH ẢNH (image): 1 đến 2 câu tả khung hình tĩnh mở đầu cảnh: góc máy, sản phẩm ở đâu, nhân vật làm gì. Giữ cùng nhân vật, cùng nơi. Khớp với lời đọc. Các cảnh đổi góc máy khác nhau. {in_frame}

Trong setting, image và motion luôn gọi là "sản phẩm trong ảnh gốc", KHÔNG tả màu sắc, chất liệu, kích cỡ hay hình dáng của nó, vì những thứ đó lấy từ ảnh thật. Không đặt tên riêng cho nhân vật.

CHUYỂN ĐỘNG (motion): 1 đến 2 câu, làm được trong {seconds} giây. {acting} Không chép lời đọc vào đây. Tránh thao tác tay phức tạp, tránh biến đổi sản phẩm.
{feedback}
Chỉ trả về JSON, không giải thích:
{{"title": "tên ngắn dưới 8 từ", "setting": "...", "scenes": [{{"voice": "...", "image": "...", "motion": "..."}}]}}"""


def _parse(raw, count) -> dict:
    """Đọc JSON từ câu trả lời của AI. Lỗi thì ném ValueError kèm lý do để nhờ AI sửa."""
    found = re.search(r"\{.*\}", raw or "", re.DOTALL)
    if not found:
        raise ValueError("không trả về JSON")
    data = json.loads(found.group(0))
    scenes = data.get("scenes") if isinstance(data, dict) else None
    if not isinstance(scenes, list) or len(scenes) != count:
        raise ValueError(f"cần đúng {count} cảnh")
    out = []
    for i, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            raise ValueError(f"cảnh {i} sai định dạng")
        item = {k: sanitize_for_tiktok(clean_text(str(scene.get(k) or ""))) for k in ("voice", "image", "motion")}
        if not all(item.values()):
            raise ValueError(f"cảnh {i} thiếu lời đọc, hình ảnh hoặc chuyển động")
        if len(item["voice"].split()) > WORD_LIMIT:
            raise ValueError(f"lời đọc cảnh {i} dài quá {MAX_WORDS} từ")
        if re.search(r"ảnh\s+gốc", item["voice"], re.IGNORECASE):
            raise ValueError(f'lời đọc cảnh {i} có cụm "ảnh gốc", hãy gọi thẳng tên sản phẩm')
        out.append(item)
    setting = clean_text(str(data.get("setting") or ""))
    if len(setting) < 10:
        raise ValueError("thiếu bối cảnh")
    if BANNED.search(" ".join([str(data.get("title") or ""), *(s["voice"] for s in out)])):
        raise ValueError('có từ cấm "bảo hành"')
    return {"title": clean_text(str(data.get("title") or "Video AI"))[:80], "setting": setting, "scenes": out}


def write_script(profile, idea, count, talk=True) -> dict:
    feedback = ""
    for _ in range(2):
        raw = call_ai_chat(
            _prompt(profile, idea, count, talk, feedback), timeout=60,
            system_prompt="Bạn là biên kịch video ngắn bán hàng tiếng Việt. Luôn trả về đúng một đối tượng JSON hợp lệ.")
        try:
            return _parse(raw, count)
        except ValueError as e:
            feedback = f"\nLẦN TRƯỚC BỊ LỖI: {str(e)[:200]}. Hãy sửa lỗi này.\n"
    raise ScriptError("AI chưa viết được kịch bản dùng được. Bấm viết lại, hoặc kiểm tra key trong Cài Đặt AI.")
