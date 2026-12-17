from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403
from .base import ALLOWED_HOSTS, CORS_ALLOWED_ORIGINS, CSRF_TRUSTED_ORIGINS, env

for key in (
    "DJANGO_SECRET_KEY",
    "DJANGO_ALLOWED_HOSTS",
    "POSTGRES_DB",
    "POSTGRES_USER",
    "POSTGRES_PASSWORD",
    "POSTGRES_HOST",
    "REDIS_URL",
    "CELERY_BROKER_URL",
    "CELERY_RESULT_BACKEND",
):
    if env(key, default="").strip() in ("", "CHANGE_ME"):
        raise ImproperlyConfigured(f"Missing production setting {key}")

SECRET_KEY = env("DJANGO_SECRET_KEY")
if len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 5 or SECRET_KEY.startswith("django-insecure-"):
    raise ImproperlyConfigured("Use a strong production secret.")
if not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS or env("APP_ENV") != "production":
    raise ImproperlyConfigured("Set production hosts and APP_ENV.")
if env.bool("DJANGO_DEBUG", default=False):
    raise ImproperlyConfigured("Disable debugging in production.")
for key in ("REDIS_URL", "CELERY_BROKER_URL", "CELERY_RESULT_BACKEND"):
    if not env(key).startswith("rediss://"):
        raise ImproperlyConfigured(f"Use TLS for {key}.")
if any(not origin.startswith("https://") for origin in CORS_ALLOWED_ORIGINS + CSRF_TRUSTED_ORIGINS):
    raise ImproperlyConfigured("Use HTTPS origins.")
SECURE_SSL_REDIRECT = SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
DATABASES["default"]["OPTIONS"]["sslmode"] = "verify-full"  # noqa: F405
