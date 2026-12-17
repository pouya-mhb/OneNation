from importlib.metadata import version

from django.conf import settings
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .checks import dependencies
from .http import error


class PublicView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []


class Index(PublicView):
    @extend_schema(
        responses=inline_serializer(
            "Index",
            {
                "version": serializers.CharField(),
                "links": serializers.DictField(child=serializers.CharField()),
            },
        )
    )
    def get(self, request: Request) -> Response:
        return Response(
            {
                "version": "v1",
                "links": {
                    "health": "/api/v1/health/",
                    "ready": "/api/v1/ready/",
                    "info": "/api/v1/system/info/",
                    "docs": "/api/docs/",
                    "schema": "/api/schema/",
                },
            }
        )


class Health(PublicView):
    @extend_schema(responses=inline_serializer("Health", {"status": serializers.CharField()}))
    def get(self, request: Request) -> Response:
        return Response({"status": "ok"})


class ChecksSerializer(serializers.Serializer[dict[str, bool | None]]):
    database = serializers.BooleanField()
    redis = serializers.BooleanField()
    worker = serializers.BooleanField(allow_null=True)


class Ready(PublicView):
    @extend_schema(
        responses={
            200: inline_serializer(
                "Ready", {"status": serializers.CharField(), "checks": ChecksSerializer()}
            ),
            503: inline_serializer(
                "Unavailable",
                {
                    "error": inline_serializer(
                        "DependencyError",
                        {
                            "code": serializers.CharField(),
                            "message": serializers.CharField(),
                            "details": ChecksSerializer(),
                            "request_id": serializers.UUIDField(),
                        },
                    )
                },
            ),
        }
    )
    def get(self, request: Request) -> Response:
        checks = dependencies()
        if not (checks["database"] and checks["redis"]):
            return Response(
                error("NOT_READY", "Required services are unavailable.", checks), status=503
            )
        return Response({"status": "ready", "checks": checks})


class SystemInfo(PublicView):
    @extend_schema(
        responses=inline_serializer(
            "SystemInfo",
            {
                "name": serializers.CharField(),
                "version": serializers.CharField(),
                "modules": serializers.DictField(child=serializers.CharField()),
            },
        )
    )
    def get(self, request: Request) -> Response:
        return Response(
            {
                "name": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "modules": {
                    "simulation": version("onenation-sim"),
                    "research": version("onenation-research"),
                },
            }
        )
