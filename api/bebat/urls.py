from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter

from apps.videos.views import (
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
    GenerateIdeasAPIView,
    GenerateScriptAPIView,
)
from apps.products.views import ProductViewSet, CustomerInquiryViewSet
from apps.core.views import DynamicConstantViewSet

# Tùy biến thương hiệu Django Admin
admin.site.site_header = "🐟 BỂ BẠT TRỌNG TRUNG - HỆ THỐNG QUẢN TRỊ TOÀN DIỆN"
admin.site.site_title = "Bể Bạt Trọng Trung Admin"
admin.site.index_title = "Bảng Điều Khiển Xưởng Sản Xuất Video & Thương Mại"

router = DefaultRouter()
router.register(r"videos/raw", VideoRawViewSet, basename="video-raw")
router.register(r"videos/scripts", VideoScriptViewSet, basename="video-script")
router.register(r"videos/campaigns", VideoCampaignViewSet, basename="video-campaign")
router.register(r"videos/rendered", VideoRenderedViewSet, basename="video-rendered")
router.register(r"jobs", VideoJobViewSet, basename="video-job")
router.register(r"flows", VideoFlowViewSet, basename="video-flow")
router.register(r"products", ProductViewSet, basename="product")

router.register(r"inquiries", CustomerInquiryViewSet, basename="customer-inquiry")
router.register(r"constants", DynamicConstantViewSet, basename="constant")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include(router.urls)),
    path("api/v1/videos/batch-upload/", BatchUploadVideoAPIView.as_view(), name="batch-upload"),
    path("api/v1/videos/batch-download-tiktok/", BatchDownloadTikTokAPIView.as_view(), name="batch-download-tiktok"),
    path("api/v1/videos/crawl/", CrawlVideoAPIView.as_view(), name="crawl-video"),
    path("api/v1/render/remix/", RenderRemixVideoAPIView.as_view(), name="render-remix"),
    path("api/v1/content/pillars/", ContentPillarsAPIView.as_view(), name="content-pillars"),
    path("api/v1/content/generate-ideas/", GenerateIdeasAPIView.as_view(), name="content-generate-ideas"),
    path("api/v1/content/generate-script/", GenerateScriptAPIView.as_view(), name="content-generate-script"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
