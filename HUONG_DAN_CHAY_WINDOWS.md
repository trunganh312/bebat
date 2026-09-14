# 🚀 HƯỚNG DẪN CHẠY BỂ BẠT TRỌNG TRUNG PLATFORM TRÊN WINDOWS

Hệ thống đã được đóng gói tối ưu để chạy **1-Click** trên hệ điều hành Windows mà **không cần cài đặt PostgreSQL hay Docker**.

---

## ⚡ 1. CHẠY NGAY CHỈ VỚI 1 CLICK

1. Sao chép (copy) toàn bộ thư mục `bebat-platform` sang máy tính Windows của bạn.
2. Mở thư mục `bebat-platform`.
3. **Nhấp đúp chuột (Double-Click)** vào file:
   👉 **`CHAY_BEBAT_PLATFORM.bat`**

File script sẽ tự động kiểm tra, cài đặt thư viện lần đầu và mở thẳng trình duyệt web vào hệ thống:
- 🌐 **Giao diện Dashboard:** `http://localhost:3008`
- 🎬 **Kho Video Nguyên Liệu & Thành Phẩm:** `http://localhost:3008/footage`
- 🏭 **Xưởng Nấu Video Tự Động:** `http://localhost:3008/factory`
- ⚙️ **Trang Admin Django:** `http://localhost:8008/admin/`

---

## 🛠️ 2. YÊU CẦU PHẦN MỀM TRÊN MÁY WINDOWS (NẾU CHƯA CÓ)

Trước khi chạy lần đầu, máy tính Windows của bạn cần cài 2 phần mềm cơ bản (miễn phí):

### 1. Python (Bắt buộc phiên bản 3.10, 3.11 hoặc 3.12)
- Tải từ trang chủ: [https://www.python.org/downloads/](https://www.python.org/downloads/)
- ⚠️ **LƯU Ý CỰC KỲ QUAN TRỌNG:** Ở bước cài đặt đầu tiên, **PHẢI TÍCH DẤU CHỌN** vào ô:
  `[x] Add python.exe to PATH` (ở góc dưới cùng) rồi mới nhấn *Install Now*.

### 2. Node.js (Phiên bản LTS)
- Tải từ trang chủ: [https://nodejs.org/](https://nodejs.org/)
- Chọn bản **LTS (Recommended for Most Users)** và nhấn Next tới khi hoàn tất.

### 3. FFmpeg (Dùng để cắt ghép và lồng tiếng video)
- File `CHAY_BEBAT_PLATFORM.bat` sẽ **tự động tải FFmpeg portable** về thư mục `bin/` nếu máy chưa có.
- Hoặc bạn có thể cài nhanh bằng cách mở Terminal / PowerShell gõ:
  `winget install Gyan.FFmpeg`

---

## 🛑 3. CÁCH TẮT MÁY CHỦ

- **Cách 1:** Tại cửa sổ điều khiển màu xanh lá của `CHAY_BEBAT_PLATFORM.bat`, gõ phím **`5`** rồi bấm `Enter`.
- **Cách 2:** Nhấp đúp chuột vào file **`TAT_BEBAT_PLATFORM.bat`** để tắt cưỡng chế tất cả tiến trình đang chạy.

---

## 💡 4. GHI CHÚ QUAN TRỌNG VỀ DỮ LIỆU
- Hệ thống đã tích hợp sẵn cơ sở dữ liệu `api/db.sqlite3` với đầy đủ **72 clip nguyên liệu thô**, **3 video thành phẩm đã render** và toàn bộ **kịch bản chuẩn SEO**.
- Toàn bộ video nằm tại thư mục `api/media/`. Bạn không bị mất mát bất kỳ dữ liệu nào khi chuyển máy.
- Mọi caption video tạo mới hoặc xem trong kho đều đã tự động gắn số điện thoại đặt hàng:
  `📞 Đặt hàng (Sdt). 0353106446 và 0977348396`
