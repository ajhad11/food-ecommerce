from django.db import models
from django.conf import settings
from decimal import Decimal
from apps.core.models import TimeStampedModel
from apps.restaurants.models import Restaurant

class RestaurantSettlement(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PROCESSED = 'PROCESSED', 'Processed'
        PAID = 'PAID', 'Paid'

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='settlements')
    period_start = models.DateField()
    period_end = models.DateField()
    total_orders = models.PositiveIntegerField(default=0)
    gross_sales = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    commission_deducted = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    net_payable = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    payment_reference = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'foodflow_restaurant_settlements'
        ordering = ['-created_at']

    def __str__(self):
        return f"Settlement for {self.restaurant.name}: ₹{self.net_payable} ({self.status})"

class DeliveryPartnerPayout(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PAID = 'PAID', 'Paid'

    delivery_partner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payouts')
    period_start = models.DateField()
    period_end = models.DateField()
    total_deliveries = models.PositiveIntegerField(default=0)
    total_earnings = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    payment_reference = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'foodflow_delivery_partner_payouts'
        ordering = ['-created_at']

    def __str__(self):
        return f"Payout for {self.delivery_partner.email}: ₹{self.total_earnings} ({self.status})"
