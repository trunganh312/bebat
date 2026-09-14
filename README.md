# 🐟 Bebat Platform (Kiến trúc chuẩn Sendbyte Universe)

Hệ thống quản trị và xưởng sản xuất video ngắn tự động chuyên sâu cho ngành **Bể Bạt PVC Xanh Bộ Đội & Nuôi Trồng Thủy Sản** (Lươn không bùn, ốc nhồi, cá, tôm...).

---

## 🏗️ Kiến trúc Hệ thống (Chuẩn Enterprise)

```text
bebat-platform/
├── .devcontainer/
│   └── docker-compose.yml     # PostgreSQL 16 (Port 5433) & Redis 7 (Port 6385)
├── run_databases.sh           # Khởi chạy phân vùng DB Docker độc lập
├── run_backend.sh             # Khởi chạy Django Backend
├── run_frontends.sh           # Khởi chạy Nuxt 3 Frontend
├── Makefile                   # Quản lý lệnh nhanh (make db, make api, make app)
│
├── api/                       # DJANGO BACKEND & REST API (Port 8000)
│   ├── bebat/                 # Settings, URLs, WSGI
│   ├── apps/
│   │   ├── core/              # Base UUID & TimeStamped models
│   │   ├── videos/            # VideoRaw, VideoScript, VideoRendered, Remix Engine
│   │   └── products/          # Bể bạt tròn, chữ nhật, rốn xả đáy, Customer leads
│   ├── media/                 # inputs (Footage), outputs (Video remix), audio
│   └── scripts/               # create_superuser, seed_products, sync_raw_videos
│
└── app/
    └── dashboard/             # NUXT 3 DASHBOARD FRONTEND (Port 3000)
        ├── layouts/           # Sidebar layout hiện đại
        └── pages/
            ├── index.vue      # Bảng điều khiển tổng quan
            ├── factory.vue    # Xưởng cắt trộn video lách bản quyền
            ├── footage.vue    # Quản lý kho clip bể bạt thực tế
            └── products.vue   # Danh mục mẫu bể bạt & giá xưởng
```

---

## 🚀 Hướng dẫn khởi chạy toàn bộ hệ thống

### 1. Khởi động Database Docker (Phân vùng riêng)
```bash
cd /home/ocg/workspace/bebat-platform
./run_databases.sh
# Hoặc: make db
```
*Ghi chú:* PostgreSQL chạy trên cổng **5433** (DB: `bebat_db`, User: `bebat_user`), Redis chạy trên **6385**, hoàn toàn không xung đột với bất kỳ dự án nào khác.

### 2. Khởi động Django Backend (API & Admin)
```bash
./run_backend.sh
# Hoặc: make api
```
- **REST API:** `http://localhost:8000/api/v1/`
- **Django Admin:** `http://localhost:8000/admin/` (Tài khoản: `admin` / Mật khẩu: `admin`)

### 3. Khởi động Nuxt 3 Dashboard
```bash
./run_frontends.sh
# Hoặc: make app
```
- **Giao diện Dashboard:** `http://localhost:3000`
# bebat
