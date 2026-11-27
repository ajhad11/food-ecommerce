from rest_framework import generics, permissions, status
from rest_framework.response import Response
from apps.promotions.models import Coupon
from apps.promotions.serializers import CouponSerializer

class CouponListView(generics.ListAPIView):
    """Lists currently active coupons for customers."""
    serializer_class = CouponSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Coupon.objects.filter(is_active=True)
