import secrets

from django.db import transaction
from django.utils import timezone

from licenses.models import LicenseKey, License, Activation
from .selectors import get_licenses_by_email

from products.models import Product


def generate_license_key() -> str:
    return secrets.token_urlsafe(24)


@transaction.atomic
def provision_license_key(*, brand, customer_email, licenses_data):
    """
    Creates a license key and associated licenses.
    """
    license_key = LicenseKey.objects.create(
        brand=brand,
        customer_email=customer_email,
        key=generate_license_key(),
    )

    for item in licenses_data:
        product = Product.objects.get(id=item["product_id"])

        if product.brand_id != brand.id:
            raise ValueError("Product does not belong to this brand.")

        License.objects.create(
            license_key=license_key,
            product=product,
            expires_at=item["expires_at"],
            max_seats=item.get("max_seats"),
        )

    return license_key


@transaction.atomic
def activate_license(*, product, license_key_value, instance_id):
    """
    Activates a license for a given product and instance.
    Idempotent and seat-aware.
    """

    # 1. Fetch license key
    try:
        license_key = LicenseKey.objects.get(key=license_key_value)
    except LicenseKey.DoesNotExist:
        raise ValueError("Invalid license key.")

    # 2. Fetch license for this product
    try:
        license = License.objects.select_for_update().get(
            license_key=license_key,
            product=product,
        )
    except License.DoesNotExist:
        raise ValueError("No license for this product.")

    # 3. Validate lifecycle
    if license.status != License.STATUS_VALID:
        raise ValueError("License is not active.")

    if license.expires_at < timezone.now():
        raise ValueError("License has expired.")

    # 4. Idempotency
    activation, created = Activation.objects.get_or_create(
        license=license,
        instance_id=instance_id,
    )

    if not created:
        return activation

    # 5. Seat enforcement (if enabled)
    if license.max_seats is not None:
        active_seats = license.activations.filter(deactivated_at__isnull=True).count()

        if active_seats > license.max_seats:
            raise ValueError("No available seats.")

    return activation


def get_license_key_status(*, license_key_value):
    try:
        license_key = LicenseKey.objects.prefetch_related(
            "licenses",
            "licenses__activations",
            "licenses__product",
        ).get(key=license_key_value)
    except LicenseKey.DoesNotExist:
        raise ValueError("Invalid license key.")

    now = timezone.now()
    products = []

    for license in license_key.licenses.all():
        is_expired = license.expires_at < now

        status = "expired" if is_expired else license.status

        active_seats = license.activations.filter(deactivated_at__isnull=True).count()

        products.append(
            {
                "product": license.product.slug,
                "status": status,
                "expires_at": license.expires_at,
                "seats": {
                    "max": license.max_seats,
                    "used": active_seats,
                },
            }
        )

    return {
        "license_key": license_key.key,
        "brand": license_key.brand.slug,
        "customer_email": license_key.customer_email,
        "products": products,
    }


def list_licenses_by_email(*, email):
    license_keys = get_licenses_by_email(email)

    result = []

    for lk in license_keys:
        result.append(
            {
                "brand": lk.brand.slug,
                "license_key": lk.key,
                "created_at": lk.created_at,
                "licenses": [
                    {
                        "product": lic.product.slug,
                        "status": lic.status,
                        "expires_at": lic.expires_at,
                    }
                    for lic in lk.licenses.all()
                ],
            }
        )

    return result
