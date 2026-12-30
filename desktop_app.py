#!/usr/bin/env python3
"""
=============================================================================
🚀 BEBAT STUDIO - DESKTOP LOCAL RUNTIME & LAUNCHER (ZERO-DOCKER)
Khởi chạy hệ thống độc lập 100% trên máy tính cá nhân.
Tự động nạp Database SQLite, phục vụ Frontend tĩnh Nuxt 3 và mở cửa sổ Desktop.
=============================================================================
"""

import os
import sys
import time
import socket
import threading
import webbrowser
import subprocess
from pathlib import Path

# Thư mục gốc dự án
BASE_DIR = Path(__file__).resolve().parent
API_DIR = BASE_DIR / "api"

# Thêm api vào sys.path
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

# Đặt biến môi trường Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")
os.environ.setdefault("DB_ENGINE", "sqlite")

# Nạp file config.env ở root nếu có
try:
    from dotenv import load_dotenv
    if (BASE_DIR / "config.env").exists():
        load_dotenv(BASE_DIR / "config.env", override=False)
    if (API_DIR / ".env").exists():
        load_dotenv(API_DIR / ".env", override=False)
except Exception:
    pass

PORT = int(os.getenv("PORT", "8008"))
HOST = "127.0.0.1"
APP_URL = f"http://{HOST}:{PORT}"


def is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    """Kiểm tra xem cổng đã có tiến trình nào chạy chưa."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1.0)
        return s.connect_ex((host, port)) == 0


def run_database_migrations():
    """Tự động kiểm tra và cập nhật Database SQLite cùng dữ liệu mẫu."""
    print("📦 [1/3] Kiểm tra & Cập nhật Cơ sở dữ liệu SQLite...")
    try:
        import django
        django.setup()
        from django.core.management import call_command
        
        # Chạy migration ngầm
        call_command("migrate", interactive=False, verbosity=0)
        
        # Máy mới bắt đầu với DB TRỐNG (người dùng tự tạo shop của mình từ mẫu trong Cấu Hình Shop).
        # Chỉ nạp dữ liệu demo "Bể Bạt Trọng Trung" khi bật tường minh: BEBAT_SEED_DEMO=1
        if os.getenv("BEBAT_SEED_DEMO") == "1":
            try:
                from apps.core.models import BrandProfile
                if not BrandProfile.objects.exists():
                    print("🌱 Đang nạp dữ liệu demo (BEBAT_SEED_DEMO=1)...")
                    call_command("seed_data", verbosity=0)
            except Exception:
                pass
        print("✅ Cơ sở dữ liệu SQLite đã sẵn sàng!")
    except Exception as e:
        print(f"⚠️ Cảnh báo khởi tạo database: {e}")


def start_django_server():
    """Khởi động Django HTTP Server."""
    print(f"🚀 [2/3] Đang khởi chạy Bebat Studio Backend tại {APP_URL} ...")
    try:
        from django.core.management import call_command
        call_command("runserver", f"{HOST}:{PORT}", use_reloader=False)
    except Exception as e:
        print(f"❌ Lỗi khởi động Django Server: {e}")


def open_desktop_window():
    """Mở giao diện ứng dụng dưới dạng Desktop Native Window hoặc Browser App."""
    print(f"✨ [3/3] Đang mở giao diện Bebat Studio...")
    
    # Đợi 1.5 giây để server Django lắng nghe cổng
    for _ in range(30):
        if is_port_in_use(PORT, HOST):
            break
        time.sleep(0.2)

    # 1. Thử dùng PyWebView (Cửa sổ ứng dụng Native có khung viền xịn sò)
    try:
        import webview
        print("🖥️ Đang mở cửa sổ Native Window qua PyWebView...")
        webview.create_window(
            title="Bebat Studio - Xưởng Video Ngắn & Thương Mại Đa Kênh",
            url=APP_URL,
            width=1366,
            height=850,
            min_size=(1024, 700),
            background_color="#090d16"
        )
        webview.start()
        return
    except ImportError:
        pass
    except Exception as e:
        print(f"⚠️ PyWebView không khả dụng: {e}. Đang chuyển sang Standalone App Browser...")

    # 2. Thử mở qua Microsoft Edge App Mode (có sẵn 100% trên Windows 10/11)
    if sys.platform == "win32":
        try:
            res = subprocess.run(["msedge", f"--app={APP_URL}"], capture_output=True)
            if res.returncode == 0:
                return
        except Exception:
            pass

        # 3. Thử mở qua Google Chrome App Mode
        try:
            res = subprocess.run(["chrome", f"--app={APP_URL}"], capture_output=True)
            if res.returncode == 0:
                return
        except Exception:
            pass

    # 4. Fallback mở trình duyệt mặc định của hệ điều hành
    print(f"🌐 Đang mở trình duyệt tại: {APP_URL}")
    webbrowser.open(APP_URL)


def warn_if_non_ascii_path():
    """ffmpeg/trình duyệt tự động trên Windows hay lỗi khi đường dẫn cài đặt có chữ tiếng Việt hoặc ký tự đặc biệt."""
    try:
        str(BASE_DIR).encode("ascii")
    except UnicodeEncodeError:
        print("\n" + "!" * 65)
        print("⚠️  CẢNH BÁO: Thư mục cài đặt có chữ có dấu / ký tự đặc biệt:")
        print(f"    {BASE_DIR}")
        print("    Có thể gây lỗi khi xử lý video. Hãy chuyển cả thư mục sang đường dẫn")
        print("    chỉ gồm chữ không dấu, ví dụ  C:\\BebatStudio  rồi chạy lại.")
        print("!" * 65 + "\n")


def main():
    warn_if_non_ascii_path()
    print("=" * 65)
    print("   🐟 BEBAT STUDIO - PHẦN MỀM SẢN XUẤT VIDEO & ĐA KÊNH LOCAL")
    print("   Kiến trúc: 100% Local (SQLite3 + Static SPA + Gemini AI)")
    print("=" * 65)

    # Bước 1: Chuẩn bị cơ sở dữ liệu SQLite
    run_database_migrations()

    # Bước 2: Khởi chạy Django Server ở thread ngầm
    server_thread = threading.Thread(target=start_django_server, daemon=True)
    server_thread.start()

    # Bước 3: Mở cửa sổ Desktop (bỏ qua nếu truyền NO_BROWSER_OPEN=1 khi restart)
    if not os.getenv("NO_BROWSER_OPEN"):
        open_desktop_window()

    print("\nỨng dụng đang chạy. Nhấn Ctrl+C để dừng.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 Đang tắt ứng dụng Bebat Studio...")
        sys.exit(0)


if __name__ == "__main__":
    main()
