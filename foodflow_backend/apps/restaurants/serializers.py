from rest_framework import serializers
from apps.restaurants.models import Restaurant, RestaurantStaff

class RestaurantListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = [
            'id', 'name', 'description', 'logo', 'banner_image',
            'cuisine_type', 'address', 'phone_number', 'opening_time', 'closing_time',
            'is_active', 'is_approved', 'estimated_delivery_time', 'cost_for_two',
            'rating', 'total_ratings', 'latitude', 'longitude'
        ]

class RestaurantStaffSerializer(serializers.ModelSerializer):
    user_email = serializers.ReadOnlyField(source='user.email')
    user_name = serializers.ReadOnlyField(source='user.get_full_name')

    class Meta:
        model = RestaurantStaff
        fields = ['id', 'restaurant', 'user', 'user_email', 'user_name', 'role']
