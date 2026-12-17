from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from common.models import TimestampedModel, UUIDModel
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _


def validate_timezone(value: str) -> None:
    try:
        ZoneInfo(value)
    except (ValueError, ZoneInfoNotFoundError) as exc:
        raise ValidationError("Unknown time zone.") from exc


class User(UUIDModel, TimestampedModel, AbstractUser):
    """Django's is_active controls login status. Identity checks belong to citizenship."""

    preferred_language = models.CharField(max_length=2, choices=settings.LANGUAGES, default="fa")
    timezone = models.CharField(max_length=64, default="UTC", validators=[validate_timezone])

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(preferred_language__in=["en", "fa"]),
                name="accounts_supported_language",
            ),
        ]
