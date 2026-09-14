#!/bin/bash
set -e
echo "🚀 Đang khởi động Django Backend (API + Admin) tại http://localhost:8000..."
cd /home/ocg/workspace/bebat-platform/api
.venv/bin/python manage.py runserver 0.0.0.0:8000
