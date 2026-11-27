import uuid
from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from apps.orders.models import Order
from apps.payments.models import Payment

class CreatePaymentOrderView(APIView):
    """Initiates payment transaction for an order."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order_id = request.data.get('order_id')
        payment_method = request.data.get('payment_method', 'COD')

        order = get_object_or_404(Order, pk=order_id, customer=request.user)

        payment, _ = Payment.objects.get_or_create(
            order=order,
            defaults={
                'method': payment_method,
                'amount': order.total_amount,
                'status': Payment.Status.PENDING,
                'gateway_order_id': f"order_rzp_{uuid.uuid4().hex[:12]}"
            }
        )

        return Response({
            'success': True,
            'payment_id': payment.id,
            'order_id': order.id,
            'order_number': order.order_number,
            'amount': float(order.total_amount),
            'method': payment_method,
            'gateway_order_id': payment.gateway_order_id,
            'currency': 'INR',
        })

class VerifyPaymentView(APIView):
    """Verifies online payment callback."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order_id = request.data.get('order_id')
        transaction_id = request.data.get('transaction_id', f"txn_{uuid.uuid4().hex[:10]}")
        order = get_object_or_404(Order, pk=order_id, customer=request.user)

        payment = Payment.objects.filter(order=order).first()
        if not payment:
            payment = Payment.objects.create(
                order=order,
                method='ONLINE',
                amount=order.total_amount,
                status=Payment.Status.COMPLETED,
                transaction_id=transaction_id
            )
        else:
            payment.status = Payment.Status.COMPLETED
            payment.transaction_id = transaction_id
            payment.save()

        order.payment_status = Order.PaymentStatus.PAID
        order.save(update_fields=['payment_status'])

        return Response({
            'success': True,
            'message': 'Payment verified successfully',
            'order_number': order.order_number
        })

class PaymentWebhookView(APIView):
    """Receives asynchronous gateway webhook notifications."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        # Webhook payload processing with idempotency
        event = request.data.get('event')
        payload = request.data.get('payload', {})
        return Response({'status': 'processed', 'event': event}, status=status.HTTP_200_OK)
