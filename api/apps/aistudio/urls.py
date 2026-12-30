from django.urls import path

from . import views

urlpatterns = [
    path("settings/", views.SettingsView.as_view()),
    path("key/", views.KeyView.as_view()),
    path("script/", views.ScriptView.as_view()),
    path("workflows/", views.WorkflowListView.as_view()),
    path("workflows/<uuid:pk>/", views.WorkflowDetailView.as_view()),
    path("workflows/<uuid:pk>/state/", views.WorkflowStateView.as_view()),
    path("workflows/<uuid:pk>/run/", views.WorkflowRunView.as_view()),
    path("workflows/<uuid:pk>/cancel/", views.WorkflowCancelView.as_view()),
    path("assets/", views.AssetListView.as_view()),
    path("assets/<uuid:pk>/to-library/", views.AssetToLibraryView.as_view()),
]
