from rest_framework import permissions, status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Sum, Count
from django.core.exceptions import ValidationError
from datetime import timedelta
from apps.deliveries.models import DeliveryPartnerProfile, DeliveryAssignment
from apps.deliveries.serializers import DeliveryPartnerProfileSerializer, DeliveryAssignmentSerializer
from apps.orders.models import Order
from apps.orders.serializers import OrderSerializer
from apps.orders.services import OrderService
from apps.core.permissions import IsDeliveryPartner

def get_or_create_delivery_profile(user):
    profile, _ = DeliveryPartnerProfile.objects.get_or_create(user=user)
    return profile

class DeliveryDashboardView(APIView):
    """Returns live metrics, status, and earnings for the logged-in delivery partner."""
    permission_classes = [IsDeliveryPartner]

    def get(self, request):
        profile = get_or_create_delivery_profile(request.user)
        user = request.user

        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())

        today_orders = Order.objects.filter(delivery_partner=user, status=Order.Status.DELIVERED, delivered_at__date=today)
        weekly_orders = Order.objects.filter(delivery_partner=user, status=Order.Status.DELIVERED, delivered_at__date__gte=week_start)

        today_earnings = today_orders.aggregate(total=Sum('delivery_partner_earning'))['total'] or 0
        weekly_earnings = weekly_orders.aggregate(total=Sum('delivery_partner_earning'))['total'] or 0

        active_orders_count = Order.objects.filter(
            delivery_partner=user,
            status__in=[Order.Status.READY_FOR_PICKUP, Order.Status.PICKED_UP, Order.Status.OUT_FOR_DELIVERY]
        ).count()

        completed_count = Order.objects.filter(delivery_partner=user, status=Order.Status.DELIVERED).count()

        return Response({
            'success': True,
            'profile': DeliveryPartnerProfileSerializer(profile).data,
            'metrics': {
                'is_online': profile.is_online,
                'is_approved': profile.is_approved,
                'active_deliveries': active_orders_count,
                'completed_deliveries': completed_count,
                'today_earnings': float(today_earnings),
                'weekly_earnings': float(weekly_earnings),
            }
        })

class ToggleAvailabilityView(APIView):
    """Toggles online/offline availability for delivery partner."""
    permission_classes = [IsDeliveryPartner]

    def post(self, request):
        profile = get_or_create_delivery_profile(request.user)
        profile.is_online = not profile.is_online
        profile.save()
        return Response({
            'success': True,
            'is_online': profile.is_online,
            'message': f"You are now {'Online' if profile.is_online else 'Offline'}."
        })

class DeliveryAssignmentsListView(generics.ListAPIView):
    """Lists current assignments and available jobs."""
    serializer_class = DeliveryAssignmentSerializer
    permission_classes = [IsDeliveryPartner]

    def get_queryset(self):
        return DeliveryAssignment.objects.filter(
            delivery_partner=self.request.user
        ).select_related('order', 'delivery_partner')

class ConfirmPickupView(APIView):
    """Delivery partner confirms food pickup from restaurant."""
    permission_classes = [IsDeliveryPartner]

    def post(self, request, order_id):
        order = get_object_or_404(Order, pk=order_id)
        pickup_code = request.data.get('pickup_code', '').strip()

        # Validate pickup code if provided
        if pickup_code and pickup_code != order.pickup_code:
            return Response({'detail': 'Invalid restaurant pickup code.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            OrderService.transition_order_status(
                order=order,
                target_status=Order.Status.PICKED_UP,
                user=request.user,
                notes="Picked up from restaurant by delivery partner"
            )
            # Update assignment status
            DeliveryAssignment.objects.filter(order=order, delivery_partner=request.user).update(
                picked_up_at=timezone.now()
            )
            return Response({'success': True, 'message': 'Pickup confirmed', 'order': OrderSerializer(order).data})
        except ValidationError as e:
            return Response({'detail': e.messages if hasattr(e, 'messages') else str(e)}, status=status.HTTP_400_BAD_REQUEST)

class StartDeliveryView(APIView):
    """Marks order as out for delivery."""
    permission_classes = [IsDeliveryPartner]

    def post(self, request, order_id):
        order = get_object_or_404(Order, pk=order_id)
        try:
            OrderService.transition_order_status(
                order=order,
                target_status=Order.Status.OUT_FOR_DELIVERY,
                user=request.user,
                notes="Delivery partner en route to customer"
            )
            return Response({'success': True, 'order': OrderSerializer(order).data})
        except ValidationError as e:
            return Response({'detail': e.messages if hasattr(e, 'messages') else str(e)}, status=status.HTTP_400_BAD_REQUEST)

class ConfirmDeliveryView(APIView):
    """Delivery partner completes delivery by entering customer OTP."""
    permission_classes = [IsDeliveryPartner]

    def post(self, request, order_id):
        order = get_object_or_404(Order, pk=order_id)
        delivery_otp = request.data.get('delivery_otp', '').strip()

        if not delivery_otp:
            return Response({'detail': 'Customer delivery OTP is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            OrderService.transition_order_status(
                order=order,
                target_status=Order.Status.DELIVERED,
                user=request.user,
                notes="Delivery verified and completed with OTP",
                delivery_otp=delivery_otp
            )
            # Update partner stats
            profile = get_or_create_delivery_profile(request.user)
            profile.total_deliveries += 1
            profile.total_earnings += order.delivery_partner_earning
            profile.save()

            DeliveryAssignment.objects.filter(order=order, delivery_partner=request.user).update(
                status=DeliveryAssignment.AssignmentStatus.COMPLETED,
                delivered_at=timezone.now()
            )

            return Response({
                'success': True,
                'message': 'Delivery successfully completed!',
                'earning': float(order.delivery_partner_earning),
                'order': OrderSerializer(order).data
            })
        except ValidationError as e:
            return Response({'detail': e.messages if hasattr(e, 'messages') else str(e)}, status=status.HTTP_400_BAD_REQUEST)
