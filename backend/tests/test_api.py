from unittest.mock import patch
from uuid import UUID, uuid4

import pytest
from common.http import api_exception
from django.db import OperationalError
from redis.exceptions import ConnectionError as RedisConnectionError
from rest_framework.exceptions import ValidationError


def test_liveness_never_requires_database_or_redis(client):
    identifier = str(uuid4())
    response = client.get("/api/v1/health/", HTTP_X_REQUEST_ID=identifier)
    assert response.json() == {"status": "ok"}
    assert response["X-Request-ID"] == identifier
    assert UUID(client.get("/api/v1/", HTTP_X_REQUEST_ID="unsafe")["X-Request-ID"])
    info = client.get("/api/v1/system/info/").json()
    assert set(info) == {"name", "version", "modules"}
    assert set(info["modules"]) == {"simulation", "research"}


@pytest.mark.django_db
def test_readiness_with_mocked_redis(client):
    with patch("common.checks.redis_client") as redis:
        redis.return_value.__enter__.return_value.exists.return_value = 0
        response = client.get("/api/v1/ready/")
    assert response.status_code == 200
    assert response.json()["checks"] == {"database": True, "redis": True, "worker": None}


@pytest.mark.django_db
@pytest.mark.parametrize("offline", ["database", "redis"])
def test_failed_dependency_returns_safe_503(client, offline):
    with patch("common.checks.connection") as db, patch("common.checks.redis_client") as redis:
        db.cursor.return_value.__enter__.return_value.fetchone.return_value = (1,)
        if offline == "database":
            db.cursor.side_effect = OperationalError("private connection details")
        else:
            redis.side_effect = RedisConnectionError("private connection details")
        response = client.get("/api/v1/ready/")
    assert response.status_code == 503
    error = response.json()["error"]
    assert error["code"] == "NOT_READY" and error["details"][offline] is False
    assert error["request_id"] == response["X-Request-ID"]
    assert b"private" not in response.content


@pytest.mark.parametrize(
    ("method", "path", "expected"),
    [("post", "/api/v1/health/", 405), ("get", "/api/v1/missing/", 404)],
)
def test_error_contract(client, method, path, expected):
    response = getattr(client, method)(path)
    assert response.status_code == expected
    error = response.json()["error"]
    assert set(error) == {"message", "code", "details", "request_id"}
    assert error["request_id"] == response["X-Request-ID"]


def test_validation_error():
    response = api_exception(ValidationError({"seed": "invalid"}), {})
    assert response.data["error"]["code"] == "VALIDATION_ERROR"
    assert response.data["error"]["details"] == {"seed": "invalid"}


def test_openapi_and_swagger(client):
    schema = client.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
    assert schema.status_code == 200
    assert "/api/v1/ready/" in schema.json()["paths"]
    docs = client.get("/api/docs/")
    assert docs.status_code == 200 and b"SwaggerUIBundle" in docs.content


def test_no_tracebacks(client):
    client.raise_request_exception = False
    with patch("common.views.dependencies", side_effect=RuntimeError("private detail")):
        response = client.get("/api/v1/ready/")
    assert response.status_code == 500 and b"private detail" not in response.content
    assert response.json()["error"]["request_id"] == response["X-Request-ID"]
