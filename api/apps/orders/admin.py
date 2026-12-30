from django.contrib import admin

from .models import Order, OrderLine, ProductCost


class OrderLineInline(admin.TabularInline):
    model = OrderLine
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("external_id", "platform", "status", "ordered_at", "buyer_paid", "platform_fee", "profile")
    list_filter = ("platform", "is_cancelled", "is_returned")
    search_fields = ("external_id",)
    inlines = [OrderLineInline]


@admin.register(ProductCost)
class ProductCostAdmin(admin.ModelAdmin):
    list_display = ("display_name", "key", "unit_cost", "profile")
