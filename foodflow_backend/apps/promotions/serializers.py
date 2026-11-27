from rest_framework import serializers, generics, permissions, status
from rest_framework.response import Response
from apps.promotions.models import Coupon

class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = [
            'id', 'code', 'description', 'discount_percentage',
            'flat_discount', 'max_discount', 'min_order_value', 'valid_until', 'is_active'
        ]

class CouponListView(generics.ListAPIView):
    """Lists currently active coupons for customers."""
    serializer_class = CouponSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Coupon.objects.filter(is_active=True)
