from django.contrib import admin
from django.utils.html import format_html
from .models import Product, CustomerInquiry

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "category", "thickness", "dimensions", "formatted_price", "is_available"]
    list_filter = ["category", "is_available", "thickness"]
    search_fields = ["name", "code", "dimensions"]
    list_editable = ["is_available"]

    def formatted_price(self, obj):
        return f"{obj.price:,.0f} đ"
    formatted_price.short_description = "Giá xưởng"


@admin.register(CustomerInquiry)
class CustomerInquiryAdmin(admin.ModelAdmin):
    list_display = ["customer_name", "phone_number", "province", "purpose", "product_interested", "status", "created_at"]
    list_filter = ["status", "province", "created_at"]
    search_fields = ["customer_name", "phone_number", "province", "notes"]
    list_editable = ["status"]
