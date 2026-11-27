from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from django.db.models import Q
from apps.orders.models import Order
from apps.orders.serializers import OrderSerializer, CreateOrderSerializer, UpdateOrderStatusSerializer
from apps.orders.services import OrderService
from apps.restaurants.models import Restaurant

class OrderListCreateView(generics.ListCreateAPIView):
    """Lists orders relevant to current user role or creates a new order."""
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        status_param = self.request.query_params.get('status')
        queryset = Order.objects.all()

        if user.is_superuser or getattr(user, 'role', '') == 'ADMIN':
            pass
        elif user.role == 'RESTAURANT_MANAGER':
            restaurant = Restaurant.objects.filter(Q(owner=user) | Q(staff_members__user=user)).first()
            if restaurant:
                queryset = queryset.filter(restaurant=restaurant)
            else:
                queryset = queryset.none()
        elif user.role == 'DELIVERY_PARTNER':
            queryset = queryset.filter(delivery_partner=user)
        else: # CUSTOMER
            queryset = queryset.filter(customer=user)

        if status_param:
            queryset = queryset.filter(status=status_param)

        return queryset.select_related('customer', 'restaurant', 'delivery_partner').prefetch_related('items')

    def create(self, request, *args, **kwargs):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            order = OrderService.create_order_from_cart(
                user=request.user,
                address_id=serializer.validated_data['address_id'],
                payment_method=serializer.validated_data.get('payment_method', 'COD'),
                special_instructions=serializer.validated_data.get('special_instructions', '')
            )
            return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
        except ValidationError as e:
            return Response({'detail': e.messages if hasattr(e, 'messages') else str(e)}, status=status.HTTP_400_BAD_REQUEST)

class OrderDetailView(generics.RetrieveAPIView):
    """Retrieves full details of a single order with authorization check."""
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        pk = self.kwargs.get('pk')
        user = self.request.user
        order = get_object_or_404(
            Order.objects.select_related('customer', 'restaurant', 'delivery_partner').prefetch_related('items', 'status_history'),
            pk=pk
        )
        # Authorization check
        is_admin = user.is_superuser or user.role == 'ADMIN'
        is_customer = order.customer == user
        is_restaurant = order.restaurant.owner == user or order.restaurant.staff_members.filter(user=user).exists()
        is_driver = order.delivery_partner == user

        if not (is_admin or is_customer or is_restaurant or is_driver):
            self.permission_denied(self.request, message="You do not have permission to view this order.")

        return order

class CancelOrderView(APIView):
    """Allows customer or admin to cancel an order while in PENDING status."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        reason = request.data.get('reason', 'Cancelled by user')
        try:
            OrderService.transition_order_status(
                order=order,
                target_status=Order.Status.CANCELLED,
                user=request.user,
                notes=reason
            )
            return Response({'success': True, 'message': 'Order cancelled successfully', 'order': OrderSerializer(order).data})
        except ValidationError as e:
            return Response({'detail': e.messages if hasattr(e, 'messages') else str(e)}, status=status.HTTP_400_BAD_REQUEST)

class RestaurantOrderStatusUpdateView(APIView):
    """Allows restaurant manager to update order status (accept, reject, preparing, ready)."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        serializer = UpdateOrderStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        target_status = serializer.validated_data['status']
        notes = serializer.validated_data.get('notes', '')
        prep_time = serializer.validated_data.get('prep_time')
        rejection_reason = serializer.validated_data.get('rejection_reason', '')

        try:
            OrderService.transition_order_status(
                order=order,
                target_status=target_status,
                user=request.user,
                notes=notes,
                prep_time=prep_time,
                rejection_reason=rejection_reason
            )
            return Response({'success': True, 'order': OrderSerializer(order).data})
        except ValidationError as e:
            return Response({'detail': e.messages if hasattr(e, 'messages') else str(e)}, status=status.HTTP_400_BAD_REQUEST)
