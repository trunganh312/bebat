#!/usr/bin/env python
"""
Script seed dữ liệu tổng lực (Master Seeder):
Chạy: python scripts/seed_master.py
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")

import django
django.setup()

from django.core.management import call_command

if __name__ == "__main__":
    print("🚀 Đang khởi động Master Seeder cho Bể Bạt Platform...")
    call_command("seed_data")
    print("✅ Đã hoàn tất nạp dữ liệu!")
