from rest_framework import serializers
from decimal import Decimal
from apps.carts.models import Cart, CartItem
from apps.menu.serializers import FoodItemSerializer, FoodVariantSerializer, FoodAddonSerializer
from apps.restaurants.serializers import RestaurantListSerializer
from apps.promotions.serializers import CouponSerializer

class CartItemSerializer(serializers.ModelSerializer):
    food_item = FoodItemSerializer(read_only=True)
    variant = FoodVariantSerializer(read_only=True)
    selected_addons = FoodAddonSerializer(many=True, read_only=True)
    unit_price = serializers.SerializerMethodField()
    item_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            'id', 'food_item', 'variant', 'selected_addons',
            'quantity', 'notes', 'unit_price', 'item_total'
        ]

    def get_unit_price(self, obj):
        return float(obj.calculate_unit_price())

    def get_item_total(self, obj):
        return float(obj.calculate_total())

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    restaurant = RestaurantListSerializer(read_only=True)
    coupon = CouponSerializer(read_only=True)
    item_count = serializers.SerializerMethodField()
    subtotal = serializers.SerializerMethodField()
    delivery_fee = serializers.SerializerMethodField()
    tax_amount = serializers.SerializerMethodField()
    discount_amount = serializers.SerializerMethodField()
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = [
            'id', 'restaurant', 'items', 'item_count', 'special_instructions',
            'coupon', 'subtotal', 'delivery_fee', 'tax_amount', 'discount_amount',
            'total_amount'
        ]

    def get_item_count(self, obj):
        return sum(item.quantity for item in obj.items.all())

    def get_subtotal(self, obj):
        return float(obj.calculate_subtotal())

    def get_delivery_fee(self, obj):
        subtotal = obj.calculate_subtotal()
        if subtotal == 0:
            return 0.0
        # Delivery fee: ₹40, or free if subtotal > ₹500
        return 0.0 if subtotal >= Decimal('500.00') else 40.0

    def get_tax_amount(self, obj):
        subtotal = obj.calculate_subtotal()
        # 5% GST
        tax = (subtotal * Decimal('0.05')).quantize(Decimal('0.01'))
        return float(tax)

    def get_discount_amount(self, obj):
        if not obj.coupon:
            return 0.0
        subtotal = obj.calculate_subtotal()
        is_valid, _ = obj.coupon.is_valid_for(obj.user, subtotal)
        if not is_valid:
            return 0.0
        return float(obj.coupon.calculate_discount(subtotal))

    def get_total_amount(self, obj):
        subtotal = obj.calculate_subtotal()
        if subtotal == 0:
            return 0.0
        delivery_fee = Decimal(str(self.get_delivery_fee(obj)))
        tax = (subtotal * Decimal('0.05')).quantize(Decimal('0.01'))
        discount = Decimal(str(self.get_discount_amount(obj)))
        total = max(Decimal('0.00'), subtotal + delivery_fee + tax - discount)
        return float(total)
