from rest_framework import serializers


class LicenseItemSerializer(serializers.Serializer):
    product_id = serializers.UUIDField()
    expires_at = serializers.DateTimeField()
    max_seats = serializers.IntegerField(required=False, min_value=1)


class ProvisionLicenseSerializer(serializers.Serializer):
    customer_email = serializers.EmailField()
    licenses = LicenseItemSerializer(many=True)

    def validate_licenses(self, value):
        if not value:
            raise serializers.ValidationError("At least one license is required.")
        return value


class ActivateLicenseSerializer(serializers.Serializer):
    license_key = serializers.CharField()
    instance_id = serializers.CharField(max_length=255)


class LicenseProductStatusSerializer(serializers.Serializer):
    product = serializers.CharField()
    status = serializers.CharField()
    expires_at = serializers.DateTimeField()
    seats = serializers.DictField()
