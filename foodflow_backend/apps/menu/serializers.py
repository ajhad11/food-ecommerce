from rest_framework import serializers
from apps.menu.models import MenuCategory, FoodItem, FoodVariant, FoodAddon
from apps.restaurants.serializers import RestaurantListSerializer

class FoodVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodVariant
        fields = ['id', 'name', 'price']

class FoodAddonSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodAddon
        fields = ['id', 'name', 'price']

class FoodItemSerializer(serializers.ModelSerializer):
    variants = FoodVariantSerializer(many=True, read_only=True)
    addons = FoodAddonSerializer(many=True, read_only=True)
    restaurant_name = serializers.ReadOnlyField(source='restaurant.name')
    category_name = serializers.ReadOnlyField(source='category.name')
    current_price = serializers.ReadOnlyField()

    class Meta:
        model = FoodItem
        fields = [
            'id', 'restaurant', 'restaurant_name', 'category', 'category_name',
            'name', 'description', 'price', 'discount_price', 'current_price',
            'image', 'is_veg', 'is_available', 'preparation_time', 'is_recommended',
            'rating', 'variants', 'addons'
        ]

class MenuCategorySerializer(serializers.ModelSerializer):
    items = FoodItemSerializer(many=True, read_only=True)

    class Meta:
        model = MenuCategory
        fields = ['id', 'restaurant', 'name', 'description', 'display_order', 'items']

class RestaurantDetailWithMenuSerializer(RestaurantListSerializer):
    categories = MenuCategorySerializer(many=True, read_only=True)
    food_items = FoodItemSerializer(many=True, read_only=True)

    class Meta(RestaurantListSerializer.Meta):
        fields = RestaurantListSerializer.Meta.fields + ['categories', 'food_items']
