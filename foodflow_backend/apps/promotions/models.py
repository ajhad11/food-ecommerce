from django.db import models
from django.conf import settings
from decimal import Decimal
from django.utils import timezone
from apps.core.models import TimeStampedModel

class Coupon(TimeStampedModel):
    code = models.CharField(max_length=50, unique=True, db_index=True)
    description = models.TextField(blank=True)
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, help_text="e.g. 20 for 20% off")
    flat_discount = models.DecimalField(max_digits=8, decimal_places=2, default=0.00, help_text="Direct flat discount amount")
    max_discount = models.DecimalField(max_digits=8, decimal_places=2, default=100.00, help_text="Cap on percentage discount")
    min_order_value = models.DecimalField(max_digits=8, decimal_places=2, default=199.00)
    valid_until = models.DateTimeField(null=True, blank=True)
    usage_limit_per_user = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'foodflow_coupons'
        ordering = ['-created_at']

    def is_valid_for(self, user, subtotal):
        if not self.is_active:
            return False, "This coupon is no longer active."
        if self.valid_until and timezone.now() > self.valid_until:
            return False, "This coupon has expired."
        if Decimal(str(subtotal)) < self.min_order_value:
            return False, f"Minimum order value of ₹{self.min_order_value} is required."
        
        usage_count = CouponUsage.objects.filter(coupon=self, user=user).count()
        if usage_count >= self.usage_limit_per_user:
            return False, "You have already used this coupon."

        return True, "Coupon is valid."

    def calculate_discount(self, subtotal):
        subtotal_dec = Decimal(str(subtotal))
        if self.flat_discount > 0:
            return min(self.flat_discount, subtotal_dec)
        if self.discount_percentage > 0:
            calc = (subtotal_dec * self.discount_percentage) / Decimal('100.00')
            return min(calc, self.max_discount)
        return Decimal('0.00')

    def __str__(self):
        return f"{self.code} ({self.discount_percentage}% or ₹{self.flat_discount})"

class CouponUsage(TimeStampedModel):
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='usages')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='coupon_usages')
    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, null=True, blank=True, related_name='coupon_usages')

    class Meta:
        db_table = 'foodflow_coupon_usages'

    def __str__(self):
        return f"{self.user.email} used {self.coupon.code}"
