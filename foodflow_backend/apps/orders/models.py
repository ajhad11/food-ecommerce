import random
import uuid
from decimal import Decimal
from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel
from apps.restaurants.models import Restaurant
from apps.menu.models import FoodItem

class Order(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        ACCEPTED = 'ACCEPTED', 'Accepted by Restaurant'
        PREPARING = 'PREPARING', 'Preparing Food'
        READY_FOR_PICKUP = 'READY_FOR_PICKUP', 'Ready for Pickup'
        PICKED_UP = 'PICKED_UP', 'Picked Up'
        OUT_FOR_DELIVERY = 'OUT_FOR_DELIVERY', 'Out for Delivery'
        DELIVERED = 'DELIVERED', 'Delivered'
        REJECTED = 'REJECTED', 'Rejected by Restaurant'
        CANCELLED = 'CANCELLED', 'Cancelled'
        FAILED_DELIVERY = 'FAILED_DELIVERY', 'Delivery Failed'
        REFUNDED = 'REFUNDED', 'Refunded'

    class PaymentMethod(models.TextChoices):
        COD = 'COD', 'Cash on Delivery'
        ONLINE = 'ONLINE', 'Online Payment'

    class PaymentStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PAID = 'PAID', 'Paid'
        FAILED = 'FAILED', 'Failed'
        REFUNDED = 'REFUNDED', 'Refunded'

    order_number = models.CharField(max_length=32, unique=True, db_index=True)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='customer_orders')
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='restaurant_orders')
    delivery_partner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_orders')

    status = models.CharField(max_length=30, choices=Status.choices, default=Status.PENDING, db_index=True)

    # Address snapshot
    delivery_address_title = models.CharField(max_length=50, default='Home')
    delivery_address_text = models.TextField()
    delivery_phone = models.CharField(max_length=20)
    delivery_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    delivery_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    # Financial snapshots
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('40.00'))
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)

    # Commission & payout snapshots
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('15.00'))
    commission_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    delivery_partner_earning = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('35.00'))
    restaurant_net_payout = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    # Payment details
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.COD)
    payment_status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)

    # Verification and operations
    delivery_otp = models.CharField(max_length=6, default='1234')
    pickup_code = models.CharField(max_length=6, default='1234')
    special_instructions = models.TextField(blank=True)
    cancellation_reason = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    estimated_prep_time = models.PositiveIntegerField(default=25)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'foodflow_orders'
        ordering = ['-created_at']

    @classmethod
    def generate_order_number(cls):
        date_str = timezone.now().strftime('%Y%m%d') if 'timezone' in globals() else uuid.uuid4().hex[:6].upper()
        unique_suffix = uuid.uuid4().hex[:6].upper()
        return f"FF-{date_str}-{unique_suffix}"

    @classmethod
    def generate_otp(cls):
        return f"{random.randint(1000, 9999)}"

    def __str__(self):
        return f"Order #{self.order_number} ({self.status})"

class OrderItem(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    food_item = models.ForeignKey(FoodItem, on_delete=models.SET_NULL, null=True)
    item_name = models.CharField(max_length=255)
    item_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    variant_name = models.CharField(max_length=100, blank=True)
    selected_addons_summary = models.TextField(blank=True)
    total_price = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        db_table = 'foodflow_order_items'

    def __str__(self):
        return f"{self.quantity}x {self.item_name} for #{self.order.order_number}"

class OrderStatusHistory(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField(max_length=30)
    notes = models.TextField(blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        db_table = 'foodflow_order_status_history'
        ordering = ['created_at']

    def __str__(self):
        return f"#{self.order.order_number} -> {self.status}"
