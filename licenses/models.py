from django.db import models
from users.models import User
from products.models import Product


class LicenseKey(models.Model):
    key = models.CharField(max_length=255, unique=True)
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="license_keys"
    )
    created_at = models.DateTimeField(auto_now_add=True)


class License(models.Model):
    STATUS_CHOICES = [
        ("valid", "Valid"),
        ("suspended", "Suspended"),
        ("cancelled", "Cancelled"),
    ]

    license_key = models.ForeignKey(
        LicenseKey, on_delete=models.CASCADE, related_name="licenses"
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="valid")
    expires_at = models.DateTimeField()


class Activation(models.Model):
    license = models.ForeignKey(
        License, on_delete=models.CASCADE, related_name="activations"
    )
    instance_identifier = models.CharField(
        max_length=255
    )  # e.g., site URL, host, machine ID
    activated_at = models.DateTimeField(auto_now_add=True)
    deactivated_at = models.DateTimeField(null=True, blank=True)
