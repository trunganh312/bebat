# 🚀 HƯỚNG DẪN CHẠY BEBAT STUDIO TRÊN MÁY TÍNH WINDOWS MỚI TINH
## (100% CỤC BỘ — KHÔNG DOCKER — KHÔNG NODE.JS — KHÔNG POSTGRESQL)

Dự án đã được cấu hình tối ưu để người dùng không rành kỹ thuật có thể mở lên chạy ngay bằng **1-Click**:
- **KHÔNG CẦN DOCKER** (Không cần cài Docker Desktop hay WSL2).
- **KHÔNG CẦN NODE.JS / PNPM** (Giao diện Nuxt 3 đã được build tĩnh sẵn trong app).
- **KHÔNG CẦN POSTGRESQL / REDIS** (Toàn bộ dữ liệu lưu trong file SQLite `api/db.sqlite3` trên ổ cứng).

---

## ⚡ 1. KHỞI CHẠY ỨNG DỤNG BẰNG 1-CLICK

1. Nhận thư mục mã nguồn và giải nén (hoặc copy) vào máy tính của bạn.
2. Mở thư mục dự án và **nhấp đúp chuột (Double-Click)** vào file:
   👉 **`BebatStudio.exe`** (hoặc file **`BebatStudio.bat`**)

3. Phần mềm sẽ tự động:
   - Nạp cơ sở dữ liệu SQLite3 có sẵn dữ liệu mẫu.
   - Khởi động máy chủ cục bộ tại `http://localhost:8008`.
   - Tự động mở cửa sổ giao diện phần mềm trên màn hình!

---

## 🔑 2. CẤU HÌNH API KEY & TÊN MODEL (CHỈ MẤT 10 GIÂY)

Khi cửa sổ ứng dụng mở ra:
1. Nhìn lên góc trên bên phải thanh điều hướng, bấm vào nút **`⚡ Cài Đặt AI`**.
2. Dán **Google Gemini API Key** của bạn (Lấy miễn phí tại: [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)).
3. Chọn Model muốn dùng (Mặc định: **`gemini-2.0-flash`** — tốc độ siêu nhanh và thông minh nhất).
4. Bấm **`💾 Lưu & Kích Hoạt Ngay`**.
5. Bây giờ bạn có thể vào **Xưởng Nấu Video**, **Máy Đẻ Ý Tưởng AI**, **Giọng Đọc AI** để làm việc ngay!

*(Hoặc mở file `config.env` bằng Notepad ở thư mục gốc để dán API key).*

---

## 📦 3. ĐÓNG GÓI THÀNH 1 FILE .EXE DUY NHẤT (NẾU MUỐN GỬI FILE CHO KHÁCH)

Nếu bạn muốn đóng gói toàn bộ thư mục này thành **1 file `BebatStudio.exe` duy nhất** (khách hàng không cần thấy thư mục code):
1. Chạy lệnh:
   ```cmd
   python build_standalone_exe.py
   ```
2. File chạy độc lập sẽ được tạo trong thư mục `dist/BebatStudio/BebatStudio.exe`.
3. Gửi file này cho bất kỳ ai trên Windows là họ mở dùng được ngay, không cần cài đặt bất kỳ thứ gì!

---

## 👨‍👩‍👧 4. DÙNG TRONG NHÀ — MỖI NGƯỜI 1 TÀI KHOẢN

1. Người quản lý tạo file ZIP sạch (không chứa key/token của họ):
   ```bash
   python3 make_portable_zip.py
   ```
   File ra tại `dist/BebatStudio_Portable.zip`. Gửi file này cho từng máy, giải nén rồi mở `BebatStudio.bat`.
2. Mỗi máy có **database, key AI và đăng nhập TikTok riêng** (không dùng chung). Mỗi người tự nhập API key trong `⚡ Cài Đặt AI`.
3. **Đăng TikTok lần đầu:** cần máy có Google Chrome hoặc Microsoft Edge (Windows có sẵn Edge). Khi bấm đăng, một cửa sổ trình duyệt mở ra → đăng nhập TikTok của chính người đó (1 lần). Phiên được lưu ở `%USERPROFILE%\.bebat\tiktok_profiles\<tên-shop>` nên các lần sau không phải đăng nhập lại.
4. ffmpeg đã đi kèm trong gói (không cần cài thêm).
