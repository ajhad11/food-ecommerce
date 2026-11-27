from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status, generics
from django.db.models import Sum, Count, Q
from django.contrib.auth import get_user_model
from apps.orders.models import Order
from apps.restaurants.models import Restaurant
from apps.deliveries.models import DeliveryPartnerProfile
from apps.core.permissions import IsAdminRole
from apps.accounts.serializers import UserSerializer
from apps.restaurants.serializers import RestaurantListSerializer
from apps.orders.serializers import OrderSerializer

User = get_user_model()

class AdminDashboardMetricsView(APIView):
    """Provides consolidated platform metrics for the administrator."""
    permission_classes = [IsAdminRole]

    def get(self, request):
        total_orders = Order.objects.count()
        completed_orders = Order.objects.filter(status=Order.Status.DELIVERED)
        cancelled_orders = Order.objects.filter(status=Order.Status.CANCELLED).count()

        gross_order_value = completed_orders.aggregate(total=Sum('total_amount'))['total'] or 0
        platform_commission = completed_orders.aggregate(total=Sum('commission_amount'))['total'] or 0
        restaurant_settlements = completed_orders.aggregate(total=Sum('restaurant_net_payout'))['total'] or 0
        delivery_partner_earnings = completed_orders.aggregate(total=Sum('delivery_partner_earning'))['total'] or 0

        active_restaurants = Restaurant.objects.filter(is_active=True, is_approved=True).count()
        pending_restaurant_approvals = Restaurant.objects.filter(is_approved=False).count()

        registered_customers = User.objects.filter(role=User.Role.CUSTOMER).count()
        active_delivery_partners = DeliveryPartnerProfile.objects.filter(is_online=True).count()

        recent_orders = Order.objects.select_related('customer', 'restaurant').order_by('-created_at')[:10]

        return Response({
            'success': True,
            'metrics': {
                'total_orders': total_orders,
                'cancelled_orders': cancelled_orders,
                'gross_order_value': float(gross_order_value),
                'platform_commission': float(platform_commission),
                'restaurant_settlements': float(restaurant_settlements),
                'delivery_partner_earnings': float(delivery_partner_earnings),
                'active_restaurants': active_restaurants,
                'pending_restaurant_approvals': pending_restaurant_approvals,
                'registered_customers': registered_customers,
                'active_delivery_partners': active_delivery_partners,
            },
            'recent_orders': OrderSerializer(recent_orders, many=True).data
        })

class AdminApproveRestaurantView(APIView):
    """Allows admin to approve or reject a restaurant application."""
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        try:
            restaurant = Restaurant.objects.get(pk=pk)
            approved = request.data.get('approved', True)
            restaurant.is_approved = approved
            restaurant.save(update_fields=['is_approved'])
            return Response({
                'success': True,
                'message': f"Restaurant '{restaurant.name}' has been {'approved' if approved else 'disapproved'}.",
                'restaurant': RestaurantListSerializer(restaurant).data
            })
        except Restaurant.DoesNotExist:
            return Response({'detail': 'Restaurant not found'}, status=status.HTTP_404_NOT_FOUND)

class AdminUserManagementView(generics.ListAPIView):
    """Allows admin to list and search platform users."""
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole]

    def get_queryset(self):
        queryset = User.objects.all().order_by('-date_joined')
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(email__icontains=search) |
                Q(username__icontains=search) |
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search)
            )
        return queryset

class AdminToggleUserStatusView(APIView):
    """Allows admin to suspend/reactivate a user account."""
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
            user.is_active = not user.is_active
            user.save(update_fields=['is_active'])
            return Response({
                'success': True,
                'is_active': user.is_active,
                'message': f"User account has been {'activated' if user.is_active else 'suspended'}."
            })
        except User.DoesNotExist:
            return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
