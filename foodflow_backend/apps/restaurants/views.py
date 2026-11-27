from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q, Sum, Count
from django.utils import timezone
from apps.restaurants.models import Restaurant, RestaurantStaff
from apps.restaurants.serializers import RestaurantListSerializer
from apps.menu.serializers import RestaurantDetailWithMenuSerializer
from apps.core.permissions import IsRestaurantManager

class RestaurantListView(generics.ListAPIView):
    """Lists approved active restaurants with search and filtering."""
    serializer_class = RestaurantListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Restaurant.objects.filter(is_active=True, is_approved=True)

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(cuisine_type__icontains=search) |
                Q(description__icontains=search) |
                Q(food_items__name__icontains=search)
            ).distinct()

        cuisine = self.request.query_params.get('cuisine')
        if cuisine:
            queryset = queryset.filter(cuisine_type__icontains=cuisine)

        sort_by = self.request.query_params.get('sort_by')
        if sort_by == 'rating':
            queryset = queryset.order_by('-rating')
        elif sort_by == 'delivery_time':
            queryset = queryset.order_by('estimated_delivery_time')
        elif sort_by == 'cost_low':
            queryset = queryset.order_by('cost_for_two')
        elif sort_by == 'cost_high':
            queryset = queryset.order_by('-cost_for_two')

        return queryset

class RestaurantDetailView(generics.RetrieveAPIView):
    """Retrieves full restaurant details along with menu categories and items."""
    queryset = Restaurant.objects.filter(is_active=True)
    serializer_class = RestaurantDetailWithMenuSerializer
    permission_classes = [permissions.AllowAny]

class RestaurantRegisterView(generics.CreateAPIView):
    """Allows a restaurant manager to submit a restaurant registration."""
    serializer_class = RestaurantListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        user = self.request.user
        if user.role != 'RESTAURANT_MANAGER' and user.role != 'ADMIN':
            user.role = 'RESTAURANT_MANAGER'
            user.save()
        restaurant = serializer.save(owner=user, is_approved=False)
        RestaurantStaff.objects.create(restaurant=restaurant, user=user, role='MANAGER')

class RestaurantManagerDashboardView(APIView):
    """Returns real operational and sales metrics for the manager's restaurant."""
    permission_classes = [IsRestaurantManager]

    def get(self, request):
        user = request.user
        # Find restaurant owned or staffed by user
        restaurant = Restaurant.objects.filter(Q(owner=user) | Q(staff_members__user=user)).first()
        if not restaurant:
            return Response({'detail': 'No restaurant found for current manager.'}, status=status.HTTP_404_NOT_FOUND)

        from apps.orders.models import Order
        today = timezone.now().date()
        today_orders = Order.objects.filter(restaurant=restaurant, created_at__date=today)

        orders_today_count = today_orders.count()
        sales_today = today_orders.exclude(status='CANCELLED').aggregate(total=Sum('total_amount'))['total'] or 0

        pending_orders = Order.objects.filter(restaurant=restaurant, status='PENDING').count()
        preparing_orders = Order.objects.filter(restaurant=restaurant, status='PREPARING').count()
        ready_orders = Order.objects.filter(restaurant=restaurant, status='READY_FOR_PICKUP').count()
        completed_orders = Order.objects.filter(restaurant=restaurant, status='DELIVERED').count()

        # Popular food items
        from apps.orders.models import OrderItem
        popular_items = (
            OrderItem.objects.filter(order__restaurant=restaurant)
            .values('item_name')
            .annotate(total_qty=Sum('quantity'))
            .order_by('-total_qty')[:5]
        )

        return Response({
            'success': True,
            'restaurant': RestaurantListSerializer(restaurant).data,
            'metrics': {
                'orders_today': orders_today_count,
                'sales_today': float(sales_today),
                'pending_orders': pending_orders,
                'preparing_orders': preparing_orders,
                'ready_orders': ready_orders,
                'completed_orders': completed_orders,
                'popular_items': list(popular_items),
            }
        }, status=status.HTTP_200_OK)
