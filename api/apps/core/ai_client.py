"""
Module điều phối gọi AI tập trung cho Bebat Platform.
Hỗ trợ cả 9Router (OpenAI-compatible) và Google Gemini SDK với cơ chế fallback thông minh.
"""

import os
import sys
import re
import time
import threading
import requests
from django.conf import settings

# Đảm bảo PATH luôn chứa binary ffmpeg/ffprobe từ venv hoặc project
venv_bin = os.path.dirname(sys.executable)
if venv_bin and venv_bin not in os.environ.get("PATH", ""):
    os.environ["PATH"] = venv_bin + os.pathsep + os.environ.get("PATH", "")


def get_ffmpeg_bin() -> str:
    """Tìm ffmpeg: cạnh Python/venv -> thư mục bin/ của dự án -> gói imageio-ffmpeg -> PATH hệ thống."""
    exe = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for folder in (os.path.dirname(sys.executable), os.path.join(root, "..", "bin"), os.path.join(root, "bin")):
        cand = os.path.abspath(os.path.join(folder, exe))
        if os.path.exists(cand):
            return cand
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    return "ffmpeg"


def get_ffprobe_bin() -> str:
    """Giữ lại cho tương thích: ffprobe không bắt buộc (get_duration dùng ffmpeg)."""
    exe = "ffprobe.exe" if os.name == "nt" else "ffprobe"
    cand = os.path.join(os.path.dirname(get_ffmpeg_bin()), exe)
    return cand if os.path.exists(cand) else "ffprobe"

# Bảng xếp hạng ưu tiên mặc định cho toàn bộ danh sách 20 model của 9Router
DEFAULT_MODEL_PRIORITY_POOL = [
    # Tier 1: Claude & GPT-OSS (Chất lượng tiếng Việt đỉnh nhất, phản hồi ổn định nhất)
    "ag/claude-sonnet-4-6",
    "ag/claude-opus-4-6-thinking",
    "ag/gpt-oss-120b-medium",

    # Tier 2: Gemini 3.8 & 3.7
    "ag/gemini-3.8-flash-high",
    "ag/gemini-3.8-flash-medium",
    "ag/gemini-3.8-flash-low",
    "ag/gemini-3.8-flash",
    "ag/gemini-3.7-flash-high",
    "ag/gemini-3.7-flash-medium",
    "ag/gemini-3.7-flash-low",

    # Tier 3: Gemini 3.6, 3.5, Pro & Agents
    "ag/gemini-3.6-flash-high",
    "ag/gemini-3.6-flash-medium",
    "ag/gemini-3.6-flash-low",
    "ag/gemini-3.5-flash-high",
    "ag/gemini-3.5-flash-low",
    "ag/gemini-3.5-flash-extra-low",
    "ag/gemini-3-flash",
    "ag/gemini-3-flash-agent",
    "ag/gemini-pro-agent",
    "ag/gemini-3.1-pro-low"
]


class ModelRotationManager:
    """
    Bộ điều phối xoay vòng Model cho 9Router (Circuit Breaker + Auto-Failover + Load Balancing):
    1. Đánh dấu Cooldown (tạm ngưng) khi model bị lỗi (429 hết quota, 500/502/503 hoặc timeout).
    2. Tự động xoay sang model kế tiếp trong pool khi model hiện tại bận hoặc hết hạn mức.
    3. Hỗ trợ 2 chế độ:
       - 'failover' (mặc định): Ưu tiên model chất lượng cao nhất, chỉ nhảy khi con trước lỗi.
       - 'round_robin': Xoay đều lượt gọi giữa các model khỏe mạnh để dàn mỏng quota.
    4. Tự động phục hồi model sau thời gian cooldown (300 giây).
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(ModelRotationManager, cls).__new__(cls)
                cls._instance._cooldown_map = {}  # { model_name: expire_timestamp }
                cls._instance._round_robin_idx = 0
                cls._instance.cooldown_duration = 300  # 5 phút cooldown
        return cls._instance

    def get_configured_pool(self) -> list:
        pool = getattr(settings, "ROUTER_MODEL_POOL", []) or []
        if not pool:
            pool = list(DEFAULT_MODEL_PRIORITY_POOL)

        # Đảm bảo model cấu hình ưu tiên ROUTER_MODEL luôn đứng đầu
        preferred = getattr(settings, "ROUTER_MODEL", "") or os.getenv("ROUTER_MODEL", "")
        if preferred and preferred in pool:
            pool = [preferred] + [m for m in pool if m != preferred]
        elif preferred:
            pool = [preferred] + pool
        return pool

    def get_candidate_models(self) -> list:
        now = time.time()
        pool = self.get_configured_pool()

        # Dọn dẹp cooldown đã hết hạn
        expired = [m for m, exp in self._cooldown_map.items() if exp <= now]
        for m in expired:
            del self._cooldown_map[m]

        healthy = [m for m in pool if m not in self._cooldown_map]

        # Nếu toàn bộ pool đều bị cooldown -> reset để thử lại
        if not healthy:
            print("⚠️ Toàn bộ model trong 9Router Pool đều đang Cooldown! Tự động reset cooldown...")
            self._cooldown_map.clear()
            healthy = list(pool)

        strategy = (getattr(settings, "ROUTER_ROTATION_STRATEGY", "") or os.getenv("ROUTER_ROTATION_STRATEGY", "failover")).lower()

        if strategy == "round_robin" and len(healthy) > 1:
            with self._lock:
                idx = self._round_robin_idx % len(healthy)
                self._round_robin_idx += 1
            ordered = healthy[idx:] + healthy[:idx]
            return ordered
        else:
            return healthy

    def mark_failure(self, model_name: str, error_reason: str):
        now = time.time()
        self._cooldown_map[model_name] = now + self.cooldown_duration
        print(f"🔄 [Model Rotator] Model '{model_name}' gặp sự cố ({error_reason})! Đã đưa vào Cooldown 5 phút. Tự động xoay sang model khác...")

    def mark_success(self, model_name: str):
        if model_name in self._cooldown_map:
            del self._cooldown_map[model_name]


# =============================================================================
# HỆ THỐNG GÓC TIẾP CẬN NỘI DUNG VẠN NĂNG (UNIVERSAL CREATIVE STORY ANGLES)
# Áp dụng xuất sắc cho mọi ngành hàng: Thời trang, Mỹ phẩm, Gia dụng, Nông nghiệp, F&B...
# =============================================================================
UNIVERSAL_STORY_ANGLES = [
    {
        "name": "Kể chuyện trải nghiệm thực tế & Cảm xúc người dùng",
        "instruction": "Kể câu chuyện chân thật: Từng đau đầu hoặc tốn kém vì các giải pháp cũ kém chất lượng, sau khi chuyển sang dùng sản phẩm này thì cuộc sống/công việc nhẹ gánh ra sao, hài lòng thế nào."
    },
    {
        "name": "So sánh đập tan định kiến & Phân biệt hàng dỏm",
        "instruction": "Đập tan nỗi lo hoặc quan niệm sai lầm phổ biến trên thị trường: Chỉ ra vì sao đa số hàng trôi nổi hay hỏng hóc/kém chất lượng, và sản phẩm của shop với chất liệu/công nghệ vượt trội giải quyết triệt để vấn đề ra sao."
    },
    {
        "name": "Mẹo thực chiến & Bí quyết chuyên gia",
        "instruction": "Đóng vai người có kinh nghiệm chia sẻ 1 mẹo đắt giá liên quan trực tiếp đến ngành hàng này: Cách chọn đồ đúng size/đúng loại, cách bảo quản hoặc cách sử dụng để phát huy tối đa hiệu quả."
    },
    {
        "name": "Tận mắt chứng kiến & Quy trình kiểm định chất lượng",
        "instruction": "Dẫn người xem quan sát tận mắt: Từng chi tiết hoàn thiện, chất liệu sờ tận tay, khâu đóng gói tỉ mỉ và cam kết chất lượng chuẩn xưởng, cho kiểm tra hàng thoải mái gửi tận tay khách hàng."
    },
    {
        "name": "Hỏi đáp trực diện & Giải tỏa băn khoăn lớn nhất",
        "instruction": "Trả lời thẳng thắn câu hỏi/nỗi sợ lớn nhất mà khách hàng hay lăn tăn trước khi mua: Có bền không? Có giống hình không? Đổi trả thế nào? Chính sách cam kết ra sao?"
    },
    {
        "name": "Cảnh báo sai lầm tốn tiền của khách hàng",
        "instruction": "Chỉ ra sai lầm phổ biến nhiều người hay mắc phải: Ham rẻ mua đồ kém chất lượng dùng vài hôm là vứt, chi bằng đầu tư đúng một lần vào sản phẩm chuẩn chỉ."
    },
    {
        "name": "Bài toán kinh tế & Giá trị vượt trội so với giá tiền",
        "instruction": "Phân tích cụ thể: Mua một lần dùng được bao lâu, tiết kiệm được bao nhiêu thời gian và tiền bạc so với các cách làm thủ công hoặc mua lẻ tẻ ngoài thị trường."
    }
]


def build_creative_video_prompt(
    topic: str,
    brand_name: str = "",
    niche: str = "",
    main_products: str = "",
    usp_highlights: str = "",
    target_audience: str = "",
    tone_of_voice: str = "",
    custom_instructions: str = "",
    cta: str = "",
    min_words: int = 80,
    max_words: int = 120,
    product_context: str = "",
    include_hook_title: bool = False
) -> str:
    """
    Tạo prompt động chuẩn TikTok triệu view linh hoạt 100% cho MỌI NGÀNH HÀNG (Universal AI Prompt).
    Tự động đọc thông số từ BrandProfile đang kích hoạt để sinh nội dung cực kỳ tự nhiên và thuyết phục.
    """
    import random
    from apps.core.models import get_active_profile

    profile = get_active_profile()
    b_name = brand_name or (profile.name if profile else "Cửa Hàng")
    b_niche = niche or (profile.niche if profile else "Sản phẩm đời sống")
    b_products = main_products or (profile.main_products if profile else "")
    b_usp = usp_highlights or (profile.usp_highlights if profile else "")
    b_audience = target_audience or (profile.target_audience if profile else "Khách hàng thông thái")
    b_cta = cta or (profile.default_cta if profile else "Bấm ngay vào giỏ hàng góc dưới video để săn ưu đãi nhé!")
    b_custom = custom_instructions or (profile.custom_prompt_instructions if profile else "")
    b_tone = tone_of_voice or (profile.get_tone_of_voice_display() if profile else "Chân thật, tự nhiên")

    angle = random.choice(UNIVERSAL_STORY_ANGLES)

    hook_format_instruction = ""
    if include_hook_title:
        hook_format_instruction = """- Dòng 1: TIÊU ĐỀ HOOK VIẾT HOA DƯỚI 7 TỪ (In lên banner đầu video).
- Dòng 2 trở đi: Lời đọc Voiceover liền mạch."""
    else:
        hook_format_instruction = "- Chỉ trả về DUY NHẤT một đoạn văn bản thuần túy của lời đọc voiceover (KHÔNG viết tiêu đề, KHÔNG để chú thích cảnh như [Cảnh 1], [Nhạc nền], KHÔNG dùng ngoặc đơn/ngoặc vuông)."

    custom_section = f"\nLỜI DẶN RIÊNG TỪ CHỦ SHOP (PHẢI TUÂN THỦ):\n{b_custom}\n" if b_custom else ""

    prompt = f"""Bạn là một chuyên gia sáng tạo nội dung video ngắn triệu view (Content Creator) cho thương hiệu: "{b_name}".
Ngành hàng: "{b_niche}".
Sản phẩm: "{b_products}".
Đặc tính nổi bật: "{b_usp}".
Khách hàng mục tiêu: "{b_audience}".
Giọng điệu: "{b_tone}".
{custom_section}
Chủ đề video này: "{topic}".
{product_context}

GÓC TIẾP CẬN NỘI DUNG:
- Hướng tiếp cận: {angle['name']}
- Gợi ý ý tưởng: {angle['instruction']}

NGUYÊN TẮC TỰ DO SÁNG TẠO NỘI DUNG (AI PHẢI TỰ DO BIẾN HÓA, TUYỆT ĐỐI KHÔNG DÙNG VĂN MẪU RẬP KHUÔN):
1. TỰ DO SÁNG TẠO 100%: Bạn có toàn quyền tự do sáng tạo câu chuyện, cách dẫn dắt, giọng điệu và tình huống dựa trên chủ đề. Hãy viết như một người thật đang quay video chia sẻ, tâm sự, review hoặc hướng dẫn thật tự nhiên.
2. TUYỆT ĐỐI KHÔNG RẬP KHUÔN HAY COPY VĂN MẪU: Thông tin sản phẩm và đặc tính ở trên chỉ là dữ liệu để bạn hiểu, CẤM copy nguyên văn các câu chữ kỹ thuật dài dòng vào lời thoại! Hãy dùng ngôn từ đời thường, linh hoạt của bạn.
3. MỞ ĐẦU CUỐN HÚT (3 GIÂY ĐẦU): Mở đầu bằng một câu nói ấn tượng, một câu hỏi tự nhiên, một câu cảm thán hoặc một góc nhìn bất ngờ. Cấm các câu sáo rỗng ("Có phải bạn đang...", "Bạn có biết...", "Hôm nay mình sẽ...").
4. KÊU GỌI HÀNH ĐỘNG (CTA) NGẮN GỌN & BIẾN TẤU LINH HOẠT: Kết video bằng 1 câu kêu gọi ngắn gọn, tự nhiên bám sát mạch câu chuyện (Ví dụ: "Bà con bấm vào giỏ hàng góc trái xem thử nhé!", "Chi tiết kích thước em để trong giỏ hàng bên dưới nha!", "Bác nào quan tâm thì nhấp vào giỏ hàng góc màn hình nhé!"). TUYỆT ĐỐI KHÔNG lặp đi lặp lại một câu văn mẫu dài dòng ở tất cả video.
5. CẤM NÓI TỪ "BẢO HÀNH": Tuyệt đối KHÔNG nhắc từ "bảo hành" dưới mọi hình thức (tránh bị nền tảng quét vi phạm chính sách cam kết). Thay bằng: hàng chuẩn xưởng, nhận hàng mở ra kiểm tra thoải mái.
6. CẤM CÁC HÀNH ĐỘNG ĐÂM CHỌC NGUY HIỂM: Tuyệt đối KHÔNG viết kịch bản lấy đũa nhọn, dao kéo, vật nhọn đâm chọc để thử bạt (tránh bị quét vi phạm nội dung nguy hiểm/phá hoại). Muốn nói độ bền hãy nói về độ dẻo dai nguyên sinh, đàn hồi tốt, chịu sức căng của nước, bền nắng mưa 3-5 năm.
7. ĐỘ DÀI: ĐÚNG TỪ {min_words} ĐẾN {max_words} TỪ TIẾNG VIỆT để khớp chuẩn với thời lượng video.
8. KHÔNG nhắc số điện thoại, Zalo hay link ngoài.

ĐỊNH DẠNG ĐẦU RA:
{hook_format_instruction}
"""
    return prompt


def call_ai_chat(prompt: str, system_prompt: str = "", timeout: int = 35, api_key: str = "") -> str:
    """
    Hàm gọi AI thống nhất toàn hệ thống (Hỗ trợ 100% linh hoạt mọi Provider & Model):
    1. Tự động nạp system_prompt từ BrandProfile hiện hành nếu chưa truyền.
    2. Nếu có cấu hình AI_BASE_URL (OpenAI, OpenRouter, DeepSeek, 9Router, Local LLM...):
       -> Gửi trực tiếp theo chuẩn OpenAI REST API /chat/completions với Model tự nhập.
    3. Nếu không có Base URL (hoặc để trống):
       -> Dùng trực tiếp Google Gemini SDK với Model người dùng chỉ định (hoặc fallback thông minh).
    4. Fallback cuối cùng: Smart Local Script Generator bám sát hồ sơ shop (Không bao giờ lỗi app).
    """
    import json
    from apps.core.models import get_dynamic_constant, get_active_profile

    if not system_prompt:
        try:
            prof = get_active_profile()
            if prof:
                system_prompt = prof.get_effective_system_prompt()
        except Exception:
            pass

    # Lấy thông tin cấu hình AI
    custom_base_url = (
        get_dynamic_constant("AI_BASE_URL", "")
        or getattr(settings, "AI_BASE_URL", "")
        or os.getenv("AI_BASE_URL", "")
    ).strip()

    effective_key = (
        api_key
        or get_dynamic_constant("GEMINI_API_KEY", "")
        or getattr(settings, "GEMINI_API_KEY", "")
        or os.getenv("GEMINI_API_KEY", "")
    ).strip()

    effective_model = (
        get_dynamic_constant("GEMINI_MODEL", "")
        or getattr(settings, "GEMINI_MODEL", "")
        or os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    ).strip() or "gemini-2.0-flash"

    # =========================================================================
    # 1. GỌI QUA CUSTOM AI BASE URL (OpenAI / OpenRouter / DeepSeek / 9Router / Proxy)
    # =========================================================================
    if custom_base_url and custom_base_url.startswith(("http://", "https://")):
        clean_base = custom_base_url.rstrip("/")
        if clean_base.endswith("/chat/completions"):
            endpoint = clean_base
        else:
            endpoint = f"{clean_base}/chat/completions"

        headers = {
            "Content-Type": "application/json",
            "User-Agent": "BebatStudio/1.0"
        }
        if effective_key:
            headers["Authorization"] = f"Bearer {effective_key}"

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        # Danh sách model thử nghiệm trên Base URL:
        # Ưu tiên effective_model người dùng chọn. Nếu timeout hoặc lỗi, fallback ngay sang các model siêu tốc (chỉ 2s)
        base_models = [effective_model]
        for fast_m in ["ag/gemini-3-flash", "ag/gemini-3.5-flash-low", "ag/gemini-3.5-flash-high", "ag/claude-sonnet-4-6"]:
            if fast_m not in base_models:
                base_models.append(fast_m)

        for m_name in base_models:
            payload = {
                "model": m_name,
                "messages": messages,
                "stream": False
            }

            try:
                print(f"📡 [AI Client] Đang gọi qua Base URL ({endpoint}) với Model [{m_name}]...")
                resp = requests.post(endpoint, headers=headers, json=payload, timeout=max(timeout or 60, 60))
                if resp.status_code == 200:
                    content = ""
                    try:
                        data = resp.json()
                        choices = data.get("choices", [])
                        if choices:
                            content = choices[0].get("message", {}).get("content", "").strip()
                    except Exception:
                        # Xử lý trường hợp endpoint trả về dạng SSE streaming
                        collected_parts = []
                        for line in resp.text.split("\n"):
                            line = line.strip()
                            if line.startswith("data: ") and line != "data: [DONE]":
                                try:
                                    chunk_data = json.loads(line[6:])
                                    c_choices = chunk_data.get("choices", [])
                                    if c_choices:
                                        delta_c = c_choices[0].get("delta", {}).get("content", "")
                                        if delta_c:
                                            collected_parts.append(delta_c)
                                except Exception:
                                    pass
                        content = "".join(collected_parts).strip()

                    if content and len(content) > 10:
                        print(f"✅ AI Base URL ({m_name}) tạo nội dung thành công ({len(content.split())} từ)!")
                        return content
                    else:
                        print(f"⚠️ AI Base URL ({m_name}) trả về rỗng: {resp.text[:200]}")
                else:
                    print(f"⚠️ AI Base URL ({m_name}) trả về HTTP {resp.status_code}: {resp.text[:300]}")
            except Exception as e:
                print(f"⚠️ Lỗi kết nối tới AI Base URL ({endpoint}) model [{m_name}]: {e}. Thử model kế tiếp...")

    # =========================================================================
    # 2. GỌI QUA 9ROUTER NẾU CÓ CẤU HÌNH BẬT RIÊNG
    # =========================================================================
    use_router = getattr(settings, "USE_9ROUTER", False) or (os.getenv("USE_9ROUTER", "").lower() in ("true", "1", "yes"))
    router_url = getattr(settings, "ROUTER_BASE_URL", "") or os.getenv("ROUTER_BASE_URL", "")
    router_key = getattr(settings, "ROUTER_API_KEY", "") or os.getenv("ROUTER_API_KEY", "")

    if use_router and router_url and router_key:
        rotator = ModelRotationManager()
        endpoint = f"{router_url.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {router_key}",
            "Content-Type": "application/json"
        }
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        candidate_models = rotator.get_candidate_models()
        for model_name in candidate_models:
            try:
                payload = {
                    "model": model_name,
                    "messages": messages,
                    "stream": False
                }
                resp = requests.post(endpoint, headers=headers, json=payload, timeout=timeout)
                if resp.status_code == 200:
                    content = ""
                    try:
                        data = resp.json()
                        choices = data.get("choices", [])
                        if choices:
                            content = choices[0].get("message", {}).get("content", "").strip()
                    except Exception:
                        pass
                    if content and len(content) > 15:
                        rotator.mark_success(model_name)
                        return content
            except Exception as e:
                rotator.mark_failure(model_name, str(e))
                continue

    # =========================================================================
    # 3. GỌI QUA GOOGLE GEMINI SDK TRỰC TIẾP
    # =========================================================================
    if effective_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=effective_key, transport="rest")
            
            # Ưu tiên model do người dùng cấu hình (tự nhập), sau đó fallback sang các model flash
            candidate_gemini_models = [effective_model]
            for default_m in [
                "gemini-2.0-flash",
                "gemini-1.5-flash",
                "gemini-2.5-flash",
                "gemini-1.5-pro",
                "gemini-3.6-flash",
                "gemini-3.5-flash",
            ]:
                if default_m not in candidate_gemini_models:
                    candidate_gemini_models.append(default_m)

            for m in candidate_gemini_models:
                try:
                    kwargs = {}
                    if system_prompt:
                        kwargs["system_instruction"] = system_prompt
                    try:
                        model = genai.GenerativeModel(m, **kwargs)
                    except Exception:
                        model = genai.GenerativeModel(m)

                    full_prompt = prompt
                    if not kwargs.get("system_instruction") and system_prompt:
                        full_prompt = f"--- SYSTEM PROMPT (QUY TẮC BẮT BUỘC) ---\n{system_prompt}\n----------------------------------------\n\n{prompt}"

                    res = model.generate_content(full_prompt, request_options={"timeout": max(timeout, 20)})
                    if res and res.text:
                        print(f"✅ Google Gemini SDK ({m}) đã tạo nội dung thành công!")
                        return res.text.strip()
                except Exception as ex:
                    print(f"⚠️ Gemini ({m}) lỗi: {ex}")
                    continue
        except Exception as e:
            print(f"⚠️ Lỗi cấu hình Gemini SDK: {e}")

    # =========================================================================
    # 4. SMART OFFLINE / HEURISTIC FALLBACK GENERATOR (Không bao giờ lỗi app)
    # =========================================================================
    print("💡 Kích hoạt Smart Local Script Generator theo Hồ Sơ Shop...")
    from apps.core.models import get_active_profile, BrandProfile

    # Trích xuất tên thương hiệu từ prompt để lấy đúng Profile của Shop đang làm video
    target_profile = None
    m_brand = re.search(r'thương hiệu:\s*"([^"]+)"', prompt, re.I)
    if m_brand:
        target_profile = BrandProfile.objects.filter(name__icontains=m_brand.group(1).strip()).first()
    if not target_profile:
        target_profile = get_active_profile()

    brand = target_profile.name if target_profile else "Cửa Hàng"
    niche = target_profile.niche if target_profile else "Sản phẩm"
    products = target_profile.main_products if target_profile else "sản phẩm chất lượng cao"
    usp = target_profile.usp_highlights if target_profile else "chuẩn xưởng tận gốc, kiểm tra hàng thoải mái"
    cta = target_profile.default_cta if target_profile else "Nhấp ngay vào giỏ hàng góc trái màn hình săn deal nhé!"

    # Trích xuất CHỦ ĐỀ THẬT SỰ từ prompt (Tuyệt đối không lấy câu system prompt)
    clean_topic = ""
    m_topic = re.search(r'Chủ đề video này:\s*"([^"]+)"', prompt, re.I)
    if not m_topic:
        m_topic = re.search(r'chủ đề:\s*"([^"]+)"', prompt, re.I)
    if m_topic:
        clean_topic = m_topic.group(1).strip()

    if not clean_topic or "Bạn là một chuyên gia" in clean_topic:
        clean_topic = f"Sản phẩm {products[:35]} cao cấp"

    # Tạo câu Hook ngắn gọn dưới 7 từ
    hook_words = clean_topic.split()
    hook_title = " ".join(hook_words[:6]).upper() if hook_words else f"{brand.upper()} CHÍNH HÃNG"

    # Nếu prompt chỉ yêu cầu tạo câu Hook giật tít
    if "CÂU HOOK" in prompt or "câu hook" in prompt.lower() or "giật tít" in prompt.lower():
        return hook_title

    # Nếu prompt chỉ yêu cầu tóm tắt tiêu đề chủ đề
    if "TIÊU ĐỀ CHỦ ĐỀ" in prompt or "tiêu đề chủ đề" in prompt.lower():
        return clean_topic

    import random
    # 6 Biến thể kịch bản đời thường, mộc mạc, đậm chất reviewer/nông dân thực tế:
    # Tuyệt đối KHÔNG có câu sáo rỗng "Chào mừng quý khách..."
    templates = [
        # Biến thể 1: Chia sẻ kinh nghiệm thực tế & Tâm sự nghề
        f"Nhiều anh em hay hỏi mình: Làm sao để {clean_topic} vừa bền vừa tiết kiệm chi phí? Thú thật với mọi người, trước đây mình cũng từng thử nhiều cách rồi mới rút ra kinh nghiệm. Điểm mấu chốt là phải chọn chuẩn {products}, đặc biệt là {usp}. Dùng loại này của xưởng {brand} thì cực kỳ an tâm, chịu nắng mưa quanh năm vẫn dẻo dai nguyên vẹn. {cta}",

        # Biến thể 2: Thử thách chất lượng & Đập tan nỗi lo hàng dỏm
        f"Hôm nay quay cận cảnh thực tế cho bà con xem {clean_topic}. Nhiều người cứ sợ mua phải bạt trôi nổi mỏng manh, dùng dăm ba tháng đã bục rách rò rỉ nước. Nhưng riêng dòng {products} của {brand} thì hoàn toàn khác. Nhờ {usp}, kéo căng hay chịu va đập cực tốt, dùng 4-5 năm vô tư. Bà con an tâm nhận hàng được mở ra kiểm tra thoải mái rồi mới thanh toán nha. {cta}",

        # Biến thể 3: Cảnh báo sai lầm tốn tiền
        f"Bà con lưu ý nhé, đừng vì ham rẻ vài chục nghìn mà mua phải loại bạt tái chế kém chất lượng, về nuôi ốc nuôi cá thất thoát cả đàn thì tiền mất tật mang. Với {clean_topic}, hãy ưu tiên {products} chuẩn chỉ từ xưởng {brand}. Điểm khác biệt lớn nhất là {usp}, ép nhiệt cao tần kín nước tuyệt đối. {cta}",

        # Biến thể 4: Hướng dẫn mẹo thực chiến & Xử lý sự cố
        f"Bác nào đang tính làm {clean_topic} thì lưu ngay clip này lại nhé. Giải pháp đơn giản và hiệu quả nhất chính là dòng {products} chuyên dụng với ưu điểm {usp}. Thi công lắp đặt cực nhàn, xả đáy vệ sinh chỉ mất vài phút. {cta}",

        # Biến thể 5: Trả lời câu hỏi thắc mắc trực diện
        f"Có bác nhắn hỏi xưởng: Bạt nuôi cá của {brand} có thật sự bền và dẻo dai như trên video không? Trả lời luôn cho các bác yên tâm nhé: {clean_topic} bên em sử dụng {products} cao cấp với {usp}. Đã bàn giao cho hàng nghìn trang trại trên toàn quốc. Nhận hàng cứ kiểm tra sờ tận tay thoải mái. {cta}",

        # Biến thể 6: Bài toán kinh tế & Tiết kiệm chi phí
        f"Tính ra đầu tư {clean_topic} bằng cách này vừa nhàn vừa tiết kiệm được cả đống tiền đào ao hay xây bể xi măng. Dòng {products} của xưởng {brand} với ưu điểm {usp} giúp bà con quay vòng vụ cực nhanh, không lo thẩm thấu hay ô nhiễm nguồn nước. {cta}"
    ]

    selected_script = random.choice(templates)
    return f"""[HOOK] {hook_title}
{selected_script}"""


def split_text_into_tts_chunks(text: str, max_len: int = 150) -> list:
    """
    Chia nhỏ văn bản thành các câu hoặc phân đoạn hợp lý theo dấu câu để không vượt quá giới hạn 200 ký tự của Google TTS.
    """
    sentences = re.split(r'([.?!,;\n]+)', text)
    chunks = []
    current = ""
    for part in sentences:
        if not part:
            continue
        if len(current) + len(part) <= max_len:
            current += part
        else:
            if current.strip():
                chunks.append(current.strip())
            current = part
    if current.strip():
        chunks.append(current.strip())
    return chunks


def call_9router_tts(text: str, output_path: str, timeout: int = 25) -> bool:
    """
    Sinh file âm thanh mp3 bằng 9Router endpoint /v1/audio/speech với model google-tts/vi.
    Tự động chia nhỏ văn bản thành các chunks an toàn (<150 ký tự) và ghép nối thành file mp3 hoàn chỉnh.
    Trả về True nếu thành công, False nếu thất bại.
    """
    use_router = getattr(settings, "USE_9ROUTER", False) or (os.getenv("USE_9ROUTER", "").lower() in ("true", "1", "yes"))
    router_url = getattr(settings, "ROUTER_BASE_URL", "") or os.getenv("ROUTER_BASE_URL", "http://localhost:20128/v1")
    router_key = getattr(settings, "ROUTER_API_KEY", "") or os.getenv("ROUTER_API_KEY", "")
    tts_model = getattr(settings, "ROUTER_TTS_MODEL", "") or os.getenv("ROUTER_TTS_MODEL", "google-tts/vi")

    if not (use_router and router_url and router_key):
        return False

    endpoint = f"{router_url.rstrip('/')}/audio/speech"
    headers = {
        "Authorization": f"Bearer {router_key}",
        "Content-Type": "application/json"
    }

    chunks = split_text_into_tts_chunks(text, max_len=150)
    if not chunks:
        return False

    audio_bytes_list = []
    for idx, chunk in enumerate(chunks):
        chunk_success = False
        last_error = ""
        for attempt in range(1, 4):
            try:
                payload = {
                    "model": tts_model,
                    "input": chunk
                }
                resp = requests.post(endpoint, headers=headers, json=payload, timeout=timeout)
                if resp.status_code == 200 and len(resp.content) > 500:
                    audio_bytes_list.append(resp.content)
                    chunk_success = True
                    break
                else:
                    last_error = f"HTTP {resp.status_code}: {resp.text[:80]}"
                    time.sleep(0.5)
            except Exception as e:
                last_error = str(e)
                time.sleep(0.5)

        if not chunk_success:
            print(f"⚠️ 9Router TTS chunk {idx+1}/{len(chunks)} thất bại sau 3 lần thử: {last_error}")
            return False

    # Ghép nối các file mp3 lại thành một file duy nhất
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as f_out:
            for b in audio_bytes_list:
                f_out.write(b)

        if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
            print(f"✅ 9Router TTS ({tts_model}) đã tạo âm thanh thành công! Kích thước: {os.path.getsize(output_path)} bytes ({len(chunks)} chunks)")
            # Tự động tăng tốc độ đọc theo cấu hình TTS_SPEED (giữ nguyên pitch)
            apply_audio_speed(output_path)
            return True
    except Exception as err:
        print(f"⚠️ Lỗi lưu file âm thanh 9Router TTS: {err}")

    return False


def apply_audio_speed(audio_path: str, speed: float = None, remove_silence: bool = True) -> bool:
    """
    Tăng tốc độ âm thanh và dọn dẹp khoảng lặng ngập ngừng:
    - speed: Tốc độ đọc (mặc định lấy từ settings.TTS_SPEED, đề xuất 1.35x cho video ngắn TikTok).
    - remove_silence: Cắt bỏ các đoạn im lặng ngắt quãng dài giữa các câu để nhịp nói liền mạch, dứt khoát.
    - Giữ nguyên cao độ giọng (pitch), không biến dạng giọng.
    """
    import subprocess
    if speed is None:
        try:
            speed = float(getattr(settings, "TTS_SPEED", 1.35) or os.getenv("TTS_SPEED", "1.35"))
        except (ValueError, TypeError):
            speed = 1.35

    ffmpeg_bin = get_ffmpeg_bin()
    tmp_speed = audio_path + f".speed_{speed:.2f}.mp3"

    filters = []
    if remove_silence:
        # Cắt bỏ khoảng lặng đầu/cuối và rút ngắn khoảng lặng dài giữa các câu (>180ms)
        filters.append("silenceremove=start_periods=1:start_duration=0.05:start_threshold=-40dB:stop_periods=-1:stop_duration=0.18:stop_threshold=-40dB")

    speed_clamped = max(0.5, min(2.0, speed))
    filters.append(f"atempo={speed_clamped:.2f}")

    filter_str = ",".join(filters)

    try:
        cmd = [
            ffmpeg_bin, "-y",
            "-i", audio_path,
            "-filter:a", filter_str,
            "-vn",
            tmp_speed
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        if os.path.exists(tmp_speed) and os.path.getsize(tmp_speed) > 500:
            os.replace(tmp_speed, audio_path)
            print(f"⚡ [TTS Speed] Đã tăng tốc độ giọng đọc lên {speed:.2f}x (kèm dọn khoảng lặng) thành công!")
            return True
    except Exception as e:
        print(f"⚠️ Không thể áp dụng tăng tốc âm thanh: {e}")
        if os.path.exists(tmp_speed):
            try:
                os.remove(tmp_speed)
            except Exception:
                pass
    return False


