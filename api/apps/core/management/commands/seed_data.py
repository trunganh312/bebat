from django.core.management.base import BaseCommand
from apps.core.models import BrandProfile, DynamicConstant
from apps.products.models import Product, ProductCategory
from apps.publishing.models import SocialAccount, SocialPlatform
from apps.videos.models import VideoScript
from apps.core.constants import (
    BRAND_NAME,
    BRAND_FULL_NAME,
    BRAND_SLOGAN,
    BRAND_CTA,
    DEFAULT_THICKNESS,
    THICKNESS_DESC,
    HOTLINE_PHONES,
    ORDER_CONTACT_TEXT,
    DEFAULT_HASHTAGS,
    BE_BAT_PRODUCTS,
    DEFAULT_COMPETITOR_CHANNEL,
    SEO_TITLES_BOSS
)

# 1. DỮ LIỆU SEED TRỤ CỘT NỘI DUNG CHO BỂ BẠT TRỌNG TRUNG
BEBAT_PILLARS_SEED = [
    {
        "key": "seo_boss",
        "icon": "🎯",
        "title": "🎯 1. Tiêu Đề Chuẩn SEO (May Sẵn Đóng Khoen, Tặng Van Xả)",
        "desc": "Bộ từ khóa tìm kiếm có nhu cầu cao: Nuôi cá, ốc, ếch, lươn đủ size, may sẵn đóng khoen, tặng kèm van xả đáy tiện lợi.",
        "topics": SEO_TITLES_BOSS
    },
    {
        "key": "myth_busting",
        "icon": "🔥",
        "title": "🔥 2. Hook Giật Tít & Phá Vỡ Định Kiến (Myth Busting)",
        "desc": "Đập tan định kiến hồ xi măng tốt hơn, vạch trần chi phí ngầm, kích thích tò mò tột độ.",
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
    {
        "key": "pain_points",
        "icon": "⚡",
        "title": "⚡ 3. Đánh Trúng Nỗi Đau Người Nuôi (Pain Points)",
        "desc": "Nước ao nóng, hồ xi măng nứt xì phèn lươn nấm bệnh, thay nước mệt mỏi.",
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
    {
        "key": "roi_economics",
        "icon": "💰",
        "title": "💰 4. Bài Toán Kinh Tế & Thu Hồi Vốn (ROI & Cost)",
        "desc": "So sánh chi phí, vốn ít lời nhanh, tận dụng đất trống sau nhà thu tiền triệu.",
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
    {
        "key": "tech_hacks",
        "icon": "🛠️",
        "title": "🛠️ 5. Bí Quyết Kỹ Thuật & Mẹo Nhà Nghề (Tips & Hacks)",
        "desc": "Chỉnh rốn xả đáy, tạo giá thể lươn, thuần nước, cân bằng nhiệt độ mùa hè.",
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
    {
        "key": "durability",
        "icon": "🛡️",
        "title": "🛡️ 6. Độ Bền Thực Tế & Chất Lượng Bạt 5 Zem",
        "desc": "Bạt PVC 5 zem 2 lớp dẻo dai, chống thấm tuyệt đối, chịu nắng mưa tốt 3-5 năm ngoài trời (thực tế).",
        "topics": [
            "Kiểm tra độ dẻo dai và lực đàn hồi của bạt PVC 2 lớp 5 zem xanh bộ đội: Chịu sức căng nước cực tốt!",
            "Bạt PVC 5 zem tráng nhựa chống tia cực tím UV: Bỏ ngoài trời nắng mưa suốt 3-5 năm vẫn bền bỉ chống thấm tốt!",
            "Khung sắt ống kẽm phi 27 kết hợp bạt PVC Trọng Trung: Chịu tải hàng chục tấn nước an toàn tuyệt đối!",
            "Phân biệt bạt PVC 5 zem nguyên sinh của Trọng Trung và các loại bạt nhựa tái chế trôi nổi giá rẻ!",
            "Hướng dẫn bảo quản bể bạt bền bỉ: Tránh để gần cành cây gai nhọn hay đinh ốc và cách bảo dưỡng dùng 3-5 năm!",
            "Tại sao bạt phải dày đúng 5 zem (0.5mm)? Đừng ham bạt mỏng 3 zem giá rẻ vài tháng là rò nước!",
        ]
    },
    {
        "key": "farming_models",
        "icon": "🌾",
        "title": "🌾 7. Mô Hình Nuôi Lươn, Ốc, Cá Thực Chiến",
        "desc": "Mật độ nuôi, thay nước nhàn tênh, phòng bệnh xuất huyết, thịt vàng óng bán giá cao.",
        "topics": [
            "Mô hình nuôi lươn không bùn bể bạt Trọng Trung: Mật độ 300 con/m2, lươn ăn khỏe lớn nhanh như thổi!",
            "Nuôi ốc bươu đen trong bể bạt PVC: Vốn ít, thức ăn tận dụng rau củ cỏ quanh vườn!",
            "Nuôi cá trê lai mật độ siêu dày trong bể bạt tròn: 3 tháng xuất bán lứa đầu tiên thu tiền triệu!",
            "Nuôi cá chạch quế trong bể bạt di động: Dễ quản lý dịch bệnh, đầu ra bao tiêu giá cao!",
            "Lịch cho lươn ăn và thay nước chuẩn khoa học giúp lươn tăng trọng gấp đôi sau 3 tháng!",
        ]
    },
    {
        "key": "diy_setup",
        "icon": "🏠",
        "title": "🏠 8. Hướng Dẫn Tự Lắp Đặt Tại Nhà (DIY Setup)",
        "desc": "Tự dựng bể tròn/chữ nhật trong 30 phút, đặt nền cát chống chuột, lắp mặt bích rốn xả.",
        "topics": [
            "Tự tay dựng xong một chiếc bể bạt tròn khung sắt mạ kẽm tại nhà chỉ trong 30 phút một mình!",
            "Nên chọn bể bạt hình tròn hay hình chữ nhật? Kích thước nào tối ưu nhất cho diện tích vườn nhà bạn?",
            "Cách đặt nền cát hoặc lót bạt cũ trước khi dựng bể để chống chuột cắn và đá nhọn làm rách đáy!",
            "Hướng dẫn khoét lỗ và gắn mặt bích rốn xả đáy chống rò rỉ nước 100% cực kỳ đơn giản!",
            "Có thể tháo gỡ và gấp gọn bể bạt chuyển sang khu đất khác trong bao lâu? Xem video thực tế này!",
        ]
    },
    {
        "key": "qa_guarantee",
        "icon": "🤝",
        "title": "🤝 9. Giải Đáp Thắc Mắc & Cam Kết Xưởng (Guarantee)",
        "desc": "Bảo hành 5 năm, may ép kích thước theo yêu cầu, giao tận nơi, quà tặng rốn xả.",
        "topics": [
            "Bể bạt để ngoài trời nắng gắt nước có bị nóng làm chết cá không? Giải đáp thắc mắc của bà con!",
            "Đất nhà tôi dốc hoặc không bằng phẳng thì có lắp đặt được bể bạt PVC không? Cách xử lý mặt bằng!",
            "Bạt PVC 5 zem xưởng Trọng Trung bảo hành bao nhiêu năm? Chính sách bảo hành và hỗ trợ kỹ thuật trọn đời!",
            "Xưởng nhận may gia công bể bạt theo kích thước yêu cầu của khách hàng: Giao hàng tận nhà toàn quốc!",
            "Mua bể bạt hôm nay được tặng ngay trọn bộ rốn xả đáy và keo dán bạt chuyên dụng tận tay!",
        ]
    }
]

# 2. DỮ LIỆU SEED TRỤ CỘT NỘI DUNG CHO THỜI TRANG BELLA TREND
BELLA_PILLARS_SEED = [
    {
        "key": "style_hacks",
        "icon": "👗",
        "title": "👗 1. Phối Đồ Hack Dáng & Tôn Da (Style Hacks)",
        "desc": "Mẹo phối đồ che bụng mỡ, bắp tay to, hack chân dài 1m1 cực đỉnh cho phái đẹp.",
        "topics": [
            "Bí quyết phối đồ hack chiều cao cho nàng nấm lùn dưới 1m55: Chân dài miên man ngay lập tức!",
            "Cách chọn form quần tôn eo giấu bụng mỡ thần thánh mà các shop thời trang giấu nhẹm!",
            "3 quy tắc phối màu quần áo đơn giản giúp da sáng bật 2 tông không cần filter!",
            "Nàng bắp tay to vai thô tuyệt đối tránh 2 kiểu áo này nếu không muốn già đi 5 tuổi!",
            "Mặc sao cho sang? Cách phối outfit tối giản nhưng toát lên thần thái sang chảnh tiểu thư!",
        ]
    },
    {
        "key": "myth_busting",
        "icon": "🔥",
        "title": "🔥 2. Lỗi Mặc Đồ Khiến Nàng Già Đi (Myth Busting)",
        "desc": "Vạch trần những sai lầm phối đồ thường gặp khiến cơ thể mất cân đối.",
        "topics": [
            "Đừng bao giờ mặc quần ống rộng theo cách này nếu bạn không muốn trông như đang bơi trong quần!",
            "Sai lầm tai hại khi chọn áo sơ mi công sở làm chị em trông già chát và cứng nhắc!",
            "Có phải cứ đồ đắt tiền là mặc đẹp? Sự thật về form dáng chuẩn xưởng may cao cấp!",
            "Tại sao cùng một chiếc váy người khác mặc sang mà mình mặc lại xuề xòa? Xem ngay lý do!",
        ]
    },
    {
        "key": "pain_points",
        "icon": "⚡",
        "title": "⚡ 3. Đánh Trúng Nỗi Đau Vóc Dáng (Pain Points)",
        "desc": "Bụng mỡ sau sinh, lưng ngắn chân to, đồ giặt máy nhăn nhúm bạc màu.",
        "topics": [
            "Mẹ bỉm sau sinh tự ti bụng mỡ không dám mặc đồ ôm? Xem ngay chiếc đầm giấu bụng này!",
            "Nỗi ám ảnh đồ mua trên mạng vải mỏng tanh, giặt máy một lần là xù lông bai dão?",
            "Sáng nào cũng đứng trước tủ đồ cả tiếng mà than thở không có gì để mặc đi làm?",
            "Người gầy trơ xương mặc gì để trông đầy đặn và có sức sống hơn?",
        ]
    },
    {
        "key": "fabric_test",
        "icon": "🛡️",
        "title": "🛡️ 4. Test Chất Vải & Giặt Máy Thực Tế",
        "desc": "Thử thách vò vải, giặt máy không nhăn, thấm hút mồ hôi, đường may tỉ mỉ.",
        "topics": [
            "Thử thách vò nhàu cực mạnh chất vải này xem có nhăn không: Kết quả khiến bạn bất ngờ!",
            "Bỏ vào máy giặt quay thử 30 phút: Chất vải có bị co rút hay xù lông như đồ chợ không?",
            "Soi cận cảnh từng đường kim mũi chỉ chuẩn may kỹ của xưởng: Khác biệt hoàn toàn hàng gia công rẻ tiền!",
            "Test khả năng thấm hút mồ hôi và thoáng khí trong ngày hè oi bức 38 độ!",
        ]
    },
    {
        "key": "ootd_usecases",
        "icon": "🌟",
        "title": "🌟 5. OOTD: 1 Chiếc Áo Biến Hóa 4 Phong Cách",
        "desc": "Ứng dụng đa năng: Từ đi làm công sở, đi cafe cuối tuần đến dự tiệc tối.",
        "topics": [
            "Chỉ 1 chiếc sơ mi trắng: Biến hóa 4 phong cách từ công sở thanh lịch đến dạo phố cuối tuần!",
            "Gợi ý 5 set đồ đi làm cho cả tuần không trùng lặp, thanh lịch chuẩn gu sếp khen!",
            "Outfit đi chơi cuối tuần cực xinh xắn: Chụp hình góc nào cũng ăn ảnh triệu tim!",
            "Cách mix áo blazer với quần jean trẻ trung năng động không hề bị dừ!",
        ]
    },
    {
        "key": "roi_cost",
        "icon": "💰",
        "title": "💰 6. Mua Giá Tận Xưởng (Tiết Kiệm 50%)",
        "desc": "Trực tiếp từ xưởng may không qua trung gian, chất lượng ngang store giá 1/2.",
        "topics": [
            "Tại sao bạn phải trả tiền triệu ở trung tâm thương mại khi xưởng may trực tiếp bán giá chỉ 1/3?",
            "Bóc giá chi phí sản xuất 1 chiếc váy thiết kế: Mua tận xưởng hời đến mức nào?",
            "Combo 3 áo mặc cả tuần giá siêu sốc: Ưu đãi độc quyền chỉ có trên giỏ hàng video này!",
        ]
    },
    {
        "key": "guarantee",
        "icon": "🤝",
        "title": "🤝 7. Cam Kết Đổi Trả & Hỗ Trợ Size Tận Nhà",
        "desc": "Mặc không vừa đổi size miễn phí, kiểm tra ưng ý mới thanh toán.",
        "topics": [
            "Mua quần áo online sợ không vừa size? Xưởng hỗ trợ đổi size tận nhà hoàn toàn miễn phí!",
            "Nhận hàng mở ra kiểm tra chất vải, thử form chuẩn đẹp rồi mới trả tiền!",
            "Chính sách bảo hành đường may trọn đời: Xưởng tự tin cam kết chất lượng tuyệt đối!",
        ]
    }
]

# 3. DỮ LIỆU SEED TRỤ CỘT NỘI DUNG CHO GIA DỤNG NHẬT MINH
NHATMINH_PILLARS_SEED = [
    {
        "key": "smart_hacks",
        "icon": "🍳",
        "title": "🍳 1. Mẹo Nhà Bếp Thông Minh Tiết Kiệm 50% Thời Gian",
        "desc": "Giải phóng sức lao động, nấu nướng và dọn dẹp nhàn tênh chỉ trong nháy mắt.",
        "topics": [
            "Mẹo làm sạch xoong chảo cháy khét chỉ trong 60 giây không cần tốn sức cọ rửa!",
            "Cách sắp xếp gian bếp chật hẹp ngăn nắp gọn gàng như khách sạn 5 sao!",
            "Món đồ gia dụng thông minh giúp chị em nấu bữa cơm gia đình chỉ mất đúng 15 phút!",
            "Bí quyết bảo quản rau củ tươi ngon cả tháng trong tủ lạnh không lo úng hỏng!",
        ]
    },
    {
        "key": "pain_points",
        "icon": "⚡",
        "title": "⚡ 2. Nỗi Đau Dọn Dẹp: Dầu Mỡ & Ẩm Mốc",
        "desc": "Mùi hôi cống rãnh, dầu mỡ bám bẩn dính tay, đồ đạc bừa bộn khắp nhà.",
        "topics": [
            "Cứ mỗi lần nấu ăn xong là bếp ngập dầu mỡ lau mãi không sạch? Giải pháp cứu cánh đây!",
            "Nhà tắm ẩm mốc, đường ron ố vàng bốc mùi khó chịu? Đánh bay vết bẩn trong 1 nốt nhạc!",
            "Đồ đạc bừa bộn khắp phòng tìm mãi không thấy? Chiếc kệ thông minh giải quyết triệt để!",
        ]
    },
    {
        "key": "durability_test",
        "icon": "🛡️",
        "title": "🛡️ 3. Thử Thách Độ Bền: Chịu Lực & Chịu Nhiệt",
        "desc": "Test dẫm lên không vỡ, chịu nhiệt độ cao, chất liệu inox 304 chống rỉ sét.",
        "topics": [
            "Thử thách cho người 80kg dẫm trực tiếp lên sản phẩm: Liệu có bị gãy nứt không?",
            "Test khả năng chịu nhiệt đun sôi 100 độ C: Chất liệu an toàn tuyệt đối cho sức khỏe!",
            "Phân biệt inox 304 cao cấp không bao giờ rỉ sét và inox pha tạp chất trôi nổi!",
        ]
    },
    {
        "key": "smart_vs_trad",
        "icon": "🔥",
        "title": "🔥 4. Đồ Thông Minh vs Đồ Cũ: Khác Nhau Một Trời Một Vực",
        "desc": "So sánh trực quan hiệu quả, tốc độ và sự tiện lợi vượt trội.",
        "topics": [
            "So sánh dùng máy xay cầm tay mini và cối xay truyền thống: Tiện lợi gấp 10 lần!",
            "Tại sao bạn nên vứt ngay chiếc chổi cũ để đổi sang cây lau nhà tự vắt thông minh này?",
            "Sự thật về các món đồ gia dụng hot trend: Món nào đáng tiền mua, món nào phí tiền?",
        ]
    },
    {
        "key": "diy_setup",
        "icon": "📦",
        "title": "📦 5. Mở Hộp & Lắp Đặt Tại Nhà Dưới 2 Phút",
        "desc": "Ai cũng tự lắp được không cần khoan đục tường, dán dính siêu chắc.",
        "topics": [
            "Tự tay lắp ráp chiếc kệ thông minh này chỉ trong 2 phút một mình không cần ốc vít!",
            "Hướng dẫn dán keo siêu dính chịu lực 30kg không cần khoan tường làm hỏng gạch!",
            "Đập hộp nguyên seal sản phẩm hot nhất tuần qua: Bên trong có đúng như quảng cáo?",
        ]
    },
    {
        "key": "guarantee",
        "icon": "🤝",
        "title": "🤝 6. Cam Kết Chính Hãng & 1 Đổi 1 Trong 30 Ngày",
        "desc": "Bảo hành uy tín, lỗi kỹ thuật đổi mới ngay không vòng vo.",
        "topics": [
            "Chính sách bảo hành 12 tháng, 1 đổi 1 trong 30 ngày nếu phát hiện lỗi từ nhà sản xuất!",
            "Khách nhận hàng được mở hộp kiểm tra thử máy chạy êm rồi mới thanh toán!",
        ]
    }
]


class Command(BaseCommand):
    help = "Nạp đầy đủ dữ liệu gốc Bể Bạt Trọng Trung (Brand Profile, 26 Quy cách bể bạt, MXH, Cấu hình) và các mẫu Shop đa ngành hàng kèm Trụ Cột Động."

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS("🚀 Đang bắt đầu seed dữ liệu Bể Bạt Trọng Trung & Đa Ngành Hàng..."))

        # 1. SEED BRAND PROFILES (HỒ SƠ THƯƠNG HIỆU & TRỤ CỘT NỘI DUNG ĐỘNG)
        self.stdout.write("1. Đang nạp Hồ Sơ Thương Hiệu & Cấu Hình Trụ Cột Động (Brand Profiles)...")

        # Profile 1: Bể Bạt Trọng Trung (HỒ SƠ GỐC CỦA SẾP - MẶC ĐỊNH ACTIVE)
        bebat_profile, _ = BrandProfile.objects.update_or_create(
            name="Bể Bạt Trọng Trung",
            defaults={
                "niche": "Nông nghiệp & Thủy sản",
                "slogan": BRAND_SLOGAN,
                "hotline": "0353.106.446 - 0977.348.396",
                "address": "Tổng kho Bể Bạt Trọng Trung - Giao hàng toàn quốc tận nhà bà con",
                "website_or_shop_url": "",
                "tiktok_shop_url": "",
                "shopee_shop_url": "",
                "main_products": (
                    "Bể bạt PVC nguyên sinh 2 lớp xanh cam và xanh bộ đội độ dày 5 zem (0.5mm), "
                    "khung thép mạ kẽm chống rỉ, tặng kèm van rốn xả đáy tiện lợi gom phân lươn ốc sạch 100%."
                ),
                "usp_highlights": (
                    "Bạt PVC 5 zem (0.5mm) siêu dẻo dai độ bền 3-5 năm ngoài trời, "
                    "ép nhiệt cao tần không rò rỉ nước, dập khoen nhôm chống rỉ, "
                    "giá tận xưởng bảo hành uy tín đổi mới nếu lỗi sản xuất."
                ),
                "target_audience": "Bà con nông dân nuôi lươn không bùn, nuôi ốc nhồi, cá chạch, cá trê, cá koi, làm bể bơi gia đình cho bé",
                "tone_of_voice": BrandProfile.ToneChoice.MOC_MAC,
                "custom_prompt_instructions": (
                    "Khẳng định đúng độ dày bạt PVC xanh bộ đội 5 zem (0.5mm), độ bền thực tế 3-5 năm ngoài trời. "
                    "Luôn nhấn mạnh quà tặng van rốn xả đáy tiện lợi gom sạch cặn bẩn trong 1 phút, không mất công chà rửa. "
                    "Tuyệt đối không nói quá 8-10 năm."
                ),
                "default_cta": BRAND_CTA,
                "hook_style": BrandProfile.HookStyleChoice.BLACK_YELLOW,
                "default_voice": "vi-VN-NamMinhNeural",
                "voice_speed": 1.15,
                "voice_pitch": "+0Hz",
                "default_hashtags": DEFAULT_HASHTAGS,
                "default_product_id": "SP_BEBAT_5ZEM",
                "default_product_title": "Bể bạt tròn PVC 5 zem Trọng Trung tặng kèm van xả đáy",
                "default_product_url": "",
                "is_active": True,
                "is_default_template": True
            }
        )
        bebat_profile.content_pillars = BEBAT_PILLARS_SEED
        bebat_profile.save(update_fields=["content_pillars"])
        self.stdout.write(f"  ✅ Đã cập nhật Hồ Sơ: '{bebat_profile.name}' ({len(BEBAT_PILLARS_SEED)} Trụ cột nội dung cấu hình sẵn)")

        # Profile 2: Thời Trang Bella Trend (Mẫu Ngành Thời Trang)
        bella_profile, _ = BrandProfile.objects.update_or_create(
            name="Thời Trang Bella Trend",
            defaults={
                "niche": "Thời trang nữ & Váy đầm",
                "slogan": "Tôn vinh vóc dáng phái đẹp, đón đầu xu hướng",
                "hotline": "0988.123.456",
                "address": "Kho thời trang Bella - Hà Nội & TP.HCM",
                "main_products": "Váy hoa nhí dáng xòe, áo thun cotton 100% form rộng unisex, quần ống suông tôn eo hack dáng.",
                "usp_highlights": "Chất vải mềm mịn mát mẻ không xù lông, đường may tỉ mỉ, kiểm tra hàng trước khi thanh toán, đổi size 7 ngày miễn phí.",
                "target_audience": "Nữ 18-35 tuổi, sinh viên và dân công sở",
                "tone_of_voice": BrandProfile.ToneChoice.TIKTOK_TREND,
                "custom_prompt_instructions": "Luôn xưng hô 'em - các nàng', nhấn mạnh form dáng hack eo, cấm dùng từ 'rẻ' mà dùng 'giá xưởng ưu đãi'.",
                "default_cta": "Bấm ngay vào giỏ hàng góc trái màn hình săn deal hời hôm nay nhé các nàng ơi!",
                "hook_style": BrandProfile.HookStyleChoice.BLACK_YELLOW,
                "default_voice": "vi-VN-HoaiMyNeural",
                "voice_speed": 1.15,
                "voice_pitch": "+0Hz",
                "default_hashtags": "#thoitrangnu #vayxinh #outfit #aothun #shopeevideo",
                "default_product_id": "SP_THOITRANG_01",
                "default_product_title": "Váy hoa nhí dáng dài tôn eo mùa hè",
                "is_active": False,
                "is_default_template": True
            }
        )
        bella_profile.content_pillars = BELLA_PILLARS_SEED
        bella_profile.save(update_fields=["content_pillars"])
        self.stdout.write(f"  ✅ Đã cập nhật Hồ Sơ: '{bella_profile.name}' ({len(BELLA_PILLARS_SEED)} Trụ cột nội dung cấu hình sẵn)")

        # Profile 3: Tổng Kho Gia Dụng Nhật Minh (Mẫu Ngành Gia Dụng)
        nhapminh_profile, _ = BrandProfile.objects.update_or_create(
            name="Tổng Kho Gia Dụng Nhật Minh",
            defaults={
                "niche": "Đồ gia dụng thông minh & Tiện ích",
                "slogan": "Tiện ích cho mọi gia đình, nâng tầm cuộc sống",
                "hotline": "0912.888.999",
                "address": "Tổng kho phân phối thiết bị gia dụng toàn quốc",
                "main_products": "Nồi chiên không dầu 9L lòng gốm, máy ép chậm kiệt bã 98%, cây lau nhà tự vắt xoay 360 độ.",
                "usp_highlights": "Công nghệ tiết kiệm điện, chống dính siêu bền, bảo hành chính hãng 12 tháng 1 đổi 1 tận nhà.",
                "target_audience": "Các mẹ nội trợ, gia đình trẻ, người thích nấu ăn",
                "tone_of_voice": BrandProfile.ToneChoice.CHUYEN_GIA,
                "default_cta": "Các bác bấm ngay vào giỏ hàng góc dưới để nhận ưu đãi giảm 40% kèm miễn phí ship tận nhà nhé!",
                "hook_style": BrandProfile.HookStyleChoice.RED_WHITE,
                "default_voice": "vi-VN-NamMinhNeural",
                "voice_speed": 1.05,
                "voice_pitch": "+0Hz",
                "default_hashtags": "#giadungthongminh #meovatcuocsong #noichienkhongdau #shopeevideo",
                "default_product_id": "SP_GIADUNG_01",
                "default_product_title": "Nồi chiên không dầu điện tử 9 lít",
                "is_active": False,
                "is_default_template": True
            }
        )
        nhapminh_profile.content_pillars = NHATMINH_PILLARS_SEED
        nhapminh_profile.save(update_fields=["content_pillars"])
        self.stdout.write(f"  ✅ Đã cập nhật Hồ Sơ: '{nhapminh_profile.name}' ({len(NHATMINH_PILLARS_SEED)} Trụ cột nội dung cấu hình sẵn)")

        # 2. SEED SẢN PHẨM RIÊNG THEO TỪNG SHOP (PRODUCT CATALOG)
        self.stdout.write("\n2. Đang nạp danh mục Sản phẩm chuẩn theo từng Shop...")
        # 2.1. 26 Quy cách Bể Bạt Trọng Trung
        p_count = 0
        for p in BE_BAT_PRODUCTS:
            code = f"BT-{p['dimensions'].replace('.', '_')}"
            vol = round(p["length"] * p["width"] * p["height"], 2)
            name = f"Bể Bạt {p['dimensions']}m ({p['m2']}m2) - {BRAND_NAME}"
            is_rect = p["length"] != p["width"]

            Product.objects.update_or_create(
                code=code,
                defaults={
                    "profile": bebat_profile,
                    "name": name,
                    "category": ProductCategory.BE_CHU_NHAT if is_rect else ProductCategory.BE_TRON,
                    "thickness": DEFAULT_THICKNESS,
                    "dimensions": f"{p['dimensions']} (Dài {p['length']}m x Rộng {p['width']}m x Cao {p['height']}m)",
                    "volume_m3": vol,
                    "price": 0,
                    "description": f"{p['desc']}. Bạt PVC 2 lớp chống thấm, chống rách, độ bền ngoài trời 3-5 năm của xưởng {BRAND_NAME}.",
                    "is_available": True
                }
            )
            p_count += 1
        self.stdout.write(f"  ✅ Đã đồng bộ {p_count} sản phẩm bể bạt cho shop '{bebat_profile.name}'.")

        # 2.2. Sản phẩm mẫu cho Thời Trang Bella Trend
        fashion_prods = [
            ("SP_THOITRANG_01", "Váy hoa nhí dáng dài tôn eo mùa hè Bella", "Váy xòe vintage cổ vuông tôn xương quai xanh, chất voan tơ mềm mát 2 lớp không lộ nội y.", 249000),
            ("SP_THOITRANG_02", "Áo thun cotton 100% form rộng Unisex Bella", "Chất cotton 250gsm dày dặn, co giãn 4 chiều, giặt máy không bai dão không xù lông.", 149000),
            ("SP_THOITRANG_03", "Quần ống suông hack dáng cạp cao Bella", "Chất tuyết mưa cao cấp đứng form, cạp cao giấu bụng mỡ, dài 100cm cực kỳ tôn dáng.", 189000),
        ]
        for f_code, f_name, f_desc, f_price in fashion_prods:
            Product.objects.update_or_create(
                code=f_code,
                defaults={
                    "profile": bella_profile,
                    "name": f_name,
                    "category": ProductCategory.KHAC,
                    "thickness": "Vải voan tơ / cotton cao cấp",
                    "dimensions": "Size S - M - L - XL",
                    "volume_m3": 0,
                    "price": f_price,
                    "description": f_desc,
                    "is_available": True
                }
            )
        self.stdout.write(f"  ✅ Đã đồng bộ {len(fashion_prods)} sản phẩm cho shop '{bella_profile.name}'.")

        # 2.3. Sản phẩm mẫu cho Gia Dụng Nhật Minh
        home_prods = [
            ("SP_GIADUNG_01", "Nồi chiên không dầu điện tử 9 lít lòng gốm Nhật Minh", "Dung tích siêu lớn 9L nướng nguyên con gà 3kg, lòng nồi phủ men gốm chống dính Ceramic cao cấp.", 890000),
            ("SP_GIADUNG_02", "Máy ép chậm trái cây kiệt bã 98% Nhật Minh", "Công nghệ ép chậm 45 vòng/phút giữ trọn 98% vitamin, trục ép xoắn ốc tháo lắp vệ sinh trong 30 giây.", 650000),
            ("SP_GIADUNG_03", "Bộ cây lau nhà tự vắt xoay 360 độ kèm thùng vắt", "Vắt cực khô kiệt nước chỉ với 3 lần kéo đẩy, đầu lau gập phẳng lau sạch mọi ngóc ngách gầm giường tủ.", 220000),
        ]
        for h_code, h_name, h_desc, h_price in home_prods:
            Product.objects.update_or_create(
                code=h_code,
                defaults={
                    "profile": nhapminh_profile,
                    "name": h_name,
                    "category": ProductCategory.KHAC,
                    "thickness": "Inox 304 & Nhựa ABS nguyên sinh",
                    "dimensions": "Tiêu chuẩn gia đình",
                    "volume_m3": 0,
                    "price": h_price,
                    "description": h_desc,
                    "is_available": True
                }
            )
        self.stdout.write(f"  ✅ Đã đồng bộ {len(home_prods)} sản phẩm cho shop '{nhapminh_profile.name}'.")

        # 3. SEED KỊCH BẢN MẪU (VIDEOSCRIPT) RIÊNG BIỆT CHO TỪNG SHOP
        self.stdout.write("\n3. Đang nạp Kịch bản mẫu (VideoScript) riêng cho từng Shop...")
        scripts_seed_data = [
            # Bebat
            (
                bebat_profile,
                "Bể bạt PVC 5 zem xanh bộ đội may sẵn đóng khoen kèm van xả đáy",
                40,
                105,
                "Bà con nuôi lươn nuôi ốc đừng dại mà xây hồ xi măng tốn kém hàng chục triệu! "
                "Bể bạt PVC nguyên sinh 5 zem của xưởng Bể Bạt Trọng Trung độ bền 3-5 năm ngoài trời, "
                "đã may sẵn dập khoen nhôm chống rỉ chỉ việc căng lên là xài. "
                "Đặc biệt xưởng tặng kèm van rốn xả đáy tiện lợi, mở nắp 1 phút là cặn bẩn trôi sạch bóng không mất công chà rửa. "
                "Bà con nhấp ngay vào giỏ hàng bên dưới để chọn kích thước và nhận ưu đãi tận xưởng nhé!"
            ),
            (
                bebat_profile,
                "Nuôi lươn không bùn bằng bể bạt: Vốn 5 triệu thu lời bao nhiêu?",
                40,
                100,
                "Nhiều bà con hỏi em khởi nghiệp nuôi lươn không bùn bằng bể bạt thì vốn bao nhiêu là đủ? "
                "Xin thưa chỉ với 5 triệu đồng, bà con làm được 2 bể bạt tròn 5 zem Trọng Trung, "
                "thả được 1.000 con giống lươn. Sau 4 tháng trừ tiền thức ăn và con giống, "
                "bà con bỏ túi gọn gàng 15 đến 20 triệu tiền lãi! "
                "Bể bạt mềm mại không làm trầy da lươn, lại có van xả đáy tự gom phân. "
                "Bà con bấm ngay vào giỏ hàng để xưởng gửi tận nhà bà con nhé!"
            ),
            # Bella Trend
            (
                bella_profile,
                "Váy hoa nhí tôn eo giấu bụng mỡ cực đỉnh cho nàng công sở",
                35,
                92,
                "Nàng nào bụng dưới hơi tròn mà vẫn mê mặc váy hoa nhí thì xem ngay em đầm này nhé! "
                "Thiết kế chiết eo cao qua rốn kết hợp tùng xòe che trọn 100% mỡ bụng và bắp đùi to. "
                "Chất voan tơ mềm mịn 2 lớp đi lại bồng bềnh mà cực kỳ mát mẻ, giặt máy thoải mái không lo nhăn. "
                "Hôm nay xưởng Bella trợ giá đặc biệt chỉ còn hơn 200 cành, nhận hàng kiểm tra ưng ý mới trả tiền. "
                "Các nàng bấm ngay vào giỏ hàng săn liền tay nha!"
            ),
            (
                bella_profile,
                "Thử thách vò nhàu cực mạnh chất vải áo thun cotton 100% Bella",
                30,
                80,
                "Hôm nay em sẽ test thử thách độ xịn của áo thun cotton 250gsm nhà Bella cho các nàng xem! "
                "Vò thật mạnh tay rồi thả ra: form áo đàn hồi về vị trí cũ ngay lập tức, không hề nhăn nhúm! "
                "Bỏ vào máy giặt quay 30 phút vải vẫn mềm mịn, không bai dão cổ áo như hàng chợ rẻ tiền. "
                "Combo 2 áo mặc cả tuần giá hời tận xưởng. Bấm ngay giỏ hàng góc trái săn deal nha!"
            ),
            # Gia Dung Nhat Minh
            (
                nhapminh_profile,
                "Mẹo chiên gà giòn rụm không cần 1 giọt dầu bằng nồi chiên 9L",
                35,
                95,
                "Các mẹ muốn ăn đồ chiên rán giòn tan mà sợ dầu mỡ tăng cân thì sắm ngay em nồi chiên điện tử 9L này nhé! "
                "Dung tích cực khủng nướng nguyên con gà 3kg không cần chặt nhỏ. "
                "Công nghệ nhiệt đối lưu 360 độ ép sạch 85% mỡ thừa ra ngoài, da gà vàng óng giòn rụm thịt bên trong mềm mọng. "
                "Lòng nồi tráng men gốm rửa nhàn tênh dưới vòi nước. "
                "Bảo hành chính hãng 12 tháng 1 đổi 1. Các bác ấn ngay vào giỏ hàng để chốt đơn giá ưu đãi hôm nay nhé!"
            ),
            (
                nhapminh_profile,
                "Cây lau nhà tự vắt xoay 360 độ: Giải phóng đôi tay mẹ nội trợ",
                30,
                82,
                "Cứ mỗi lần lau nhà là phải cúi gập lưng vắt giẻ ướt sũng tay bẩn thỉu? "
                "Đổi ngay sang cây lau nhà tự vắt thông minh của Tổng kho Nhật Minh! "
                "Chỉ cần đẩy nhẹ 3 lần là giẻ lau khô kiệt nước, bàn lau xoay 360 độ luồn sâu gầm giường gầm ghế sạch bóng. "
                "Độ bền bảo đảm dùng 3 năm không hỏng. Bấm ngay giỏ hàng để nhận giá xưởng chỉ hơn 100 cành các bác nhé!"
            )
        ]

        for prof, top, dur, words, content in scripts_seed_data:
            VideoScript.objects.update_or_create(
                profile=prof,
                topic=top,
                defaults={
                    "target_duration": dur,
                    "target_words": words,
                    "content": content,
                    "model_used": "gemini-3.6-flash",
                    "is_approved": True
                }
            )
        self.stdout.write(f"  ✅ Đã nạp {len(scripts_seed_data)} kịch bản mẫu phân bổ chuẩn cho từng Shop.")

        # 4. SEED DYNAMIC CONSTANTS (HẰNG SỐ ĐỘNG)
        self.stdout.write("\n4. Đang đồng bộ Hằng Số Cấu Hình (Dynamic Constants)...")
        constants_data = [
            ("BRAND_NAME", BRAND_NAME, DynamicConstant.ConstantGroup.BRAND, DynamicConstant.DataType.STRING, "Tên thương hiệu xưởng"),
            ("BRAND_FULL_NAME", BRAND_FULL_NAME, DynamicConstant.ConstantGroup.BRAND, DynamicConstant.DataType.STRING, "Tên đầy đủ của xưởng"),
            ("BRAND_SLOGAN", BRAND_SLOGAN, DynamicConstant.ConstantGroup.BRAND, DynamicConstant.DataType.STRING, "Slogan thương hiệu"),
            ("BRAND_CTA", BRAND_CTA, DynamicConstant.ConstantGroup.BRAND, DynamicConstant.DataType.STRING, "Lời kêu gọi hành động (CTA)"),
            ("DEFAULT_THICKNESS", DEFAULT_THICKNESS, DynamicConstant.ConstantGroup.TECH, DynamicConstant.DataType.STRING, "Độ dày bạt chuẩn"),
            ("ORDER_CONTACT_TEXT", ORDER_CONTACT_TEXT, DynamicConstant.ConstantGroup.BRAND, DynamicConstant.DataType.STRING, "Số điện thoại hotline đặt hàng"),
            ("DEFAULT_HASHTAGS", DEFAULT_HASHTAGS, DynamicConstant.ConstantGroup.VIDEO, DynamicConstant.DataType.STRING, "Bộ Hashtags chuẩn SEO TikTok"),
            ("DEFAULT_COMPETITOR_CHANNEL", DEFAULT_COMPETITOR_CHANNEL, DynamicConstant.ConstantGroup.CRAWL, DynamicConstant.DataType.STRING, "Kênh đối thủ mẫu để cào video"),
        ]

        for key, val, grp, dtype, desc in constants_data:
            DynamicConstant.objects.update_or_create(
                key=key,
                defaults={
                    "value": val,
                    "group": grp,
                    "data_type": dtype,
                    "description": desc,
                    "is_active": True
                }
            )
        self.stdout.write("  ✅ Đã nạp đầy đủ các hằng số cấu hình hệ thống.")

        # 5. SEED TÀI KHOẢN MẠNG XÃ HỘI (SOCIAL ACCOUNTS)
        self.stdout.write("\n5. Đang nạp cấu hình 4 kênh Mạng Xã Hội...")
        platforms_map = [
            (SocialPlatform.TIKTOK, "Kênh TikTok Shop Bể Bạt", "@bebat.trongtrung", "SP_BEBAT_5ZEM", "Bể bạt PVC 5 zem Trọng Trung"),
            (SocialPlatform.SHOPEE, "Shopee Video Bể Bạt Trọng Trung", "bebat_trongtrung_official", "SP_BEBAT_5ZEM", "Bể bạt PVC 5 zem Trọng Trung"),
            (SocialPlatform.FACEBOOK, "Fanpage Xưởng Bể Bạt 5 Zem", "fb_page_bebat_5zem", "SP_BEBAT_5ZEM", "Bể bạt PVC 5 zem Trọng Trung"),
            (SocialPlatform.YOUTUBE, "YouTube Shorts Bể Bạt Thủy Sản", "UC_bebat_trongtrung_shorts", "SP_BEBAT_5ZEM", "Bể bạt PVC 5 zem Trọng Trung"),
        ]

        for plat, name, acc_id, prod_id, prod_title in platforms_map:
            SocialAccount.objects.update_or_create(
                platform=plat,
                defaults={
                    "name": name,
                    "account_id": acc_id,
                    "default_product_id": prod_id,
                    "default_product_title": prod_title,
                    "is_active": True,
                    "is_verified": True,
                    "auto_publish_enabled": True
                }
            )
        self.stdout.write("  ✅ Đã nạp sẵn 4 kênh kết nối: TikTok Shop, Shopee Video, FB Reels, YT Shorts.")

        self.stdout.write(self.style.SUCCESS("\n🎉 TOÀN BỘ DỮ LIỆU ĐA NGÀNH HÀNG & TRỤ CỘT NỘI DUNG ĐÃ ĐƯỢC SEED ĐẦY ĐỦ 100%!"))

        # 3. SEED DYNAMIC CONSTANTS (HẰNG SỐ ĐỘNG)
        self.stdout.write("\n3. Đang đồng bộ Hằng Số Cấu Hình (Dynamic Constants)...")
        constants_data = [
            ("BRAND_NAME", BRAND_NAME, DynamicConstant.ConstantGroup.BRAND, DynamicConstant.DataType.STRING, "Tên thương hiệu xưởng"),
            ("BRAND_FULL_NAME", BRAND_FULL_NAME, DynamicConstant.ConstantGroup.BRAND, DynamicConstant.DataType.STRING, "Tên đầy đủ của xưởng"),
            ("BRAND_SLOGAN", BRAND_SLOGAN, DynamicConstant.ConstantGroup.BRAND, DynamicConstant.DataType.STRING, "Slogan thương hiệu"),
            ("BRAND_CTA", BRAND_CTA, DynamicConstant.ConstantGroup.BRAND, DynamicConstant.DataType.STRING, "Lời kêu gọi hành động (CTA)"),
            ("DEFAULT_THICKNESS", DEFAULT_THICKNESS, DynamicConstant.ConstantGroup.TECH, DynamicConstant.DataType.STRING, "Độ dày bạt chuẩn"),
            ("ORDER_CONTACT_TEXT", ORDER_CONTACT_TEXT, DynamicConstant.ConstantGroup.BRAND, DynamicConstant.DataType.STRING, "Số điện thoại hotline đặt hàng"),
            ("DEFAULT_HASHTAGS", DEFAULT_HASHTAGS, DynamicConstant.ConstantGroup.VIDEO, DynamicConstant.DataType.STRING, "Bộ Hashtags chuẩn SEO TikTok"),
            ("DEFAULT_COMPETITOR_CHANNEL", DEFAULT_COMPETITOR_CHANNEL, DynamicConstant.ConstantGroup.CRAWL, DynamicConstant.DataType.STRING, "Kênh đối thủ mẫu để cào video"),
        ]

        for key, val, grp, dtype, desc in constants_data:
            DynamicConstant.objects.update_or_create(
                key=key,
                defaults={
                    "value": val,
                    "group": grp,
                    "data_type": dtype,
                    "description": desc,
                    "is_active": True
                }
            )
        self.stdout.write("  ✅ Đã nạp đầy đủ các hằng số cấu hình hệ thống.")

        # 4. SEED TÀI KHOẢN MẠNG XÃ HỘI (SOCIAL ACCOUNTS)
        self.stdout.write("\n4. Đang nạp cấu hình 4 kênh Mạng Xã Hội...")
        platforms_map = [
            (SocialPlatform.TIKTOK, "Kênh TikTok Shop Bể Bạt", "@bebat.trongtrung", "SP_BEBAT_5ZEM", "Bể bạt PVC 5 zem Trọng Trung"),
            (SocialPlatform.SHOPEE, "Shopee Video Bể Bạt Trọng Trung", "bebat_trongtrung_official", "SP_BEBAT_5ZEM", "Bể bạt PVC 5 zem Trọng Trung"),
            (SocialPlatform.FACEBOOK, "Fanpage Xưởng Bể Bạt 5 Zem", "fb_page_bebat_5zem", "SP_BEBAT_5ZEM", "Bể bạt PVC 5 zem Trọng Trung"),
            (SocialPlatform.YOUTUBE, "YouTube Shorts Bể Bạt Thủy Sản", "UC_bebat_trongtrung_shorts", "SP_BEBAT_5ZEM", "Bể bạt PVC 5 zem Trọng Trung"),
        ]

        for plat, name, acc_id, prod_id, prod_title in platforms_map:
            SocialAccount.objects.update_or_create(
                platform=plat,
                defaults={
                    "name": name,
                    "account_id": acc_id,
                    "default_product_id": prod_id,
                    "default_product_title": prod_title,
                    "is_active": True,
                    "is_verified": True,
                    "auto_publish_enabled": True
                }
            )
        self.stdout.write("  ✅ Đã nạp sẵn 4 kênh kết nối: TikTok Shop, Shopee Video, FB Reels, YT Shorts.")

        self.stdout.write(self.style.SUCCESS("\n🎉 TOÀN BỘ DỮ LIỆU BỂ BẠT TRỌNG TRUNG ĐÃ ĐƯỢC SEED ĐẦY ĐỦ 100%!"))
