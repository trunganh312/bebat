#!/bin/bash
set -e
PORT=${PORT:-8008}
cd /home/ocg/workspace/bebat-platform/api

# Tự động kiểm tra tính khả dụng và hạn dùng của Gemini API Key
.venv/bin/python scripts/check_api_key.py || true

echo "🚀 Đang khởi động Django Backend (API + Admin) tại http://localhost:${PORT}..."
.venv/bin/python manage.py runserver 0.0.0.0:${PORT}

