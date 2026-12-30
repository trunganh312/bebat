import os
import mimetypes
from pathlib import Path
from django.conf import settings
from django.http import HttpResponse, FileResponse
from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import (
    DynamicConstant,
    BrandProfile,
    get_active_profile,
    get_request_profile,
    get_dynamic_constant,
    set_dynamic_constant,
)
from .serializers import DynamicConstantSerializer, BrandProfileSerializer

class DynamicConstantViewSet(viewsets.ModelViewSet):
    """
    API Quản lý Hằng số Động (Dynamic Constants).
    Frontend có thể gọi để lấy cấu hình thương hiệu, độ dày bạt, CTA, API keys...
    """
    queryset = DynamicConstant.objects.filter(is_active=True).exclude(key="AI_STUDIO_APIVN_KEY")
    serializer_class = DynamicConstantSerializer
    pagination_class = None


class BrandProfileViewSet(viewsets.ModelViewSet):
    """
    API Quản lý Hồ Sơ Thương Hiệu & Ngành Hàng Đa Năng (Brand Profiles).
    Cho phép người dùng tạo, sửa, xóa, và kích hoạt hồ sơ ngành hàng theo ý muốn.
    """
    queryset = BrandProfile.objects.all().order_by("-is_active", "-updated_at")
    serializer_class = BrandProfileSerializer
    pagination_class = None

    @action(detail=False, methods=["get"], url_path="active")
    def get_active(self, request):
        """Lấy hồ sơ thương hiệu đang được kích hoạt hiện tại (hỗ trợ Header X-Workspace-Id)."""
        profile = get_request_profile(request)
        serializer = self.get_serializer(profile)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="activate")
    def activate_profile(self, request, pk=None):
        """Kích hoạt một hồ sơ làm mặc định toàn hệ thống."""
        profile = self.get_object()
        profile.activate()
        serializer = self.get_serializer(profile)
        return Response({
            "success": True,
            "message": f"Đã chuyển sang Shop/Ngành hàng '{profile.name}' ({profile.niche})!",
            "profile": serializer.data
        })

    @action(detail=False, methods=["get"], url_path="templates")
    def get_templates(self, request):
        """Danh sách các Template ngành hàng gợi ý sẵn có để user chọn nhanh."""
        templates = [
            {
                "name": "Thời Trang Bella Trend",
                "niche": "Thời trang nữ & Phụ kiện",
                "slogan": "Tôn vinh vóc dáng phái đẹp, đón đầu xu hướng",
                "hotline": "0988.123.456",
                "main_products": "Váy hoa nhí dáng xòe, áo thun cotton 100% co giãn 4 chiều, quần ống suông tôn dáng.",
                "usp_highlights": "Chất vải mềm mịn mát mẻ, đường may tỉ mỉ, kiểm tra hàng trước khi thanh toán, đổi size miễn phí trong 7 ngày.",
                "target_audience": "Nữ từ 18-35 tuổi, sinh viên, nhân viên văn phòng",
                "tone_of_voice": "TIKTOK_TREND",
                "default_cta": "Chạm tay vào giỏ hàng góc trái màn hình săn deal hời số lượng có hạn hôm nay nhé các nàng!",
                "hook_style": "BLACK_YELLOW",
                "default_voice": "vi-VN-HoaiMyNeural",
                "voice_speed": 1.15,
                "default_hashtags": "#thoitrangnu #vayxinh #outfitoftheday #aothunformrong #shopeevideo",
                "default_product_id": "SP_THOITRANG_01",
                "default_product_title": "Váy hoa nhí dáng dài tôn eo hack dáng"
            },
            {
                "name": "Tổng Kho Gia Dụng Nhật Minh",
                "niche": "Đồ gia dụng thông minh & Tiện ích",
                "slogan": "Tiện ích cho mọi gia đình, nâng tầm cuộc sống",
                "hotline": "0912.888.999",
                "main_products": "Nồi chiên không dầu 9L lòng gốm, máy ép chậm kiệt bã 98%, cây lau nhà tự vắt xoay 360 độ.",
                "usp_highlights": "Công nghệ tiết kiệm điện, chống dính siêu bền, bảo hành chính hãng 12 tháng 1 đổi 1 tận nhà.",
                "target_audience": "Các mẹ nội trợ, gia đình trẻ, người thích nấu ăn",
                "tone_of_voice": "CHUYEN_GIA",
                "default_cta": "Các bác bấm ngay vào giỏ hàng góc dưới để nhận ưu đãi giảm 40% kèm miễn phí ship tận nhà nhé!",
                "hook_style": "RED_WHITE",
                "default_voice": "vi-VN-NamMinhNeural",
                "voice_speed": 1.05,
                "default_hashtags": "#giadungthongminh #meovatcuocsong #noichienkhongdau #nhadep #shopeevideo",
                "default_product_id": "SP_GIADUNG_01",
                "default_product_title": "Nồi chiên không dầu điện tử 9 lít"
            },
            {
                "name": "Mỹ Phẩm Xanh BioCare",
                "niche": "Mỹ phẩm & Chăm sóc da tự nhiên",
                "slogan": "Chăm sóc làn da dịu lành từ thảo mộc thiên nhiên",
                "hotline": "0966.555.777",
                "main_products": "Serum rau má ngừa mụn kiềm dầu, kem chống nắng phổ rộng nâng tone tự nhiên, sữa rửa mặt pH 5.5.",
                "usp_highlights": "100% thuần chay không cồn không paraben, an toàn cho da nhạy cảm và mẹ bầu, hiệu quả sau 14 ngày.",
                "target_audience": "Người có da dầu mụn, học sinh sinh viên, người yêu mỹ phẩm thuần chay",
                "tone_of_voice": "TAM_SU",
                "default_cta": "Nhanh tay bấm vào giỏ hàng góc dưới video để nhận mã giảm giá và quà tặng toner mini nha!",
                "hook_style": "NEON_CYAN",
                "default_voice": "vi-VN-HoaiMyNeural",
                "voice_speed": 1.1,
                "default_hashtags": "#skincare #chamsocda #serumrauma #kemchongnang #reviewmypham",
                "default_product_id": "SP_MYPHAM_01",
                "default_product_title": "Serum rau má phục hồi ngừa mụn 30ml"
            },
            {
                "name": "Bể Bạt Trọng Trung",
                "niche": "Nông nghiệp & Thủy sản",
                "slogan": "Chuyên sản xuất bể bạt nuôi thủy sản độ bền cao",
                "hotline": "0353106446",
                "main_products": "Bể bạt PVC xanh cam và xanh bộ đội độ dày 5 zem (0.5mm), tặng kèm van xả đáy tiện lợi.",
                "usp_highlights": "Độ bền 3-5 năm ngoài trời, ép nhiệt chống rò rỉ nước, giá tận xưởng không qua trung gian, nhận hàng kiểm tra thoải mái.",
                "target_audience": "Bà con nông dân nuôi lươn, nuôi ốc, nuôi cá, làm bể bơi cho bé",
                "tone_of_voice": "MOC_MAC",
                "default_cta": "Bà con bấm ngay vào giỏ hàng góc dưới video để đặt mua trực tiếp từ xưởng nhé!",
                "hook_style": "BLACK_YELLOW",
                "default_voice": "vi-VN-NamMinhNeural",
                "voice_speed": 1.05,
                "default_hashtags": "#bebatpvc #luoibattrongtrung #bebatnuoithuysan #videohangdoisong",
                "default_product_id": "1737493106334401712",
                "default_product_title": "Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung",
                "default_shopee_product_id": "1737493106334401712",
                "default_shopee_product_title": "Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung"
            }
        ]
        return Response(templates)


class AIConnectionTestAPIView(APIView):
    """
    Kiểm tra kết nối AI bằng giá trị đang nhập trên form (CHƯA lưu): gửi 1 câu hỏi cực ngắn tới đúng Base URL / Key / Model
    và trả về kết quả dễ hiểu (đúng/sai ở đâu: key, model hay địa chỉ).
    """
    TIMEOUT = 60  # nhiều nhà cung cấp phản hồi chậm ở lần gọi đầu (có thể >15s)

    @staticmethod
    def _hint(status_code: int, detail: str) -> str:
        low = (detail or "").lower()
        if status_code in (401, 403) or "api key" in low or "khoá api" in low or "invalid" in low and "key" in low:
            return "Key không hợp lệ với địa chỉ này. Hãy dùng đúng key do nhà cung cấp của địa chỉ đó cấp (key 9Router chỉ dùng được với 9Router)."
        if status_code == 404 or "model" in low and ("not found" in low or "không tồn tại" in low or "does not exist" in low or "not exist" in low):
            return "Địa chỉ hoặc tên model không tồn tại. Kiểm tra lại tên model theo danh sách của nhà cung cấp (mỗi nơi đặt tên model khác nhau)."
        if status_code == 429:
            return "Hết hạn mức hoặc gọi quá nhanh. Thử lại sau hoặc đổi key/gói."
        if status_code >= 500:
            return "Máy chủ AI đang lỗi hoặc quá tải. Thử lại sau."
        return "Kiểm tra lại địa chỉ, key và tên model."

    def post(self, request):
        import time
        import requests as http

        base = (request.data.get("ai_base_url") or "").strip()
        key = (request.data.get("gemini_api_key") or "").strip()
        model = (request.data.get("gemini_model") or "").strip() or "gemini-2.0-flash"
        if not key:
            key = get_dynamic_constant("GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")

        if not key and not base:
            return Response({"success": False, "message": "Chưa nhập API key."}, status=status.HTTP_400_BAD_REQUEST)

        prompt = "Chỉ trả lời đúng một từ: OK"
        started = time.time()
        try:
            if base:
                if not base.startswith(("http://", "https://")):
                    return Response({"success": False, "message": "Địa chỉ phải bắt đầu bằng http:// hoặc https://"}, status=status.HTTP_400_BAD_REQUEST)
                clean = base.rstrip("/")
                url = clean if clean.endswith("/chat/completions") else f"{clean}/chat/completions"
                headers = {"Content-Type": "application/json"}
                if key:
                    headers["Authorization"] = f"Bearer {key}"
                r = http.post(url, headers=headers, timeout=self.TIMEOUT,
                              json={"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 16})
                where = clean
            else:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                r = http.post(url, params={"key": key}, timeout=self.TIMEOUT,
                              json={"contents": [{"parts": [{"text": prompt}]}]})
                where = "Google Gemini trực tiếp"
        except http.exceptions.ConnectionError:
            return Response({"success": False, "message": f"Không kết nối được tới {base or 'Google Gemini'}. Dịch vụ chưa chạy trên máy này, hoặc sai địa chỉ, hoặc mất mạng."})
        except http.exceptions.Timeout:
            return Response({"success": False, "message": f"Hết thời gian chờ ({self.TIMEOUT}s) khi gọi {base or 'Google Gemini'}."})
        except Exception as e:
            return Response({"success": False, "message": f"Lỗi khi gọi AI: {type(e).__name__}"})

        latency = int((time.time() - started) * 1000)
        if r.status_code == 200:
            reply = ""
            try:
                data = r.json()
                if base:
                    reply = (data.get("choices") or [{}])[0].get("message", {}).get("content", "") or ""
                else:
                    reply = ((data.get("candidates") or [{}])[0].get("content", {}).get("parts") or [{}])[0].get("text", "")
            except Exception:
                pass
            note = " Lần gọi đầu thường chậm, các lần sau sẽ nhanh hơn." if latency > 10000 else ""
            return Response({"success": True, "latency_ms": latency, "reply": (reply or "").strip()[:60],
                             "message": f"Kết nối thành công tới {where} (model {model}, {latency} ms).{note}"})

        detail = ""
        try:
            j = r.json()
            err = j.get("error")
            detail = (err.get("message") if isinstance(err, dict) else err) or j.get("message") or ""
        except Exception:
            detail = (r.text or "")[:200]
        return Response({"success": False, "status_code": r.status_code, "latency_ms": latency,
                         "message": f"Lỗi {r.status_code} từ {where}: {str(detail)[:200]}",
                         "hint": self._hint(r.status_code, str(detail))})


class SystemConfigAPIView(APIView):
    """
    API Lấy & Cập nhật Cấu hình AI Hệ thống (AI Base URL, API Key, Model, TTS Speed).
    Lưu trực tiếp vào Database SQLite và đồng bộ vào file config.env & .env.
    """
    def get(self, request):
        ai_base_url = get_dynamic_constant("AI_BASE_URL", "") or getattr(settings, "AI_BASE_URL", "") or os.getenv("AI_BASE_URL", "")
        api_key = get_dynamic_constant("GEMINI_API_KEY", "") or getattr(settings, "GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")
        model_name = get_dynamic_constant("GEMINI_MODEL", "") or getattr(settings, "GEMINI_MODEL", "") or os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        tts_speed = get_dynamic_constant("TTS_SPEED", 1.15) or getattr(settings, "TTS_SPEED", 1.15)

        masked_key = ""
        if api_key:
            masked_key = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "******"

        return Response({
            "is_configured": bool((api_key and len(api_key) > 5) or (ai_base_url and len(ai_base_url) > 5)),
            "ai_base_url": ai_base_url,
            "gemini_api_key": api_key,
            "gemini_api_key_masked": masked_key,
            "gemini_model": model_name,
            "available_models": [
                {"id": "gemini-2.0-flash", "name": "Gemini 2.0 Flash (Khuyên dùng - Cực nhanh & Mới nhất)"},
                {"id": "gemini-1.5-flash", "name": "Gemini 1.5 Flash (Tiết kiệm hạn ngạch, phản hồi tốt)"},
                {"id": "gpt-4o-mini", "name": "GPT-4o Mini (OpenAI / OpenRouter)"},
                {"id": "deepseek-chat", "name": "DeepSeek V3 / Chat (Cực rẻ & Siêu thông minh)"},
                {"id": "claude-3-5-sonnet", "name": "Claude 3.5 Sonnet (Văn phong mượt mà nhất)"},
                {"id": "gemini-2.5-flash", "name": "Gemini 2.5 Flash (Bản thử nghiệm mới)"},
            ],
            "tts_speed": float(tts_speed),
            "db_type": "SQLite3 (Local 100%)",
            "db_path": str(settings.DATABASES["default"]["NAME"]),
            "storage_path": str(settings.MEDIA_ROOT),
        })

    def post(self, request):
        ai_base_url = request.data.get("ai_base_url", "").strip()
        api_key = request.data.get("gemini_api_key", "").strip()
        model_name = request.data.get("gemini_model", "").strip() or "gemini-2.0-flash"
        tts_speed = request.data.get("tts_speed", 1.15)

        # 1. Lưu vào Database SQLite qua DynamicConstant
        set_dynamic_constant("AI_BASE_URL", ai_base_url, DynamicConstant.ConstantGroup.API, "AI Provider Base URL / Endpoint")
        set_dynamic_constant("GEMINI_API_KEY", api_key, DynamicConstant.ConstantGroup.API, "Google Gemini / AI API Key")
        set_dynamic_constant("GEMINI_MODEL", model_name, DynamicConstant.ConstantGroup.API, "Tên Model AI Tự Do")
        set_dynamic_constant("TTS_SPEED", str(tts_speed), DynamicConstant.ConstantGroup.VIDEO, "Tốc độ đọc giọng AI TTS")

        # 2. Cập nhật settings trong runtime
        setattr(settings, "AI_BASE_URL", ai_base_url)
        setattr(settings, "GEMINI_API_KEY", api_key)
        setattr(settings, "GEMINI_MODEL", model_name)
        setattr(settings, "TTS_SPEED", float(tts_speed))
        os.environ["AI_BASE_URL"] = ai_base_url
        os.environ["GEMINI_API_KEY"] = api_key
        os.environ["GEMINI_MODEL"] = model_name
        os.environ["TTS_SPEED"] = str(tts_speed)

        # 3. Đồng bộ vào config.env ở root và api/.env
        for env_path in [settings.BASE_DIR.parent / "config.env", settings.BASE_DIR / ".env"]:
            try:
                env_lines = []
                if env_path.exists():
                    with open(env_path, "r", encoding="utf-8") as f:
                        env_lines = f.readlines()

                updated_keys = {
                    "AI_BASE_URL": ai_base_url,
                    "GEMINI_API_KEY": api_key,
                    "GEMINI_MODEL": model_name,
                    "TTS_SPEED": str(tts_speed)
                }
                new_lines = []
                written_keys = set()
                for line in env_lines:
                    k_match = line.strip().split("=", 1)
                    if len(k_match) == 2 and k_match[0].strip() in updated_keys:
                        k = k_match[0].strip()
                        new_lines.append(f"{k}={updated_keys[k]}\n")
                        written_keys.add(k)
                    else:
                        new_lines.append(line)

                for k, v in updated_keys.items():
                    if k not in written_keys:
                        new_lines.append(f"{k}={v}\n")

                with open(env_path, "w", encoding="utf-8") as f:
                    f.writelines(new_lines)
            except Exception as e:
                print(f"⚠️ Lỗi ghi file env {env_path}: {e}")

        return Response({
            "success": True,
            "message": f"✅ Đã lưu cấu hình AI thành công (Model: {model_name})! Hệ thống sẵn sàng hoạt động.",
            "ai_base_url": ai_base_url,
            "gemini_model": model_name,
            "is_configured": bool((api_key and len(api_key) > 5) or (ai_base_url and len(ai_base_url) > 5))
        })


def dashboard_spa_view(request, resource_path=""):
    """
    Phục vụ giao diện Nuxt 3 Desktop SPA tĩnh từ thư mục app/dashboard/.output/public:
    - Nếu truy cập file tĩnh (_nuxt/..., favicon.ico, images...): Trả về file với mime type chuẩn.
    - Nếu truy cập route SPA (/, /factory, /products, /channels...): Phục vụ route/index.html hoặc index.html gốc.
    """
    dist_dir = getattr(
        settings,
        "FRONTEND_DIST_DIR",
        settings.BASE_DIR.parent / "app" / "dashboard" / ".output" / "public"
    )

    clean_path = (resource_path or "").strip("/")

    # 1. Thử tìm file tĩnh trực tiếp
    if clean_path:
        target_file = dist_dir / clean_path
        if target_file.is_file():
            content_type, _ = mimetypes.guess_type(str(target_file))
            resp = FileResponse(open(target_file, "rb"), content_type=content_type or "application/octet-stream")
            if target_file.name.endswith(".json") or "_payload" in target_file.name:
                resp["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            return resp

        # Thử tìm sub-route HTML (VD: factory -> factory/index.html)
        sub_html = dist_dir / clean_path / "index.html"
        if sub_html.is_file():
            resp = HttpResponse(open(sub_html, "rb").read(), content_type="text/html; charset=utf-8")
            resp["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            return resp

    # 2. Fallback về index.html gốc của Nuxt SPA
    index_file = dist_dir / "index.html"
    if index_file.is_file():
        resp = HttpResponse(open(index_file, "rb").read(), content_type="text/html; charset=utf-8")
        resp["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        return resp

    # 3. Thông báo nếu chưa build frontend tĩnh
    return HttpResponse(
        """<!DOCTYPE html><html><head><meta charset='utf-8'><title>Bebat Studio Local</title>
        <style>body{font-family:sans-serif;background:#0f172a;color:#f8fafc;padding:40px;text-align:center;}</style></head>
        <body>
            <h1>🚀 Bebat Studio Desktop Backend đang hoạt động!</h1>
            <p>Vui lòng build Frontend tĩnh bằng lệnh: <code>cd app/dashboard && pnpm generate</code></p>
        </body></html>""",
        content_type="text/html; charset=utf-8"
    )

