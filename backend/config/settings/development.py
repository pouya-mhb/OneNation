from secrets import token_urlsafe

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403
from .base import env

if env("APP_ENV", default="development") == "production":
    raise ImproperlyConfigured("Select config.settings.production for production.")

SECRET_KEY = env("DJANGO_SECRET_KEY", default="")
if SECRET_KEY in ("", "CHANGE_ME"):
    SECRET_KEY = token_urlsafe(64)
DEBUG = env.bool("DJANGO_DEBUG", default=False)
