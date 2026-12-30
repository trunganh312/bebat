import uuid
from django.db import models

class TimeStampedModel(models.Model):
    """Abstract model cung cấp các trường thời gian chuẩn hóa."""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Thời gian tạo")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Cập nhật lần cuối")

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    """Abstract model sử dụng UUID làm khóa chính an toàn."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class DynamicConstant(TimeStampedModel):
    """
    Hằng số động (Dynamic Constants) có thể cấu hình trực tiếp trên Django Admin.
    Giúp quản trị viên thay đổi Thương hiệu, Độ dày bạt, API keys, Slogan, CTA mà không cần chạm vào code.
    """
    class ConstantGroup(models.TextChoices):
        BRAND = "BRAND", "1. Thương Hiệu & Định Vị"
        TECH = "TECH", "2. Thông Số Kỹ Thuật Bạt"
        API = "API", "3. Cấu Hình API Keys (Gemini, Pexels, v.v.)"
        VIDEO = "VIDEO", "4. Cấu Hình Video, Lồng Tiếng & Flow"
        CRAWL = "CRAWL", "5. Cấu Hình Crawl & Nguồn Video"

    class DataType(models.TextChoices):
        STRING = "STRING", "Chuỗi ký tự (Text)"
        INTEGER = "INTEGER", "Số nguyên (Integer)"
        BOOLEAN = "BOOLEAN", "Đúng / Sai (Boolean)"
        JSON = "JSON", "JSON / Danh sách mảng"

    key = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Mã hằng số (Key)",
        help_text="Tên biến hằng số (VD: BRAND_NAME, DEFAULT_THICKNESS, GEMINI_API_KEY...)"
    )
    value = models.TextField(verbose_name="Giá trị (Value)", help_text="Giá trị của hằng số")
    group = models.CharField(
        max_length=20,
        choices=ConstantGroup.choices,
        default=ConstantGroup.BRAND,
        verbose_name="Nhóm cấu hình"
    )
    data_type = models.CharField(
        max_length=20,
        choices=DataType.choices,
        default=DataType.STRING,
        verbose_name="Kiểu dữ liệu"
    )
    description = models.CharField(max_length=255, blank=True, verbose_name="Mô tả công dụng")
    is_active = models.BooleanField(default=True, verbose_name="Đang kích hoạt")

    class Meta:
        verbose_name = "Hằng số cấu hình (Dynamic Constant)"
        verbose_name_plural = "Cấu hình Hằng số Động (Dynamic Constants)"
        ordering = ["group", "key"]

    def __str__(self):
        val = (self.value[:35] + "...") if len(self.value) > 35 else self.value
        return f"[{self.get_group_display()}] {self.key} = {val}"

    def get_typed_value(self):
        """Trả về giá trị theo đúng kiểu dữ liệu."""
        if self.data_type == self.DataType.INTEGER:
            try:
                return int(self.value)
            except ValueError:
                return 0
        elif self.data_type == self.DataType.BOOLEAN:
            return self.value.lower() in ("true", "1", "yes", "on")
        elif self.data_type == self.DataType.JSON:
            import json
            try:
                return json.loads(self.value)
            except Exception:
                return self.value
        return self.value


def get_dynamic_constant(key: str, default=None):
    """
    Lấy giá trị hằng số động từ Database. Nếu không có hoặc lỗi thì lấy giá trị default từ constants.py.
    """
    try:
        const = DynamicConstant.objects.filter(key=key, is_active=True).first()
        if const:
            return const.get_typed_value()
    except Exception:
        pass
    return default


def set_dynamic_constant(key: str, value, group=DynamicConstant.ConstantGroup.API, description: str = ""):
    """
    Lưu hoặc cập nhật giá trị hằng số động vào Database SQLite.
    """
    try:
        const, _ = DynamicConstant.objects.get_or_create(
            key=key,
            defaults={"group": group, "description": description or f"Cấu hình {key}"}
        )
        const.value = str(value)
        if description:
            const.description = description
        const.is_active = True
        const.save()
        return const
    except Exception as e:
        print(f"⚠️ Lỗi set_dynamic_constant({key}): {e}")
        return None


class BrandProfile(TimeStampedModel, UUIDModel):
    """
    Hồ Sơ Thương Hiệu & Ngành Hàng Đa Năng (Universal Brand & Niche Profile).
    Cho phép người dùng tự do CUSTOM 100% để biến phần mềm thành công cụ làm video
    cho bất kỳ ngành hàng nào: Thời trang, Gia dụng, Mỹ phẩm, Ăn vặt, Bể bạt, Cơ khí...
    """
    class ToneChoice(models.TextChoices):
        MOC_MAC = "MOC_MAC", "🌾 Mộc mạc đời thường, chân chất"
        TIKTOK_TREND = "TIKTOK_TREND", "🔥 Trẻ trung, năng động, bắt trend TikTok"
        CHUYEN_GIA = "CHUYEN_GIA", "🎓 Chuyên gia phân tích, uy tín kỹ thuật"
        CHOT_DON = "CHOT_DON", "⚡ Bán hàng khuyến mãi, chốt đơn gấp gáp"
        TAM_SU = "TAM_SU", "☕ Tâm sự nhẹ nhàng, chia sẻ kinh nghiệm thực tế"
        CUSTOM = "CUSTOM", "✏️ Tùy chỉnh tự do (Theo lời dặn riêng)"

    class HookStyleChoice(models.TextChoices):
        BLACK_YELLOW = "BLACK_YELLOW", "Nền đen chữ vàng viền đen (CapCut Hot)"
        RED_WHITE = "RED_WHITE", "Nền đỏ chữ trắng (Cảnh báo & Khuyến mãi)"
        NEON_CYAN = "NEON_CYAN", "Neon Cyan công nghệ hiện đại"
        EMERALD = "EMERALD", "Xanh ngọc lục bảo uy tín nông nghiệp"

    # 1. Thông tin thương hiệu & Ngành hàng
    name = models.CharField(max_length=150, verbose_name="Tên thương hiệu / Shop", default="Bể Bạt Trọng Trung")
    niche = models.CharField(max_length=100, verbose_name="Ngành hàng", default="Nông nghiệp & Thủy sản", help_text="VD: Thời trang nữ, Đồ gia dụng, Mỹ phẩm...")
    slogan = models.CharField(max_length=255, blank=True, verbose_name="Slogan / Khẩu hiệu", default="Chuyên sản xuất bể bạt nuôi thủy sản độ bền cao")
    hotline = models.CharField(max_length=50, blank=True, verbose_name="Hotline / Zalo tư vấn", default="0353106446")
    address = models.CharField(max_length=255, blank=True, verbose_name="Địa chỉ kho / xưởng", default="Giao hàng toàn quốc")
    website_or_shop_url = models.URLField(max_length=500, blank=True, null=True, verbose_name="Link Website / Fanpage khác")
    tiktok_shop_url = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        default="",
        verbose_name="Link TikTok Shop",
        help_text="Gắn tự động vào caption Facebook Reels & YouTube Shorts."
    )
    shopee_shop_url = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        default="",
        verbose_name="Link Shopee Shop",
        help_text="Gắn tự động vào caption Facebook Reels & YouTube Shorts."
    )

    # 2. Thông tin sản phẩm & Lợi thế cạnh tranh (USP) cho AI
    main_products = models.TextField(
        verbose_name="Sản phẩm kinh doanh chủ lực",
        default="Bể bạt PVC xanh cam và xanh bộ đội độ dày 5 zem (0.5mm), tặng kèm van xả đáy tiện lợi.",
        help_text="Mô tả các mặt hàng sếp bán để AI hiểu sâu về sản phẩm."
    )
    usp_highlights = models.TextField(
        verbose_name="Điểm mạnh khác biệt (USP)",
        default="Độ bền 3-5 năm ngoài trời, bảo hành chống rò rỉ nước, giá tận xưởng không qua trung gian.",
        help_text="Chất liệu, độ bền, chính sách bảo hành, cam kết đổi trả..."
    )
    target_audience = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Khách hàng mục tiêu",
        default="Bà con nông dân nuôi lươn, nuôi ốc, nuôi cá, làm bể bơi cho bé",
        help_text="VD: Mẹ bỉm sữa, dân công sở 18-35 tuổi, người làm vườn..."
    )

    # 3. Tùy biến kịch bản AI & Giọng điệu
    tone_of_voice = models.CharField(
        max_length=30,
        choices=ToneChoice.choices,
        default=ToneChoice.MOC_MAC,
        verbose_name="Phong cách kịch bản AI"
    )
    custom_prompt_instructions = models.TextField(
        blank=True,
        verbose_name="Lời dặn dò riêng cho AI (Custom Prompt)",
        help_text="Lời dặn riêng để AI luôn tuân theo (VD: luôn xưng hô 'em - các chị đẹp', cấm dùng từ 'rẻ')."
    )
    system_prompt = models.TextField(
        blank=True,
        default="",
        verbose_name="System Prompt cho AI",
        help_text="Toàn quyền cấu hình System Prompt chuyên sâu để AI đọc và tuân thủ 100% khi sinh kịch bản/nội dung. Nếu để trống, hệ thống sẽ tự động tổng hợp từ thông tin shop."
    )
    default_cta = models.CharField(
        max_length=255,
        verbose_name="Lời kêu gọi hành động (CTA) cuối video",
        default="Bà con bấm ngay vào giỏ hàng góc dưới video để đặt mua trực tiếp từ xưởng nhé!"
    )

    # 4. Tùy biến Hook CapCut (0-4s đầu)
    hook_style = models.CharField(
        max_length=30,
        choices=HookStyleChoice.choices,
        default=HookStyleChoice.BLACK_YELLOW,
        verbose_name="Kiểu chữ Hook CapCut"
    )

    # 5. Tùy biến Giọng đọc Thuyết Minh (TTS)
    default_voice = models.CharField(
        max_length=60,
        default="vi-VN-NamMinhNeural",
        verbose_name="Giọng đọc AI mặc định",
        help_text="vi-VN-NamMinhNeural (Nam miền Bắc), vi-VN-HoaiMyNeural (Nữ miền Bắc), google-tts/vi..."
    )
    voice_speed = models.FloatField(
        default=1.05,
        verbose_name="Tốc độ giọng đọc",
        help_text="1.0 = bình thường, 1.1x = hơi nhanh, 1.25x = nhanh bắt trend"
    )
    voice_pitch = models.CharField(
        max_length=20,
        default="+0Hz",
        verbose_name="Cao độ giọng đọc"
    )

    # 6. Tùy biến Đăng kênh & Giỏ hàng
    default_hashtags = models.CharField(
        max_length=500,
        default="#bebatpvc #luoibattrongtrung #bebatnuoithuysan #videohangdoisong",
        verbose_name="Hashtags chung (Thương hiệu & Ngành hàng)",
        help_text="Bộ hashtag dùng chung cho mọi kênh (gắn vào cả TikTok, Shopee, Facebook Reels, YouTube Shorts)"
    )
    hashtags_common = models.CharField(
        max_length=500,
        blank=True,
        default="",
        verbose_name="Hashtags chung bổ sung",
        help_text="Tùy chọn: Nhập thêm hashtag chung nếu muốn tách biệt."
    )
    hashtags_tiktok = models.CharField(
        max_length=255,
        default="#tiktokshop #xuhuong",
        blank=True,
        verbose_name="Hashtags riêng TikTok Shop",
        help_text="Chỉ gắn riêng cho video đăng TikTok Shop"
    )
    hashtags_shopee = models.CharField(
        max_length=255,
        default="#shopeevideo #shopeecheck",
        blank=True,
        verbose_name="Hashtags riêng Shopee Video",
        help_text="Chỉ gắn riêng cho video đăng Shopee Video"
    )
    hashtags_facebook = models.CharField(
        max_length=255,
        default="#facebookreels #reelsvn",
        blank=True,
        verbose_name="Hashtags riêng Facebook Reels",
        help_text="Chỉ gắn riêng cho video đăng Facebook Reels (tuyệt đối không dính YouTube)"
    )
    hashtags_youtube = models.CharField(
        max_length=255,
        default="#shorts #youtubeshorts",
        blank=True,
        verbose_name="Hashtags riêng YouTube Shorts",
        help_text="Chỉ gắn riêng cho video đăng YouTube Shorts (tuyệt đối không dính Reels)"
    )
    cover_style = models.JSONField(
        default=dict, blank=True,
        verbose_name="Kiểu ảnh bìa tùy chỉnh",
        help_text="Mẫu, màu, dải chân, vị trí hook... của ảnh bìa. Rỗng = dùng mẫu mặc định."
    )
    cover_brand_color = models.CharField(
        max_length=9, blank=True, default="#FFE600",
        verbose_name="Màu thương hiệu của ảnh bìa",
        help_text="Màu viền/dải chân/chữ hook trên ảnh bìa, giữ cố định để trang cá nhân TikTok đồng bộ"
    )
    cover_cta_text = models.CharField(
        max_length=40, blank=True, default="BẤM GIỎ HÀNG NHẬN ƯU ĐÃI",
        verbose_name="Câu kêu gọi ở dải chân ảnh bìa"
    )
    posting_slots = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Khung giờ đăng bài của Shop",
        help_text='Danh sách giờ đăng mỗi ngày, ví dụ ["01:00","02:00","19:00","20:00"]. Mỗi khung nhận 1 video/ngày.'
    )
    default_product_id = models.CharField(
        max_length=100,
        blank=True,
        default="1729384756",
        verbose_name="ID Sản Phẩm TikTok Shop (Product ID E2E)"
    )
    default_product_title = models.CharField(
        max_length=255,
        blank=True,
        default="Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung",
        verbose_name="Tên SP hiển thị trên giỏ hàng TikTok"
    )
    default_shopee_product_id = models.CharField(
        max_length=100,
        blank=True,
        default="2481920394",
        verbose_name="ID Sản Phẩm Shopee (Item ID E2E)"
    )
    default_shopee_product_title = models.CharField(
        max_length=255,
        blank=True,
        default="Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung",
        verbose_name="Tên SP hiển thị trên Shopee Video"
    )
    default_product_url = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="Link sản phẩm giỏ hàng Shopee / TikTok Shop"
    )

    # 7. Trụ cột nội dung (Content Pillars) & Kịch bản mẫu cấu hình riêng cho từng Shop
    content_pillars = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Danh sách Trụ cột nội dung của Shop",
        help_text="Danh sách các trụ cột góc nhìn kèm danh sách kịch bản mẫu do người dùng toàn quyền cấu hình hoặc AI tự sinh."
    )

    # Trạng thái
    is_active = models.BooleanField(default=True, verbose_name="Đang kích hoạt sử dụng")
    is_default_template = models.BooleanField(default=False, verbose_name="Hồ sơ mẫu")

    class Meta:
        verbose_name = "Hồ sơ Thương hiệu & Ngành hàng"
        verbose_name_plural = "Hồ sơ Thương hiệu & Ngành hàng (Brand Profiles)"
        ordering = ["-is_active", "-updated_at"]

    def __str__(self):
        active_badge = " [ĐANG CHỌN]" if self.is_active else ""
        return f"{self.name} ({self.niche}){active_badge}"

    def get_effective_system_prompt(self) -> str:
        """
        Trả về System Prompt hiệu lực cho AI:
        - Nếu chủ shop đã nhập system_prompt riêng -> dùng nguyên văn 100%.
        - Nếu để trống -> tự động tổng hợp từ toàn bộ hồ sơ shop thành System Prompt chuẩn mực.
        """
        if self.system_prompt and self.system_prompt.strip():
            return self.system_prompt.strip()

        tone_label = self.get_tone_of_voice_display()
        custom_note = f"\n- Lời dặn dò bắt buộc từ chủ shop: {self.custom_prompt_instructions}" if self.custom_prompt_instructions else ""

        return f"""Bạn là Giám đốc Sáng tạo & Chuyên gia sản xuất video ngắn TikTok Shop / Shopee Video / Reels triệu view cho thương hiệu: "{self.name}".

THÔNG TIN THƯƠNG HIỆU & HỒ SƠ SHOP:
- Tên shop: {self.name}
- Ngành hàng: {self.niche}
- Slogan: {self.slogan or 'Chất lượng hàng đầu, phục vụ tận tâm'}
- Sản phẩm chủ lực: {self.main_products}
- Điểm mạnh khác biệt (USP) & Cam kết: {self.usp_highlights}
- Khách hàng mục tiêu: {self.target_audience or 'Người tiêu dùng thông thái'}
- Phong cách / Tone giọng: {tone_label}
- Lời kêu gọi hành động (CTA) kết video: {self.default_cta}{custom_note}

QUY TẮC BẮT BUỘC KHI SÁNG TÁC KỊCH BẢN:
1. LUÔN BÁM SÁT HỒ SƠ: Tuyệt đối không bịa đặt các tính năng hoặc cam kết vượt ngoài USP và sản phẩm của shop.
2. NGUYÊN TẮC 3 GIÂY ĐẦU: Cấm mở đầu bằng câu sáo rỗng ("Có phải bạn đang...", "Bạn có biết...", "Hôm nay mình sẽ..."). Luôn mở đầu bằng câu chuyện đời thường, cảm xúc thật hoặc đánh trúng nhu cầu.
3. KHÔNG NHẮC LIÊN HỆ NGOÀI: Tuyệt đối không nhắc số điện thoại, Zalo hay link ngoài trong lời đọc thoại để tránh bị quét vi phạm chính sách TikTok Shop.
4. NGÔN TỪ TỰ NHIÊN: Văn phong nói trôi chảy, nhịp nhàng, chia câu rõ ràng, không dùng các ký tự lạ hoặc ngoặc vuông chú thích cảnh quay.""".strip()

    def get_effective_content_pillars(self) -> list:
        """
        Lấy danh sách Trụ cột nội dung của Shop:
        - Nếu người dùng đã cấu hình content_pillars -> trả về nguyên bản.
        - Nếu rỗng -> lấy template ban đầu theo ngành hàng và tự động cập nhật vào shop.
        """
        if self.content_pillars and isinstance(self.content_pillars, list) and len(self.content_pillars) > 0:
            return self.content_pillars

        try:
            from apps.videos.content_engine import get_initial_template_pillars
            initial = get_initial_template_pillars(self)
            self.content_pillars = initial
            self.save(update_fields=["content_pillars", "updated_at"])
            return initial
        except Exception:
            return []

    def activate(self):
        """Đặt profile này làm active và hủy active của các profile khác."""
        BrandProfile.objects.exclude(id=self.id).update(is_active=False)
        self.is_active = True
        self.save(update_fields=["is_active", "updated_at"])


def get_active_profile():
    """
    Lấy hồ sơ thương hiệu đang được kích hoạt hiện tại.
    Nếu chưa có hồ sơ nào trong DB, tự động tạo hồ sơ mặc định ban đầu.
    """
    profile = BrandProfile.objects.filter(is_active=True).first()
    if not profile:
        profile = BrandProfile.objects.first()
        if profile:
            profile.activate()
        else:
            profile = BrandProfile.objects.create(
                name="Bể Bạt Trọng Trung",
                niche="Nông nghiệp & Thủy sản",
                slogan="Chuyên sản xuất bể bạt nuôi thủy sản độ bền cao",
                hotline="0353106446",
                main_products="Bể bạt PVC xanh cam và xanh bộ đội độ dày 5 zem (0.5mm), van xả đáy tiện lợi.",
                usp_highlights="Độ bền 3-5 năm ngoài trời, ép nhiệt chống rò rỉ, giá tại xưởng, nhận hàng kiểm tra thoải mái.",
                target_audience="Bà con nông dân nuôi lươn, nuôi ốc, cá cảnh, bể bơi cho bé",
                tone_of_voice=BrandProfile.ToneChoice.MOC_MAC,
                default_cta="Bà con nhấp ngay vào giỏ hàng góc dưới video để chọn kích thước và đặt mua trực tiếp từ xưởng nhé!",
                default_hashtags="#bebatpvc #luoibattrongtrung #bebatnuoithuysan",
                is_active=True,
                is_default_template=True
            )
    return profile


def get_request_profile(request=None):
    """
    Xác định Môi Trường / Shop hiện tại từ request để cô lập dữ liệu 100%:
    1. Ưu tiên Header 'X-Workspace-Id' hoặc 'HTTP_X_WORKSPACE_ID'
    2. Fallback sang query param ?profile_id=... hoặc ?workspace_id=...
    3. Fallback sang get_active_profile()
    """
    if request:
        try:
            workspace_id = None
            if hasattr(request, "headers"):
                workspace_id = request.headers.get("X-Workspace-Id")
            if not workspace_id and hasattr(request, "META"):
                workspace_id = request.META.get("HTTP_X_WORKSPACE_ID")
            if not workspace_id and hasattr(request, "query_params"):
                workspace_id = request.query_params.get("profile_id") or request.query_params.get("workspace_id")
            if not workspace_id and hasattr(request, "GET"):
                workspace_id = request.GET.get("profile_id") or request.GET.get("workspace_id")

            if workspace_id:
                profile = BrandProfile.objects.filter(id=workspace_id).first()
                if profile:
                    return profile
        except Exception:
            pass
    return get_active_profile()

