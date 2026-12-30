from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter

from apps.videos.views import (
    CoverStyleAPIView,
    CoverPreviewAPIView,
    CoverFontUploadAPIView,
    VideoRawViewSet,
    VideoScriptViewSet,
    VideoCampaignViewSet,
    VideoRenderedViewSet,
    VideoJobViewSet,
    VideoFlowViewSet,
    BatchUploadVideoAPIView,
    BatchDownloadTikTokAPIView,
    CrawlVideoAPIView,
    RenderRemixVideoAPIView,
    ContentPillarsAPIView,
    UpdateContentPillarsAPIView,
    AIGeneratePillarsAPIView,
    ResetContentPillarsAPIView,
    GenerateIdeasAPIView,
    GenerateScriptAPIView,
    TTSVoicesAPIView,
    TTSGenerateAPIView,
    TTSAIScriptAPIView,
    TTSHistoryAPIView,
)
from apps.products.views import ProductViewSet, ProductLineViewSet, CustomerInquiryViewSet
from apps.orders.views import (
    OrderViewSet,
    OrderSummaryAPIView,
    OrderImportAPIView,
    UnmappedProductsAPIView,
    ProductCostViewSet,
    TikTokShopSyncAPIView,
    SettlementImportAPIView,
)
from apps.core.views import (
    DynamicConstantViewSet,
    BrandProfileViewSet,
    SystemConfigAPIView,
    AIConnectionTestAPIView,
    dashboard_spa_view,
)
from apps.core.legal_views import (
    home_view,
    terms_view,
    privacy_view,
    data_deletion_view,
    icon_view,
    favicon_view,
    verification_file_view
)

# Tùy biến giao diện Django Admin
admin.site.site_header = "🚀 VIDEO FACTORY & E-COMMERCE PLATFORM - HỆ THỐNG QUẢN TRỊ"
admin.site.site_title = "Video Factory Admin"
admin.site.index_title = "Bảng Điều Khiển Xưởng Sản Xuất Video & Thương Mại Đa Kênh"

router = DefaultRouter()
router.register(r"videos/raw", VideoRawViewSet, basename="video-raw")
router.register(r"videos/scripts", VideoScriptViewSet, basename="video-script")
router.register(r"videos/campaigns", VideoCampaignViewSet, basename="video-campaign")
router.register(r"videos/rendered", VideoRenderedViewSet, basename="video-rendered")
router.register(r"jobs", VideoJobViewSet, basename="video-job")
router.register(r"flows", VideoFlowViewSet, basename="video-flow")
router.register(r"products", ProductViewSet, basename="product")
router.register(r"product-lines", ProductLineViewSet, basename="product-line")
router.register(r"orders/list", OrderViewSet, basename="order")
router.register(r"order-costs", ProductCostViewSet, basename="order-cost")

router.register(r"inquiries", CustomerInquiryViewSet, basename="customer-inquiry")
router.register(r"constants", DynamicConstantViewSet, basename="constant")
router.register(r"profiles", BrandProfileViewSet, basename="brand-profile")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include(router.urls)),
    path("api/v1/ai-studio/", include("apps.aistudio.urls")),
    path("api/v1/orders/summary/", OrderSummaryAPIView.as_view(), name="order-summary"),
    path("api/v1/orders/import/", OrderImportAPIView.as_view(), name="order-import"),
    path("api/v1/orders/unmapped/", UnmappedProductsAPIView.as_view(), name="order-unmapped"),
    path("api/v1/orders/import-settlement/", SettlementImportAPIView.as_view(), name="order-import-settlement"),
    path("api/v1/orders/sync-tiktok-shop/", TikTokShopSyncAPIView.as_view(), name="order-sync-tiktok-shop"),
    path("api/v1/videos/batch-upload/", BatchUploadVideoAPIView.as_view(), name="batch-upload"),
    path("api/v1/videos/cover-style/", CoverStyleAPIView.as_view(), name="cover-style"),
    path("api/v1/videos/cover-preview/", CoverPreviewAPIView.as_view(), name="cover-preview"),
    path("api/v1/videos/cover-font/", CoverFontUploadAPIView.as_view(), name="cover-font"),
    path("api/v1/videos/batch-download-tiktok/", BatchDownloadTikTokAPIView.as_view(), name="batch-download-tiktok"),
    path("api/v1/videos/crawl/", CrawlVideoAPIView.as_view(), name="crawl-video"),
    path("api/v1/render/remix/", RenderRemixVideoAPIView.as_view(), name="render-remix"),
    path("api/v1/content/pillars/", ContentPillarsAPIView.as_view(), name="content-pillars"),
    path("api/v1/content/pillars/update/", UpdateContentPillarsAPIView.as_view(), name="content-pillars-update"),
    path("api/v1/content/pillars/ai-generate/", AIGeneratePillarsAPIView.as_view(), name="content-pillars-ai-generate"),
    path("api/v1/content/pillars/reset/", ResetContentPillarsAPIView.as_view(), name="content-pillars-reset"),
    path("api/v1/content/generate-ideas/", GenerateIdeasAPIView.as_view(), name="content-generate-ideas"),
    path("api/v1/content/generate-script/", GenerateScriptAPIView.as_view(), name="content-generate-script"),
    path("api/v1/tts/voices/", TTSVoicesAPIView.as_view(), name="tts-voices"),
    path("api/v1/tts/generate/", TTSGenerateAPIView.as_view(), name="tts-generate"),
    path("api/v1/tts/ai-script/", TTSAIScriptAPIView.as_view(), name="tts-ai-script"),
    path("api/v1/tts/history/", TTSHistoryAPIView.as_view(), name="tts-history"),
    path("api/v1/system/config/", SystemConfigAPIView.as_view(), name="system-config"),
    path("api/v1/system/config/test/", AIConnectionTestAPIView.as_view(), name="system-config-test"),
    path("landing/", home_view, name="home-landing"),
    path("terms/", terms_view, name="terms-of-service"),
    path("terms-of-service/", terms_view, name="terms-of-service-alias"),
    path("privacy/", privacy_view, name="privacy-policy"),
    path("privacy-policy/", privacy_view, name="privacy-policy-alias"),
    path("data-deletion/", data_deletion_view, name="data-deletion"),
    path("data-deletion-instructions/", data_deletion_view, name="data-deletion-instructions"),
    path("icon.png", icon_view, name="app-icon"),
    path("favicon.ico", favicon_view, name="favicon"),
    path("tiktok-developers-site-verification=T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5", verification_file_view, {"filename": "tiktok-developers-site-verification=T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5"}, name="tiktok-verification-exact"),
    path("tiktok-developers-site-verification=T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5.txt", verification_file_view, {"filename": "tiktok-developers-site-verification=T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5.txt"}, name="tiktok-verification-exact-txt"),
    path("<str:filename>.txt", verification_file_view, name="verification-file"),
    path("api/v1/publishing/", include("apps.publishing.urls")),
]

from apps.core.media_streaming import ranged_serve
from django.urls import re_path

urlpatterns += [
    # Phục vụ video/audio chuẩn HTTP Range (206 Partial Content) hỗ trợ tua mượt mà trên trình duyệt
    re_path(r"^media/(?P<path>.*)$", ranged_serve, {"document_root": settings.MEDIA_ROOT}, name="media-stream"),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Giao diện Nuxt 3 Desktop SPA phục vụ trực tiếp tại root và mọi sub-route (Zero-Docker / Zero-Node)
urlpatterns += [
    re_path(r"^(?P<resource_path>.*)$", dashboard_spa_view, name="dashboard-spa"),
]
