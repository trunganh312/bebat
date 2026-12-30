# 🐟 Bebat Studio - Hệ Thống Video Automation & Đa Kênh Local (Zero-Docker)

Phần mềm sản xuất video ngắn tự động (cắt lát, xáo trộn chống vi phạm bản quyền, lồng tiếng AI tiếng Việt, đăng đa kênh TikTok Shop / Shopee / Reels) chạy **100% CỤC BỘ TRÊN MÁY TÍNH CÁ NHÂN**.

> **🎯 MỤC TIÊU THIẾT KẾ:**
> - **Máy mới tinh nhận source code là chạy ngay**: Không cần cài Docker, không cần PostgreSQL, không cần Redis, không cần cài Node.js / pnpm.
> - **Dữ liệu lưu 100% trên máy người dùng**: SQLite database (`api/db.sqlite3`) và thư mục `api/media/` lưu cục bộ, an toàn và bảo mật.
> - **Khởi chạy 1-Click**: Click đúp vào file `BebatStudio.exe` hoặc `BebatStudio.bat` là mở giao diện dùng ngay.
> - **Cấu hình AI siêu dễ**: Chỉ cần gắn API Key Gemini và Tên Model trực tiếp trên giao diện hoặc file `config.env`.

---

## 🏗️ Kiến Trúc Hệ Thống (Local Standalone)

```text
bebat-platform/
├── BebatStudio.exe            # 🚀 File chạy chính thức cho Windows (1-Click Run)
├── BebatStudio.bat            # 🔄 Launcher dự phòng chạy tự động
├── config.env                 # ⚙️ File cấu hình nhanh (API Key, Model, Port)
├── desktop_app.py             # 🖥️ Runtime điều phối Backend + Frontend tĩnh + Cửa sổ Native
│
├── api/                       # 🐍 BACKEND DJANGO (Port 8008)
│   ├── db.sqlite3             # 🗄️ Database SQLite3 cục bộ (Tự động migrate & nạp dữ liệu mẫu)
│   ├── media/                 # 📂 Lưu trữ video thô, video remix đã render, audio
│   └── apps/                  # Core AI Client, Remix Engine, Edge-TTS, Products, Publishing
│
└── app/
    └── dashboard/             # 🎨 NUXT 3 FRONTEND DASHBOARD
        └── .output/public/    # ⚡ Bản build tĩnh SPA (Được Django phục vụ trực tiếp, Zero-Node)
```

---

## 🚀 Hướng Dẫn Sử Dụng (Dành Cho Máy Mới Tinh)

### Cách 1: Khởi Chạy 1-Click
1. Mở thư mục dự án trên máy tính.
2. Click đúp chuột vào file **`BebatStudio.exe`** (hoặc **`BebatStudio.bat`**).
3. Ứng dụng sẽ tự động:
   - Khởi tạo Database SQLite3 và nạp sẵn dữ liệu mẫu.
   - Bật máy chủ cục bộ tại `http://localhost:8008`.
   - Tự động mở cửa sổ phần mềm trên màn hình!

---

## ⚙️ Cấu Hình API Key & Tên Model Gemini

Bạn có thể cấu hình bằng 1 trong 2 cách sau:

### Cách A: Cài đặt trực tiếp trên Giao Diện Web / App (Khuyên dùng)
1. Khi giao diện phần mềm hiện lên, nhìn lên góc trên bên phải thanh điều hướng bấm vào nút **`⚡ Cài Đặt AI`**.
2. Dán **Google Gemini API Key** của bạn (Lấy miễn phí tại: [Google AI Studio](https://aistudio.google.com/app/apikey)).
3. Chọn hoặc gõ **Tên Model** bạn muốn dùng:
   - `gemini-2.0-flash` *(Khuyên dùng — Siêu nhanh, thông minh & tối ưu nhất)*
   - `gemini-1.5-flash` *(Tiết kiệm hạn ngạch, phản hồi tốt)*
   - `gemini-1.5-pro` *(Suy luận sâu, văn phong đỉnh cao)*
4. Bấm **`💾 Lưu & Kích Hoạt Ngay`**. Hệ thống sẽ tự động lưu vào máy và sẵn sàng hoạt động!

### Cách B: Cấu hình qua file `config.env`
Mở file `config.env` ở thư mục gốc bằng Notepad và điền thông tin:
```ini
# Google Gemini API Key
GEMINI_API_KEY=AIzaSy...dien_key_vao_day

# Tên Model Gemini
GEMINI_MODEL=gemini-2.0-flash

# Tốc độ đọc AI Voice (Mặc định 1.15x cho video ngắn)
TTS_SPEED=1.15
```

---

## 🎙️ Giọng Đọc AI & Video Remix 100% Miễn Phí
- Tích hợp sẵn động cơ **Microsoft Edge-TTS Neural**: Các giọng đọc chuẩn tiếng Việt như **Nam Minh**, **Hoài My** hoạt động trực tiếp, không tốn bất kỳ chi phí token nào.
- Render video remix bằng **FFmpeg** cục bộ, tự động lách âm thanh và hình ảnh theo thuật toán XaoVideo Pro.

---

## 🛠️ Dành Cho Lập Trình Viên (Development Commands)

Nếu bạn muốn chỉnh sửa giao diện hoặc thêm tính năng:

- **Chạy ứng dụng Local:**
  ```bash
  python desktop_app.py
  # Hoặc dùng make:
  make desktop
  ```

- **Re-build lại giao diện Frontend tĩnh:**
  ```bash
  cd app/dashboard
  pnpm generate
  ```

- **Đóng gói thành 1 file .EXE độc lập (PyInstaller):**
  ```bash
  python build_standalone_exe.py
  ```
