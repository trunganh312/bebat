"""
Django settings for Bebat Platform project.
Hệ thống quản lý sản xuất video ngắn & thương mại Bể Bạt Thủy Sản.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Load environment variables (ưu tiên config.env ở thư mục gốc hoặc .env)
for env_file in [
    BASE_DIR / ".env.local",  # key riêng của máy này (FAL_KEY...), đã nằm trong .gitignore
    BASE_DIR.parent / "config.env",
    BASE_DIR.parent / ".env",
    BASE_DIR / ".env"
]:
    if env_file.exists():
        load_dotenv(env_file, override=False)

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "THAY_GIA_TRI_CUA_BAN")
DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1")
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "*").split(",")

# Thư mục Frontend Nuxt 3 đã build tĩnh (Zero-Docker / Zero-Node Desktop Runtime)
FRONTEND_DIST_DIR = BASE_DIR.parent / "app" / "dashboard" / ".output" / "public"

CSRF_TRUSTED_ORIGINS = [
    "https://bebat-trongtrung.io.vn",
    "https://*.bebat-trongtrung.io.vn",
    "http://bebat-trongtrung.io.vn",
    "http://*.bebat-trongtrung.io.vn",
    "http://localhost:3008",
    "http://localhost:8008",
    "http://127.0.0.1:3008",
    "http://127.0.0.1:8008",
]

# Application definition
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-party apps
    "rest_framework",
    "corsheaders",

    # Local apps
    "apps.core.apps.CoreConfig",
    "apps.videos.apps.VideosConfig",
    "apps.products.apps.ProductsConfig",
    "apps.publishing.apps.PublishingConfig",
    "apps.orders.apps.OrdersConfig",
    "apps.aistudio.apps.AIStudioConfig",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "bebat.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "bebat.wsgi.application"

# Database Configuration: Mặc định 100% SQLite3 lưu trữ tại máy (Zero-Docker / Zero-Setup)
DB_ENGINE_TYPE = os.getenv("DB_ENGINE", "sqlite").lower()
if DB_ENGINE_TYPE in ("sqlite", "sqlite3"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("DB_NAME", "bebat_db"),
            "USER": os.getenv("DB_USER", "bebat_user"),
            "PASSWORD": os.getenv("DB_PASSWORD", "THAY_GIA_TRI_CUA_BAN"),
            "HOST": os.getenv("DB_HOST", "127.0.0.1"),
            "PORT": os.getenv("DB_PORT", "5433"),
            "CONN_MAX_AGE": 60,
        }
    }

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Internationalization
LANGUAGE_CODE = "vi"
TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = []

# Media files (Footage clips, audio, rendered videos)
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# CORS Configuration (Nuxt Frontend)
from corsheaders.defaults import default_headers

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3008",
    "http://127.0.0.1:3008",
]
CORS_ALLOW_ALL_ORIGINS = True  # Cho phép local dev linh hoạt
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_HEADERS = list(default_headers) + [
    "x-workspace-id",
    "x-requested-with",
]

# Cho phép upload file video dung lượng lớn (1GB)
DATA_UPLOAD_MAX_MEMORY_SIZE = 1073741824  # 1GB
FILE_UPLOAD_MAX_MEMORY_SIZE = 1073741824  # 1GB
DATA_UPLOAD_MAX_NUMBER_FIELDS = 10000

# Django REST Framework
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
    "DEFAULT_PAGINATION_CLASS": "apps.core.pagination.StandardResultsSetPagination",
    "PAGE_SIZE": 24,
}

# Celery & Redis (Port 6385)
REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6385/0")
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://127.0.0.1:6385/1")

# AI Configuration (Người dùng tự nhập API Key, Base URL & Model tùy ý qua giao diện hoặc config.env)
AI_BASE_URL = os.getenv("AI_BASE_URL", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

# 9Router Provider Configuration
USE_9ROUTER = os.getenv("USE_9ROUTER", "False").lower() in ("true", "1", "yes")
ROUTER_BASE_URL = os.getenv("ROUTER_BASE_URL", "http://localhost:20128/v1")
ROUTER_API_KEY = os.getenv("ROUTER_API_KEY", "")
ROUTER_MODEL = os.getenv("ROUTER_MODEL", "ag/claude-sonnet-4-6")
ROUTER_TTS_MODEL = os.getenv("ROUTER_TTS_MODEL", "google-tts/vi")
ROUTER_ROTATION_STRATEGY = os.getenv("ROUTER_ROTATION_STRATEGY", "failover")
_pool_raw = os.getenv("ROUTER_MODEL_POOL", "")
ROUTER_MODEL_POOL = [m.strip() for m in _pool_raw.split(",") if m.strip()]
TTS_SPEED = float(os.getenv("TTS_SPEED", "1.2"))

