from rest_framework import generics, permissions, status
from rest_framework.response import Response
from apps.settlements.models import RestaurantSettlement, DeliveryPartnerPayout
from apps.core.permissions import IsAdminRole
from rest_framework import serializers

class RestaurantSettlementSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.ReadOnlyField(source='restaurant.name')

    class Meta:
        model = RestaurantSettlement
        fields = [
            'id', 'restaurant', 'restaurant_name', 'period_start', 'period_end',
            'total_orders', 'gross_sales', 'commission_deducted', 'net_payable',
            'status', 'payment_reference', 'created_at'
        ]

class DeliveryPartnerPayoutSerializer(serializers.ModelSerializer):
    partner_name = serializers.ReadOnlyField(source='delivery_partner.get_full_name')

    class Meta:
        model = DeliveryPartnerPayout
        fields = [
            'id', 'delivery_partner', 'partner_name', 'period_start', 'period_end',
            'total_deliveries', 'total_earnings', 'status', 'payment_reference', 'created_at'
        ]

class RestaurantSettlementListView(generics.ListAPIView):
    serializer_class = RestaurantSettlementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.role == 'ADMIN':
            return RestaurantSettlement.objects.all()
        return RestaurantSettlement.objects.filter(restaurant__owner=user)

class DeliveryPayoutListView(generics.ListAPIView):
    serializer_class = DeliveryPartnerPayoutSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.role == 'ADMIN':
            return DeliveryPartnerPayout.objects.all()
        return DeliveryPartnerPayout.objects.filter(delivery_partner=user)
