from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel

class Restaurant(TimeStampedModel):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='owned_restaurants')
    name = models.CharField(max_length=255, db_index=True)
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='restaurant_logos/', null=True, blank=True)
    banner_image = models.ImageField(upload_to='restaurant_banners/', null=True, blank=True)
    cuisine_type = models.CharField(max_length=150, help_text="Comma-separated cuisines, e.g. Indian, Burger, Chinese")
    address = models.TextField()
    phone_number = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    opening_time = models.TimeField(default='09:00:00')
    closing_time = models.TimeField(default='23:00:00')
    is_active = models.BooleanField(default=True)
    is_approved = models.BooleanField(default=False, db_index=True)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=15.00, help_text="Commission percentage, e.g. 15.00")
    estimated_delivery_time = models.PositiveIntegerField(default=30, help_text="Estimated minutes")
    cost_for_two = models.DecimalField(max_digits=8, decimal_places=2, default=300.00)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=4.5)
    total_ratings = models.PositiveIntegerField(default=0)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    class Meta:
        db_table = 'foodflow_restaurants'
        ordering = ['-rating', '-created_at']

    def __str__(self):
        return self.name

class RestaurantStaff(TimeStampedModel):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='staff_members')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='restaurant_staff')
    role = models.CharField(max_length=50, default='MANAGER')

    class Meta:
        db_table = 'foodflow_restaurant_staff'
        unique_together = ('restaurant', 'user')

    def __str__(self):
        return f"{self.user.email} - {self.restaurant.name} ({self.role})"
