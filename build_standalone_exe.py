#!/usr/bin/env python3
"""
=============================================================================
🛠️ SCRIPT ĐÓNG GÓI ỨNG DỤNG THÀNH 1 FILE .EXE DUY NHẤT (PyInstaller)
Dùng trên máy Windows để tạo file BebatStudio_Standalone.exe
Khách hàng chỉ cần 1 file duy nhất, click đúp là chạy ngay không cần cài đặt gì.
=============================================================================
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def check_prerequisites():
    print("🔍 [1/3] Kiểm tra công cụ đóng gói...")
    try:
        import PyInstaller
        print("✅ Đã tìm thấy PyInstaller!")
    except ImportError:
        print("⚠️ Chưa cài PyInstaller. Đang tự động cài đặt...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller", "pywebview"])

def build_frontend():
    print("📦 [2/3] Kiểm tra thư mục Frontend tĩnh...")
    dist_dir = BASE_DIR / "app" / "dashboard" / ".output" / "public"
    if not (dist_dir / "index.html").exists():
        print("⚠️ Chưa thấy bản build tĩnh. Đang chạy pnpm generate...")
        subprocess.check_call(["pnpm", "generate"], cwd=str(BASE_DIR / "app" / "dashboard"), shell=True)
    else:
        print("✅ Frontend tĩnh Nuxt 3 đã sẵn sàng tại: app/dashboard/.output/public")

def package_exe():
    print("🚀 [3/3] Đang tiến hành đóng gói BebatStudio.exe...")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=BebatStudio",
        "--noconsole",
        "--clean",
        "-y",
        f"--add-data={BASE_DIR / 'app' / 'dashboard' / '.output' / 'public'}{os.pathsep}app/dashboard/.output/public",
        f"--add-data={BASE_DIR / 'api'}{os.pathsep}api",
        f"--add-data={BASE_DIR / 'config.env'}{os.pathsep}.",
        str(BASE_DIR / "desktop_app.py")
    ]
    
    # Thêm icon nếu có
    icon_path = BASE_DIR / "app_icon_bebat.png"
    if (BASE_DIR / "app" / "dashboard" / "public" / "favicon.ico").exists():
        cmd.extend([f"--icon={BASE_DIR / 'app' / 'dashboard' / 'public' / 'favicon.ico'}"])

    print("Lệnh chạy:", " ".join(cmd))
    subprocess.check_call(cmd, cwd=str(BASE_DIR))
    print("\n🎉 ĐÓNG GÓI HOÀN TẤT! File chạy nằm tại: dist/BebatStudio/BebatStudio.exe")

if __name__ == "__main__":
    check_prerequisites()
    build_frontend()
    package_exe()
