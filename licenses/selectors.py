from licenses.models import LicenseKey


def get_licenses_by_email(email: str):
    return (
        LicenseKey.objects.filter(customer_email=email)
        .select_related("brand")
        .prefetch_related(
            "licenses",
            "licenses__product",
        )
        .order_by("brand__slug", "created_at")
    )
