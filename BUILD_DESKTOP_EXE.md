# HƯỚNG DẪN ĐÓNG GÓI ỨNG DỤNG DESKTOP LOCAL (.EXE) ĐA NGÀNH HÀNG

Hệ thống **Bebat Studio / Video Factory** được thiết kế chạy **100% Local** trên máy tính người dùng (Windows / MacOS / Linux), độc lập cho từng cá nhân, không chia sẻ dữ liệu và hỗ trợ tùy biến đa ngành hàng.

---

## 🎯 CÁC TÍNH NĂNG ĐÃ TỐI ƯU CHO BẢN DESKTOP APP (.EXE)

1. **Cô Lập Môi Trường (Multi-Workspace Isolation):**
   - Mỗi khách hàng có thể tạo không giới hạn Môi trường (Shop Thời Trang, Shop Gia Dụng, Shop Mỹ Phẩm, Bể Bạt...).
   - Toàn bộ video thô, kịch bản, video thành phẩm, sản phẩm và token đăng kênh của shop nào chỉ thuộc về shop đó, không bị lẫn lộn.
2. **Không Cần Django Admin:**
   - 100% các tính năng cấu hình thương hiệu, thêm sửa xóa sản phẩm, cài đặt token 4 kênh mạng xã hội đều nằm trực tiếp trên giao diện Nuxt UI.
3. **Seed Sẵn Dữ Liệu Bể Bạt Gốc:**
   - Khi mở app lần đầu, hệ thống tự động nạp sẵn toàn bộ hồ sơ "Bể Bạt Trọng Trung", 26 quy cách bể bạt, kịch bản mẫu và cấu hình kênh.
4. **AI Dự Phòng Local (Smart Fallback Engine):**
   - Tự động fallback sinh kịch bản ngay cả khi mất mạng internet hoặc hết hạn ngạch API.

---

## 📦 PHƯƠNG PHÁP ĐÓNG GÓI THÀNH FILE .EXE CHO WINDOWS

### PHƯƠNG PHÁP 1: Dùng PyWebView + PyInstaller (Khuyên dùng - Đóng thành 1 file .EXE duy nhất)

Phương pháp này biến ứng dụng thành một phần mềm Windows Native hoàn chỉnh có icon, cửa sổ riêng (không mở qua trình duyệt):

#### Bước 1: Build Frontend Nuxt thành Static / SPA
```bash
cd app/dashboard
pnpm generate
# Thư mục build tĩnh sẽ nằm tại: app/dashboard/.output/public
```

#### Bước 2: Cài đặt PyInstaller & PyWebView
```bash
pip install pyinstaller pywebview
```

#### Bước 3: Tạo File Chạy `desktop_app.py`
File này khởi động Django Server ở thread ngầm và mở cửa sổ Native Window:
```python
import sys, os, threading, webview
from django.core.management import execute_from_command_line

def start_backend():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bebat.settings')
    execute_from_command_line(['manage.py', 'runserver', '127.0.0.1:8008', '--noreload'])

if __name__ == '__main__':
    # Chạy migration và seed data nếu lần đầu
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bebat.settings')
    execute_from_command_line(['manage.py', 'migrate', '--noinput'])
    execute_from_command_line(['manage.py', 'seed_data'])

    # Start Backend
    t = threading.Thread(target=start_backend, daemon=True)
    t.start()

    # Mở cửa sổ Desktop Native
    webview.create_window(
        'Bebat Platform - Xưởng Video & Đa Kênh Tự Động',
        'http://127.0.0.1:8008',
        width=1366,
        height=850,
        min_size=(1024, 700)
    )
    webview.start()
```

#### Bước 4: Đóng gói thành file .EXE bằng 1 lệnh
```bash
pyinstaller --noconsole --onefile --name "BebatStudio" \
  --add-data "app/dashboard/.output/public:static_frontend" \
  --add-data "api:api" \
  desktop_app.py
```
File `BebatStudio.exe` được tạo trong thư mục `dist/`, gửi cho khách hàng là chạy được ngay!

---

### PHƯƠNG PHÁP 2: Đóng Gói Portable Dạng Thư Mục (Inno Setup / 1-Click Launcher)

Nếu muốn khách hàng nhận file zip giải nén ra chạy ngay mà không cần cài đặt Python/NodeJS:

1. Đặt file `BebatStudio.bat` ở thư mục gốc:
```bat
@echo off
title Bebat Studio - Dang Khoi Dong...
echo ========================================================
echo    DANG KHOI DONG XUONG SAN XUAT VIDEO BEBAT STUDIO
echo ========================================================

:: Khoi dong Django Backend
start /b "" "runtime\python.exe" api\manage.py runserver 0.0.0.0:8008 --noreload

:: Doi 2 giay de Backend on dinh
timeout /t 2 /nobreak >nul

:: Mo Trinh Duyet vao Banh Dieu Khien
start http://localhost:3008

exit
```

2. Dùng công cụ **Inno Setup** (miễn phí) đóng gói toàn bộ thư mục thành 1 file `Setup_BebatStudio_v2.exe`. Khách hàng bấm Next - Next - Finish là có icon ngoài Desktop!
