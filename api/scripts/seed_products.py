import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")
import django
django.setup()

from apps.products.models import Product, ProductCategory
from apps.core.constants import BE_BAT_PRODUCTS, BRAND_NAME

# Xóa sản phẩm cũ hoặc cập nhật
for p in BE_BAT_PRODUCTS:
    code = f"BT-{p['dimensions'].replace('.', '_')}"
    vol = p["length"] * p["width"] * p["height"]
    name = f"Bể Bạt {p['dimensions']}m ({p['m2']}m2) - {BRAND_NAME}"
    
    obj, created = Product.objects.update_or_create(
        code=code,
        defaults={
            "name": name,
            "category": ProductCategory.BE_CHU_NHAT if p["length"] != p["width"] else ProductCategory.BE_TRON,
            "thickness": "0.5mm (Bạt PVC 2 lớp 5 zem xanh bộ đội)",
            "dimensions": f"{p['dimensions']} (Dài {p['length']}m x Rộng {p['width']}m x Cao {p['height']}m)",
            "volume_m3": vol,
            "price": 0,  # Không cần giá theo yêu cầu user
            "description": f"{p['desc']}. Bạt PVC 2 lớp chống thấm, chống rách, độ bền ngoài trời 3-5 năm của xưởng {BRAND_NAME}.",
            "is_available": True
        }
    )
    action = "Tạo mới" if created else "Cập nhật"
    print(f"✅ {action}: {name} ({p['m2']} m2 bạt)")

print(f"\n🎉 Đã nạp thành công toàn bộ {len(BE_BAT_PRODUCTS)} mẫu bể bạt vào Database!")
