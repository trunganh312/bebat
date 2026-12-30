# 🔴 HƯỚNG DẪN LẤY API & XÁC THỰC ĐĂNG YOUTUBE SHORTS TỰ ĐỘNG

> **Lưu ý quan trọng từ Tech Lead:**
> YouTube **không cho phép đăng video bằng API Key thông thường** (API Key chỉ dùng để đọc thông tin công khai). Để đăng video Shorts trực tiếp lên Kênh YouTube của bà con, Google bắt buộc phải sử dụng **Google OAuth 2.0 (Client ID + Client Secret + Refresh Token)** để xác nhận quyền sở hữu kênh.

---

## 📋 CÁC THÔNG TIN CẦN LẤY
1. **Google Client ID** (Dạng: `xxxx.apps.googleusercontent.com`)
2. **Google Client Secret** (Dạng: `GOCSPX-xxxx`)
3. **Google Refresh Token** (Dạng: `1//04xxxx...` — Token vĩnh viễn giúp hệ thống tự gia hạn mà không bao giờ bị hết hạn đăng bài)

---

## 🚀 QUY TRÌNH 4 BƯỚC THỰC HIỆN TRÊN GOOGLE CLOUD CONSOLE

### BƯỚC 1: TẠO DỰ ÁN & BẬT YOUTUBE DATA API V3
1. Truy cập [Google Cloud Console](https://console.cloud.google.com/).
2. Đăng nhập bằng **Tài khoản Google sở hữu kênh YouTube** của bạn.
3. Ở thanh trên cùng, bấm chọn dự án ➔ Bấm **New Project** (Dự án mới) ➔ Đặt tên (ví dụ: `Bebat-Studio`) ➔ Bấm **Create**.
4. Vào thanh tìm kiếm trên cùng, gõ: `YouTube Data API v3` ➔ Chọn kết quả và bấm **ENABLE** (Bật).

---

### BƯỚC 2: CẤU HÌNH MÀN HÌNH ĐỒNG Ý OAUTH (OAUTH CONSENT SCREEN)
1. Ở menu bên trái, vào **APIs & Services** ➔ **OAuth consent screen** (Màn hình đồng ý OAuth).
2. Chọn loại người dùng: **External** (Bên ngoài) ➔ Bấm **Create**.
3. Điền các trường cơ bản:
   - **App name**: `Bebat Platform`
   - **User support email**: Chọn email của bạn
   - **Developer contact information**: Điền email của bạn
4. Bấm **Save and Continue** qua các bước Scopes.
5. Tại bước **Test users** (Người dùng thử nghiệm):
   - Bấm **+ ADD USERS**.
   - Nhập chính **địa chỉ Gmail sở hữu kênh YouTube** của bạn vào đây (Rất quan trọng để tài khoản được phép cấp quyền khi ứng dụng đang ở chế độ Testing).
6. Bấm **Save and Continue** ➔ Bấm **Back to Dashboard**.

---

### BƯỚC 3: TẠO OAUTH 2.0 CLIENT ID
1. Ở menu bên trái, vào **Credentials** (Thông tin xác thực).
2. Bấm **+ CREATE CREDENTIALS** trên cùng ➔ Chọn **OAuth client ID**.
3. Tại ô **Application type**: Chọn **Web application** (Ứng dụng web).
4. Đặt tên: `Bebat Studio Web Client`.
5. Tại mục **Authorized redirect URIs** (URI chuyển hướng được phép), bấm **+ ADD URI** và thêm:
   ```text
   https://developers.google.com/oauthplayground
   ```
6. Bấm **CREATE**.
7. Một bảng hiện ra chứa:
   - **Client ID** (Copy lưu lại)
   - **Client Secret** (Copy lưu lại)

---

### BƯỚC 4: LẤY REFRESH TOKEN (CHỌN 1 TRONG 2 CÁCH)

#### 🎯 CÁCH A: DÙNG GOOGLE OAUTH PLAYGROUND (NHANH NHẤT TRÊN TRÌNH DUYỆT)
1. Mở trang [Google OAuth 2.0 Playground](https://developers.google.com/oauthplayground/).
2. Bấm vào biểu tượng **bánh răng cài đặt (Configuration)** ở góc trên bên phải:
   - Tích chọn ô: **Use your own OAuth credentials**.
   - Dán **OAuth Client ID** và **OAuth Client Secret** bạn vừa lấy ở Bước 3.
3. Ở cột bên trái (Step 1 Select & authorize APIs):
   - Kéo xuống tìm mục **YouTube Data API v3**.
   - Tích chọn: `https://www.googleapis.com/auth/youtube.upload`.
   - Hoặc gõ trực tiếp vào ô *Input your own scopes*:
     ```text
     https://www.googleapis.com/auth/youtube.upload
     ```
   - Bấm nút xanh **Authorize APIs**.
4. Đăng nhập Gmail kênh YouTube của bạn ➔ Nếu thấy màn hình cảnh báo *"Google hasn’t verified this app"*, bấm **Advanced (Nâng cao)** ➔ Bấm **Go to Bebat Platform (unsafe)** ➔ Bấm **Continue (Cho phép)**.
5. Màn hình tự động quay lại Google OAuth Playground ở **Step 2 Exchange authorization code for tokens**:
   - Bấm nút xanh **Exchange authorization code for tokens**.
6. Ở khung bên phải, bạn sẽ thấy xuất hiện:
   - `Refresh token`: `1//04xxxxxxxxx...` (👉 **Copy chuỗi này, đây là chìa khóa quan trọng nhất!**)

---

#### 💻 CÁCH B: DÙNG HELPER SCRIPT CỦA BEBAT PLATFORM (TỰ ĐỘNG LƯU VÀO DATABASE)
Nếu thích dùng terminal, Tech Lead đã viết sẵn công cụ 1-click:
```bash
cd /home/ocg/workspace/bebat-platform/api
.venv/bin/python scripts/get_youtube_oauth_token.py
```
- Dán Client ID và Client Secret.
- Mở đường link Google hiển thị trên màn hình để cấp quyền.
- Copy mã code dán lại vào terminal.
- Script sẽ tự động lấy `Refresh Token`, kiểm tra Kênh YouTube (Subscribers, Tên kênh) và lưu thẳng vào cơ sở dữ liệu Bebat Platform!

---

## 🎯 BƯỚC CUỐI: KẾT NỐI VÀO BEBAT STUDIO
1. Truy cập giao diện quản lý kênh: [http://localhost:3008/channels](http://localhost:3008/channels).
2. Tại thẻ **4. YouTube Shorts**, bấm **`⚙️ Cấu hình OAuth`**.
3. Điền 3 thông tin:
   - **Google Client ID**
   - **Google Client Secret**
   - **Google OAuth Refresh Token**
4. Bấm **`🔍 Test Kết Nối`**.
5. Khi hệ thống báo thành công và chuyển sang badge **`🟢 Live API`** hiển thị đúng Kênh YouTube của bạn ➔ Xong 100%!

Từ nay, mỗi khi Cook video xong ở Xưởng hoặc chạy Flow Đi Ngủ, video sẽ được tự động xuất bản lên **YouTube Shorts** với tiêu đề chuẩn SEO, hashtag `#Shorts` và hẹn giờ công chiếu tự động!
