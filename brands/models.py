from django.db import models


class Brand(models.Model):
    name = models.CharField(max_length=255, unique=True)
    website = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.name
