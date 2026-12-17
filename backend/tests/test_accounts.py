from uuid import UUID

import pytest
from django.apps import apps
from django.core.exceptions import ValidationError
from django.db import connection


def test_initialized():
    assert apps.ready
    assert apps.get_model("accounts", "User")._meta.label == "accounts.User"


@pytest.mark.django_db
def test_database(settings):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        assert cursor.fetchone() == (1,)
    if settings.DATABASES["default"]["ENGINE"].endswith("postgresql"):
        assert connection.vendor == "postgresql"


@pytest.mark.django_db
def test_authentication_is_not_eligibility(django_user_model):
    user = django_user_model.objects.create_user(
        username="synthetic",
        email="example@example.invalid",
        password="test-only",
        timezone="Asia/Tehran",
    )
    user.full_clean()
    assert isinstance(user.pk, UUID)
    assert user.check_password("test-only") and user.password != "test-only"
    assert user.preferred_language == "fa" and user.is_active
    assert user.created_at and user.updated_at
    assert not user.is_staff and not hasattr(user, "voting_power")
    assert django_user_model().pk != user.pk
    user.timezone = "not/a/timezone"
    with pytest.raises(ValidationError):
        user.full_clean()
