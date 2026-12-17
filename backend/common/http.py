import logging
from collections.abc import Callable
from typing import Any
from uuid import UUID, uuid4

from django.http import HttpRequest, HttpResponse, JsonResponse
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .logging import request_id

logger = logging.getLogger(__name__)


class RequestIDMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        try:
            identifier = UUID(request.headers.get("X-Request-ID", ""))
        except ValueError:
            identifier = uuid4()
        token = request_id.set(str(identifier))
        try:
            response = self.get_response(request)
            response["X-Request-ID"] = str(identifier)
            route = request.resolver_match.url_name if request.resolver_match else None
            logger.info("%s %s %d", request.method, route or "unmatched", response.status_code)
            return response
        finally:
            request_id.reset(token)


def error(code: str, message: str, details: object = None) -> dict[str, object]:
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details if details is not None else {},
            "request_id": request_id.get(),
        }
    }


def api_exception(exc: Exception, context: dict[str, Any]) -> Response | None:
    response = exception_handler(exc, context)
    if response is None:
        return None  # Django logs the failure and calls the sanitized 500 handler.
    if isinstance(exc, ValidationError):
        response.data = error("VALIDATION_ERROR", "The submitted data is invalid.", response.data)
    else:
        detail = response.data.get("detail") if isinstance(response.data, dict) else None
        code = getattr(detail, "code", "request_error")
        response.data = error(str(code).upper(), str(detail or "Request failed."))
    return response


def bad_request(request: HttpRequest, exception: Exception) -> JsonResponse:
    return JsonResponse(error("BAD_REQUEST", "Invalid request."), status=400)


def forbidden(request: HttpRequest, exception: Exception) -> JsonResponse:
    return JsonResponse(error("FORBIDDEN", "Access denied."), status=403)


def missing(request: HttpRequest, exception: Exception) -> JsonResponse:
    return JsonResponse(error("NOT_FOUND", "Resource not found."), status=404)


def failed(request: HttpRequest) -> JsonResponse:
    return JsonResponse(error("INTERNAL_ERROR", "Request failed."), status=500)
