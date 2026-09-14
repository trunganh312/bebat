from django.contrib import admin
from .models import DynamicConstant

@admin.register(DynamicConstant)
class DynamicConstantAdmin(admin.ModelAdmin):
    list_display = ("key", "get_short_value", "group", "data_type", "is_active", "updated_at")
    list_filter = ("group", "data_type", "is_active")
    search_fields = ("key", "value", "description")
    list_editable = ("is_active",)
    fieldsets = (
        ("Cấu Hình Hằng Số Động", {
            "fields": ("group", "key", "value", "data_type", "description", "is_active")
        }),
    )

    @admin.display(description="Giá trị hiện tại")
    def get_short_value(self, obj):
        val = str(obj.value)
        return (val[:60] + "...") if len(val) > 60 else val
