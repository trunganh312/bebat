from django.contrib import admin
from .models import SocialAccount, PublishingTask


@admin.register(SocialAccount)
class SocialAccountAdmin(admin.ModelAdmin):
    list_display = ["name", "platform", "account_id", "default_product_id", "is_active", "auto_publish_enabled", "created_at"]
    list_filter = ["platform", "is_active", "auto_publish_enabled"]
    search_fields = ["name", "account_id", "default_product_id"]


@admin.register(PublishingTask)
class PublishingTaskAdmin(admin.ModelAdmin):
    list_display = ["title", "status", "scheduled_at", "published_at", "created_at"]
    list_filter = ["status"]
    search_fields = ["title", "caption"]
