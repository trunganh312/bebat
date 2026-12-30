import re


def clean_video_title(title: str) -> str:
    """
    Làm sạch tiêu đề video để chuẩn bị đăng lên các mạng xã hội:
    - Loại bỏ tiền tố tên shop/nhãn trong ngoặc vuông ở đầu: ví dụ '[Bể Bạt Trọng Trung] ', '[Đã cắt] '
    - Loại bỏ hậu tố thời lượng render nội bộ: ví dụ ' (35.0s)', ' (47.9S)', ' (35s)'
    - Trả về tiêu đề sạch sẽ, tự nhiên, không lộ dấu vết kỹ thuật nội bộ.
    """
    if not title:
        return ""

    text = title.strip()

    # 1. Loại bỏ các tiền tố trong ngoặc vuông ở đầu chuỗi ([Shop], [Đã cắt],...)
    text = re.sub(r"^(\[[^\]]*\]\s*)+", "", text)

    # 2. Loại bỏ các cụm thời lượng tính bằng giây: (35.0s), (35s), (47.9S)...
    text = re.sub(r"\s*\(\s*\d+(?:\.\d+)?\s*s\s*\)", "", text, flags=re.IGNORECASE)

    # 3. Làm sạch khoảng trắng thừa
    text = re.sub(r"\s+", " ", text).strip()

    return text
