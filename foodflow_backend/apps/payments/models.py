from django.db import models
from apps.core.models import TimeStampedModel
from apps.orders.models import Order

class Payment(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        COMPLETED = 'COMPLETED', 'Completed'
        FAILED = 'FAILED', 'Failed'
        REFUNDED = 'REFUNDED', 'Refunded'

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment_record')
    method = models.CharField(max_length=20, default='COD')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=100, blank=True, db_index=True)
    gateway_order_id = models.CharField(max_length=100, blank=True)
    gateway_signature = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = 'foodflow_payments'

    def __str__(self):
        return f"Payment #{self.id} for Order #{self.order.order_number} ({self.status})"

class Refund(TimeStampedModel):
    class RefundStatus(models.TextChoices):
        INITIATED = 'INITIATED', 'Initiated'
        PROCESSED = 'PROCESSED', 'Processed'
        FAILED = 'FAILED', 'Failed'

    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='refunds')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=RefundStatus.choices, default=RefundStatus.INITIATED)
    refund_reference = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'foodflow_refunds'

    def __str__(self):
        return f"Refund ₹{self.amount} for Payment #{self.payment.id}"
