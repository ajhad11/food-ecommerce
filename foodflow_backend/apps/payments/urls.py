from django.urls import path
from apps.payments.views import CreatePaymentOrderView, VerifyPaymentView, PaymentWebhookView

urlpatterns = [
    path('create/', CreatePaymentOrderView.as_view(), name='payment-create'),
    path('verify/', VerifyPaymentView.as_view(), name='payment-verify'),
    path('webhook/', PaymentWebhookView.as_view(), name='payment-webhook'),
]
