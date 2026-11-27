from rest_framework import serializers
from apps.deliveries.models import DeliveryPartnerProfile, DeliveryAssignment
from apps.orders.serializers import OrderSerializer
from apps.accounts.serializers import UserSerializer

class DeliveryPartnerProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = DeliveryPartnerProfile
        fields = [
            'id', 'user', 'vehicle_type', 'vehicle_number', 'license_number',
            'is_online', 'is_approved', 'current_latitude', 'current_longitude',
            'total_deliveries', 'total_earnings'
        ]

class DeliveryAssignmentSerializer(serializers.ModelSerializer):
    order = OrderSerializer(read_only=True)
    delivery_partner = UserSerializer(read_only=True)

    class Meta:
        model = DeliveryAssignment
        fields = [
            'id', 'order', 'delivery_partner', 'status',
            'accepted_at', 'picked_up_at', 'delivered_at', 'created_at'
        ]
