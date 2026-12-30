from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SocialAccountViewSet,
    PublishingTaskViewSet,
    PublishNowAPIView,
    NextSlotAPIView,
    GenerateCaptionsAPIView,
    RetryTaskAPIView,
    YouTubeOAuthCallbackView,
    TikTokOAuthCallbackView
)

router = DefaultRouter()
router.register(r"accounts", SocialAccountViewSet, basename="social-accounts")
router.register(r"tasks", PublishingTaskViewSet, basename="publishing-tasks")

urlpatterns = [
    path("accounts/youtube/callback/", YouTubeOAuthCallbackView.as_view(), name="youtube-oauth-callback"),
    path("accounts/tiktok/callback/", TikTokOAuthCallbackView.as_view(), name="tiktok-oauth-callback"),
    path("tasks/<uuid:task_id>/retry/", RetryTaskAPIView.as_view(), name="task-retry"),
    path("", include(router.urls)),
    path("publish-now/", PublishNowAPIView.as_view(), name="publish-now"),
    path("next-slot/", NextSlotAPIView.as_view(), name="next-slot"),
    path("generate-captions/", GenerateCaptionsAPIView.as_view(), name="generate-captions"),
]
