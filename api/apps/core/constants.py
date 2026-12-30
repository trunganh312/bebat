"""
Hằng số toàn hệ thống cho Bể Bạt Trọng Trung Platform.
"""

# =============================================================================
# BRAND CONSTANTS
# =============================================================================
BRAND_NAME = "Bể Bạt Trọng Trung"
BRAND_FULL_NAME = "Xưởng Bể Bạt Trọng Trung - Bạt PVC Thủy Sản Chuyên Nghiệp"
BRAND_SLOGAN = "Bể bạt PVC xanh bộ đội 5 zem siêu bền - Lựa chọn số 1 của nhà nông làm giàu"
BRAND_CTA = "Bà con nhấp ngay tay vào giỏ hàng màu vàng ở góc dưới video để chọn kích thước và đặt mua trực tiếp từ xưởng Bể Bạt Trọng Trung nhé!"

# Độ dày chuẩn của xưởng
DEFAULT_THICKNESS = "5 zem (0.5mm)"
THICKNESS_DESC = "Bạt PVC nguyên sinh 2 lớp độ dày 5 zem (0.5mm) xanh bộ đội, dẻo dai, chống thấm nước, chịu nắng mưa tốt 3-5 năm ngoài trời (không phóng đại)"

# Hotline & Số điện thoại đặt hàng theo yêu cầu
HOTLINE_PHONES = ["0353106446", "0977348396"]
ORDER_CONTACT_TEXT = "Đặt hàng (Sdt). 0353106446 và 0977348396"

# Bộ Hashtags bắt buộc chuẩn SEO TikTok theo yêu cầu của Sếp
DEFAULT_HASHTAGS = "#luoibattrongtrung #bebatpvc #bebatnuoithuysan #beboichobe #videohangdoisong"

# Danh sách tiêu đề chuẩn SEO khách có nhu cầu cao (Sếp giao trực tiếp)
SEO_TITLES_BOSS = [
    "Bể Bạt Nuôi Cá, Ốc, Ếch, Lươn PVC Cao Cấp - Đủ Kích Cỡ, Tặng Kèm Van Xả Đáy Tiện Lợi",
    "Bể bạt PVC nuôi cá ốc đủ kích cỡ tặng van xả đáy",
    "Bể bạt nuôi ếch lươn siêu bền tặng kèm van xả",
    "Bể bạt PVC may sẵn đủ size tặng van xả đáy",
    "Bể bạt nuôi thủy sản giá rẻ tặng van xả tiện lợi",
    "Bể bạt PVC chống thấm tốt tặng kèm van xả đáy",
    "Mô hình chăn nuôi giá rẻ bằng bể bạt PVC",
    "Mua bể bạt PVC nuôi cá - Tặng van xả đáy!",
    "Bể bạt may sẵn đóng khoen - Tiện lợi, dễ dùng",
]

# Kênh TikTok đối thủ mặc định để cào video tham khảo
DEFAULT_COMPETITOR_CHANNEL = "https://www.tiktok.com/@bebatthinhtheu"
DEFAULT_COMPETITORS_LIST = [
    "https://www.tiktok.com/@bebatthinhtheu",
    "https://www.tiktok.com/@tongkhobatluoiminhkhang"
]

# Các chủ đề video chung chung khi không chỉ định sản phẩm cụ thể
GENERAL_VIDEO_TOPICS = SEO_TITLES_BOSS + [
    "Xưởng Bể Bạt Trọng Trung: Bể bạt PVC 5 zem xanh bộ đội bền bỉ 3-5 năm nuôi lươn không bùn, ốc nhồi, cá tôm",
    "Nuôi thủy sản bể bạt PVC 5 zem: Tiết kiệm 70% chi phí so với xây hồ xi măng, lắp đặt nhanh 30 phút",
    "Bể bạt Trọng Trung độ dày 5 zem dẻo dai chịu nắng mưa 3-5 năm ngoài trời, van xả đáy thay nước cực nhàn",
    "Mô hình nuôi lươn không bùn và ốc nhồi bể bạt: Dễ làm giàu, kiểm soát mầm bệnh, vệ sinh bể nhanh gọn",
    "Xưởng Bể Bạt Trọng Trung nhận may ép nhiệt công nghiệp theo mọi kích thước yêu cầu, giao hàng tận nhà toàn quốc",
    "Tại sao bà con nên chọn bể bạt 5 zem thay vì hồ xi măng: Chi phí rẻ, dễ tháo dỡ di dời, không lo rạn nứt",
]

# =============================================================================
# PRODUCT CATALOG CONSTANTS (Từ bảng tính chuẩn của xưởng)
# Quy cách: Dài x Rộng x Cao (m) - Diện tích m2 bạt
# =============================================================================
BE_BAT_PRODUCTS = [
    # Nhóm Cao 0.5m (Thích hợp ươm giống, nuôi ốc nhồi, trùn quế)
    {"dimensions": "1x1x0.5", "length": 1.0, "width": 1.0, "height": 0.5, "m2": 4, "desc": "Bể vuông 1m2 mini, ươm ốc nhồi, cá bột, nuôi trùn quế"},
    {"dimensions": "1.5x1x0.5", "length": 1.5, "width": 1.0, "height": 0.5, "m2": 5, "desc": "Bể ươm giống gọn nhẹ, dễ di dời trong sân nhỏ"},
    {"dimensions": "2x1x0.5", "length": 2.0, "width": 1.0, "height": 0.5, "m2": 6, "desc": "Bể nuôi lươn giống, ốc bươu con, cá kiểng"},
    {"dimensions": "2x2x0.5", "length": 2.0, "width": 2.0, "height": 0.5, "m2": 9, "desc": "Bể vuông 4m2 mặt nước nuôi lươn không bùn hoặc ốc nhồi"},
    {"dimensions": "3x2x0.5", "length": 3.0, "width": 2.0, "height": 0.5, "m2": 12, "desc": "Bể chữ nhật 6m2, năng suất cao, kiểm soát nước cực dễ"},
    {"dimensions": "4x2x0.5", "length": 4.0, "width": 2.0, "height": 0.5, "m2": 15, "desc": "Bể nuôi thương phẩm cỡ vừa, xả đáy sạch sẽ"},
    {"dimensions": "4x3x0.5", "length": 4.0, "width": 3.0, "height": 0.5, "m2": 20, "desc": "Bể nuôi ốc nhồi đẻ trứng và nuôi thương phẩm diện tích lớn"},

    # Nhóm Cao 0.7m (Phổ thông nuôi lươn không bùn, ếch, cá chạch)
    {"dimensions": "2x1x0.7", "length": 2.0, "width": 1.0, "height": 0.7, "m2": 9, "desc": "Bể bạt cao 70cm nuôi lươn không bùn, cá trê"},
    {"dimensions": "2x2x0.7", "length": 2.0, "width": 2.0, "height": 0.7, "m2": 13, "desc": "Bể vuông 2x2m cao 70cm, thành cao chống lươn bò ra ngoài"},
    {"dimensions": "3x2x0.7", "length": 3.0, "width": 2.0, "height": 0.7, "m2": 16, "desc": "Kích thước vàng cho mô hình nuôi lươn không bùn quy mô hộ gia đình"},
    {"dimensions": "4x2x0.7", "length": 4.0, "width": 2.0, "height": 0.7, "m2": 20, "desc": "Bể 8m2 mặt nước, nuôi 2.000 - 3.000 con lươn thương phẩm"},
    {"dimensions": "5x2x0.7", "length": 5.0, "width": 2.0, "height": 0.7, "m2": 23, "desc": "Bể dài 5m chuyên nghiệp, tối ưu chi phí khung kẽm"},

    # Nhóm Cao 1.0m (Chuyên nuôi cá lóc, cá chạch lấu, cá trê, làm bể bơi mini, chứa nước)
    {"dimensions": "2x1x1", "length": 2.0, "width": 1.0, "height": 1.0, "m2": 12, "desc": "Bể chứa nước tưới tiêu hoặc nuôi cá nước sâu"},
    {"dimensions": "2x2x1", "length": 2.0, "width": 2.0, "height": 1.0, "m2": 16, "desc": "Bể vuông dung tích 4m3, nuôi cá trê, cá lóc mau lớn"},
    {"dimensions": "3x2x1", "length": 3.0, "width": 2.0, "height": 1.0, "m2": 20, "desc": "Bể nuôi thủy sản nước sâu 6m3, thành bạt chống rách"},
    {"dimensions": "4x2x1", "length": 4.0, "width": 2.0, "height": 1.0, "m2": 24, "desc": "Bể 8m3 nước, nuôi cá chạch lấu, cá tai tượng"},
    {"dimensions": "5x2x1", "length": 5.0, "width": 2.0, "height": 1.0, "m2": 28, "desc": "Bể 10m3 nước, cực kỳ bền chắc với khung ống kẽm"},
    {"dimensions": "4x3x1", "length": 4.0, "width": 3.0, "height": 1.0, "m2": 30, "desc": "Bể bạt làm bể bơi mini cho bé hoặc nuôi cá thâm canh"},
    {"dimensions": "5x3x1", "length": 5.0, "width": 3.0, "height": 1.0, "m2": 35, "desc": "Dung tích 15m3, giải pháp thay thế hoàn toàn hồ xi măng"},
    {"dimensions": "6x3x1", "length": 6.0, "width": 3.0, "height": 1.0, "m2": 40, "desc": "Bể lớn 18m3, tiết kiệm hơn 20 triệu so với xây hồ xi măng"},
    {"dimensions": "5x4x1", "length": 5.0, "width": 4.0, "height": 1.0, "m2": 42, "desc": "Bể bạt cỡ đại 20m3 nước cho trang trại nuôi cá chuyên nghiệp"},
    {"dimensions": "6x4x1", "length": 6.0, "width": 4.0, "height": 1.0, "m2": 48, "desc": "Bể đại 24m3 nước, bền 3-5 năm ngoài trời"}
]

# =============================================================================
# VIDEO & TIKTOK RENDERING SPECS
# =============================================================================
DEFAULT_ASPECT_RATIO = "9:16"
TARGET_RESOLUTION_WIDTH = 1080
TARGET_RESOLUTION_HEIGHT = 1920
TARGET_FPS = 30

DEFAULT_FLOW_DURATION = 40  # Chuẩn 40s theo yêu cầu "Flow đi ngủ"
MIN_SLICE_DURATION = 4.0
MAX_SLICE_DURATION = 7.0
HORIZONTAL_FLIP_CHANCE = 0.35

DEFAULT_VOICE_MALE = "vi-VN-NamMinhNeural"
DEFAULT_VOICE_FEMALE = "vi-VN-HoaiMyNeural"
WORDS_PER_SECOND = 3.6  # Tối ưu cho video ngắn TikTok: đọc nhanh, sôi nổi, cuốn hút
DEFAULT_TTS_SPEED = 1.35  # Tốc độ đọc 1.35x (tăng 35% tốc độ, giữ nguyên cao độ giọng)
