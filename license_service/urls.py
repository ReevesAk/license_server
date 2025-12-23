from django.contrib import admin
from django.urls import path, include

# from . import static

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)


urlpatterns = [
    path("admin/", admin.site.urls),
    # Swagger UI endpoints documentations.
    path("v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "v1/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    # Redoc UI endpoints documentations.
    path(
        "v1/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"
    ),
    # License endpoints.
    path("v1/licenses/", include("licenses.urls")),
]
