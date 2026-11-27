from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel
from apps.restaurants.models import Restaurant
from apps.orders.models import Order

class Review(TimeStampedModel):
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='review')
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='reviews')
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=5.0)
    food_rating = models.PositiveIntegerField(default=5)
    delivery_rating = models.PositiveIntegerField(default=5)
    comment = models.TextField(blank=True)

    class Meta:
        db_table = 'foodflow_reviews'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update restaurant aggregate rating
        reviews = Review.objects.filter(restaurant=self.restaurant)
        avg = reviews.aggregate(models.Avg('rating'))['rating__avg'] or 5.0
        self.restaurant.rating = round(avg, 2)
        self.restaurant.total_ratings = reviews.count()
        self.restaurant.save(update_fields=['rating', 'total_ratings'])

    def __str__(self):
        return f"Review by {self.customer.email} for {self.restaurant.name} ({self.rating}★)"
