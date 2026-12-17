from common.views import Health, Index, Ready, SystemInfo
from django.conf import settings
from django.contrib.staticfiles.views import serve
from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

handler400 = "common.http.bad_request"
handler403 = "common.http.forbidden"
handler404 = "common.http.missing"
handler500 = "common.http.failed"

urlpatterns = [
    path("api/v1/", Index.as_view(), name="index"),
    path("api/v1/health/", Health.as_view(), name="health"),
    path("api/v1/ready/", Ready.as_view(), name="ready"),
    path("api/v1/system/info/", SystemInfo.as_view(), name="info"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]
if settings.SETTINGS_MODULE == "config.settings.development":
    urlpatterns.append(path("static/<path:path>", serve, {"insecure": True}))
