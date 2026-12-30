#!/usr/bin/env python3
"""
=============================================================================
HEALTHCHECK CÔNG CỤ KIỂM TRA TỰ ĐỘNG: GOOGLE GEMINI API KEY
Chuyên biệt: Bebat Platform - Hệ thống sinh video & kịch bản AI tự động
=============================================================================
"""

import os
import sys
import time
from pathlib import Path

# Đảm bảo import được settings từ Django
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")

# Tắt cảnh báo FutureWarning từ các thư viện Google Generative AI
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

try:
    import django
    django.setup()
    from django.conf import settings
    from apps.core.models import get_dynamic_constant
except Exception as e:
    # Trường hợp chạy độc lập không qua Django
    settings = None
    get_dynamic_constant = None

# Bảng mã màu terminal ANSI
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"

def get_api_key() -> str:
    """Lấy API Key ưu tiên từ Database, sau đó đến settings/môi trường."""
    api_key = ""
    if get_dynamic_constant:
        try:
            api_key = get_dynamic_constant("GEMINI_API_KEY", "")
        except Exception:
            pass

    if not api_key and settings:
        api_key = getattr(settings, "GEMINI_API_KEY", "")

    if not api_key:
        api_key = os.getenv("GEMINI_API_KEY", "")

    return api_key.strip() if api_key else ""

def check_gemini_key():
    print(f"\n{CYAN}{BOLD}┌─────────────────────────────────────────────────────────────┐{RESET}")
    print(f"{CYAN}{BOLD}│    🔍 KIỂM TRA TRẠNG THÁI HẠN DÙNG GOOGLE GEMINI API KEY    │{RESET}")
    print(f"{CYAN}{BOLD}└─────────────────────────────────────────────────────────────┘{RESET}")

    api_key = get_api_key()

    if not api_key:
        print(f"{RED}❌ [THẤT BẠI] Chưa phát hiện GEMINI_API_KEY trong hệ thống!{RESET}")
        print(f"{YELLOW}👉 Khắc phục: Điền key vào file api/.env hoặc trang Quản trị Admin.{RESET}\n")
        return False

    masked = api_key[:10] + "..." + api_key[-4:] if len(api_key) > 14 else "******"
    print(f"🔑 Key kiểm tra : {BOLD}{masked}{RESET}")

    try:
        import google.generativeai as genai
    except ImportError:
        print(f"{RED}❌ [LỖI] Thiếu thư viện google-generativeai!{RESET}\n")
        return False

    genai.configure(api_key=api_key, transport="rest")

    # BƯỚC 1: Kiểm tra tính hợp lệ & còn hạn của Key (Authentication & Expiry check)
    print(f"⏳ Đang kết nối tới Google AI API Gateway...", end="\r")
    start_time = time.time()
    try:
        models = list(genai.list_models())
        elapsed = time.time() - start_time
        available_models = [m.name.replace("models/", "") for m in models if "generateContent" in m.supported_generation_methods]
    except Exception as exc:
        err_msg = str(exc)
        print(f"{RED}❌ [THẤT BẠI] API Key KHÔNG HỢP LỆ hoặc ĐÃ HẾT HẠN / BỊ KHÓA!{RESET}")
        if "401" in err_msg or "unauthenticated" in err_msg.lower():
            print(f"{RED}   -> Lỗi xác thực: Key không đúng hoặc đã bị xóa trên Google AI Studio.{RESET}")
        elif "403" in err_msg or "permission_denied" in err_msg.lower():
            print(f"{RED}   -> Lỗi quyền truy cập: API Key bị chặn hoặc chưa bật dịch vụ Generative AI.{RESET}")
        else:
            print(f"{RED}   -> Chi tiết: {err_msg[:160]}...{RESET}")
        print(f"{YELLOW}👉 Vui lòng cập nhật API key mới vào api/.env!{RESET}\n")
        return False

    print(f"{GREEN}✅ [HỢP LỆ] Xác thực thành công! API Key CÒN HẠN SỬ DỤNG. (Phản hồi: {elapsed:.2f}s){RESET}")
    print(f"📦 Số lượng model hỗ trợ: {len(available_models)} models")

    # BƯỚC 2: Kiểm tra Quota / Hạn mức tạo nội dung thực tế
    print(f"⏳ Đang kiểm tra hạn mức sinh nội dung (Quota & Rate Limit)...", end="\r")
    gen_success = False
    quota_message = ""

    for test_model in ["gemini-3.6-flash", "gemini-flash-latest"]:
        try:
            m = genai.GenerativeModel(test_model)
            resp = m.generate_content("Trả lời 1 chữ: OK", request_options={"timeout": 8})
            if resp and resp.text:
                gen_success = True
                break
        except Exception as e:
            quota_message = str(e)
            if "429" in quota_message or "resource_exhausted" in quota_message.lower():
                break

    if gen_success:
        print(f"{GREEN}🚀 [HOÀN HẢO] Hạn mức tạo video & kịch bản AI đang hoạt động bình thường!{RESET}")
    elif "429" in quota_message or "resource_exhausted" in quota_message.lower():
        print(f"{YELLOW}⚠️  [LƯU Ý HẠN MỨC] Key hợp lệ nhưng đang chạm giới hạn tần suất Free Tier (Rate limit).{RESET}")
        print(f"{YELLOW}   -> Tự động hồi phục sau 1 vài giây/phút, hoặc khi chạy thật hệ thống sẽ tự fallback!{RESET}")
    else:
        print(f"{YELLOW}ℹ️  [LƯU Ý] Kiểm tra quota trả về: {quota_message[:100]}...{RESET}")

    print(f"{CYAN}{BOLD}─────────────────────────────────────────────────────────────{RESET}\n")
    return True

if __name__ == "__main__":
    is_valid = check_gemini_key()
    if "--strict" in sys.argv and not is_valid:
        sys.exit(1)
    sys.exit(0)
