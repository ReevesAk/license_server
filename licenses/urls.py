from django.urls import path
from licenses.views import (
    ProvisionLicenseView,
    ActivateLicenseView,
    LicenseStatusView,
    LicensesByEmailView,
)

urlpatterns = [
    path("license-keys/", ProvisionLicenseView.as_view(), name="provision_license_key"),
    path("activate/", ActivateLicenseView.as_view(), name="activate"),
    path("<str:license_key>/", LicenseStatusView.as_view(), name="license_key_status"),
    path("view", LicensesByEmailView.as_view(), name="licenses_by_email"),
]
