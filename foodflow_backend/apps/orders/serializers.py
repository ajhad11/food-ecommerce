from rest_framework import serializers
from apps.orders.models import Order, OrderItem, OrderStatusHistory
from apps.restaurants.serializers import RestaurantListSerializer
from apps.accounts.serializers import UserSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            'id', 'food_item', 'item_name', 'item_price',
            'quantity', 'variant_name', 'selected_addons_summary', 'total_price'
        ]

class OrderStatusHistorySerializer(serializers.ModelSerializer):
    updated_by_name = serializers.ReadOnlyField(source='updated_by.get_full_name')

    class Meta:
        model = OrderStatusHistory
        fields = ['id', 'status', 'notes', 'updated_by_name', 'created_at']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    restaurant = RestaurantListSerializer(read_only=True)
    customer = UserSerializer(read_only=True)
    delivery_partner = UserSerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'customer', 'restaurant', 'delivery_partner',
            'status', 'delivery_address_title', 'delivery_address_text', 'delivery_phone',
            'delivery_latitude', 'delivery_longitude',
            'subtotal', 'tax_amount', 'delivery_fee', 'discount_amount', 'total_amount',
            'payment_method', 'payment_status', 'delivery_otp', 'pickup_code',
            'special_instructions', 'cancellation_reason', 'rejection_reason',
            'estimated_prep_time', 'delivered_at', 'items', 'status_history', 'created_at'
        ]

class CreateOrderSerializer(serializers.Serializer):
    address_id = serializers.IntegerField(required=True)
    payment_method = serializers.ChoiceField(choices=Order.PaymentMethod.choices, default=Order.PaymentMethod.COD)
    special_instructions = serializers.CharField(required=False, allow_blank=True, default='')

class UpdateOrderStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.Status.choices)
    notes = serializers.CharField(required=False, allow_blank=True, default='')
    prep_time = serializers.IntegerField(required=False, min_value=5, max_value=180)
    rejection_reason = serializers.CharField(required=False, allow_blank=True, default='')
    delivery_otp = serializers.CharField(required=False, allow_blank=True, max_length=6)
