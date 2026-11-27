from django.contrib import admin
from apps.reviews.models import Review

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('restaurant', 'customer', 'rating', 'food_rating', 'delivery_rating', 'created_at')
    list_filter = ('rating', 'restaurant')
    search_fields = ('restaurant__name', 'customer__email', 'comment')
