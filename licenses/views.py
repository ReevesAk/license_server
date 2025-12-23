from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from licenses.serializers import ProvisionLicenseSerializer, ActivateLicenseSerializer
from licenses.services import activate_license
from licenses.services import provision_license_key, get_license_key_status
from licenses.services import list_licenses_by_email


class ProvisionLicenseView(APIView):
    """
    Brand-facing endpoint to provision a license key and licenses.
    """

    def post(self, request):
        serializer = ProvisionLicenseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        license_key = provision_license_key(
            brand=request.brand,  # injected by auth
            customer_email=serializer.validated_data["customer_email"],
            licenses_data=serializer.validated_data["licenses"],
        )

        return Response(
            {
                "license_key": license_key.key,
                "licenses": [
                    {
                        "product": license.product.slug,
                        "expires_at": license.expires_at,
                        "status": license.status,
                    }
                    for license in license_key.licenses.all()
                ],
            },
            status=status.HTTP_201_CREATED,
        )


class ActivateLicenseView(APIView):
    """
    Product-facing endpoint to activate a license.
    """

    def post(self, request):
        serializer = ActivateLicenseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        activation = activate_license(
            product=request.product,
            license_key_value=serializer.validated_data["license_key"],
            instance_id=serializer.validated_data["instance_id"],
        )

        license = activation.license

        return Response(
            {
                "status": "active",
                "product": license.product.slug,
                "expires_at": license.expires_at,
                "instance_id": activation.instance_id,
                "seats": {
                    "max": license.max_seats,
                    "used": license.activations.filter(
                        deactivated_at__isnull=True
                    ).count(),
                },
            },
            status=status.HTTP_200_OK,
        )


class LicenseStatusView(APIView):
    """
    Returns license key status and entitlements.
    """

    def get(self, request, license_key):
        data = get_license_key_status(license_key_value=license_key)

        return Response(data, status=status.HTTP_200_OK)


class LicensesByEmailView(APIView):
    """
    Brand-only endpoint to list all licenses for a customer email.
    """

    def get(self, request):
        email = request.query_params.get("email")

        if not email:
            return Response(
                {"detail": "email query parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = list_licenses_by_email(email=email)

        return Response(
            {
                "email": email,
                "results": data,
            },
            status=status.HTTP_200_OK,
        )
