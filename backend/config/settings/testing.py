from secrets import token_urlsafe

from .base import *  # noqa: F403
from .base import env

SECRET_KEY = token_urlsafe(64)
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
if not env.bool("TEST_POSTGRES", default=False):
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
CELERY_TASK_ALWAYS_EAGER = not env.bool("RUN_INFRA_TESTS", default=False)
CELERY_TASK_EAGER_PROPAGATES = True
