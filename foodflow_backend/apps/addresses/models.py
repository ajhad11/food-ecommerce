from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel

class Address(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='addresses')
    title = models.CharField(max_length=50, default='Home', help_text="e.g. Home, Work, Gym")
    house_flat = models.CharField(max_length=100)
    street_area = models.CharField(max_length=255)
    landmark = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, default='Downtown')
    postal_code = models.CharField(max_length=20)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = 'foodflow_addresses'
        ordering = ['-is_default', '-created_at']

    def save(self, *args, **kwargs):
        if self.is_default:
            # Clear default from other addresses for this user
            Address.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)

    @property
    def formatted_address(self):
        parts = [self.house_flat, self.street_area, self.landmark, self.city, self.postal_code]
        return ", ".join([p for p in parts if p])

    def __str__(self):
        return f"{self.title}: {self.house_flat}, {self.street_area}"
