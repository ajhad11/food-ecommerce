from django.db import models
from django.conf import settings
from decimal import Decimal
from apps.core.models import TimeStampedModel

class DeliveryPartnerProfile(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='delivery_profile')
    vehicle_type = models.CharField(max_length=50, default='Motorcycle', help_text="e.g. Motorcycle, Scooter, Bicycle")
    vehicle_number = models.CharField(max_length=50, blank=True)
    license_number = models.CharField(max_length=50, blank=True)
    is_online = models.BooleanField(default=False, db_index=True)
    is_approved = models.BooleanField(default=False, db_index=True)
    current_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    total_deliveries = models.PositiveIntegerField(default=0)
    total_earnings = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    class Meta:
        db_table = 'foodflow_delivery_partner_profiles'

    def __str__(self):
        status = "Online" if self.is_online else "Offline"
        return f"{self.user.get_full_name() or self.user.email} ({status})"

class DeliveryAssignment(TimeStampedModel):
    class AssignmentStatus(models.TextChoices):
        ASSIGNED = 'ASSIGNED', 'Assigned'
        ACCEPTED = 'ACCEPTED', 'Accepted'
        REJECTED = 'REJECTED', 'Rejected'
        COMPLETED = 'COMPLETED', 'Completed'

    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, related_name='delivery_assignments')
    delivery_partner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='delivery_assignments')
    status = models.CharField(max_length=20, choices=AssignmentStatus.choices, default=AssignmentStatus.ASSIGNED)
    accepted_at = models.DateTimeField(null=True, blank=True)
    picked_up_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'foodflow_delivery_assignments'
        ordering = ['-created_at']

    def __str__(self):
        return f"Assignment #{self.id} - Order #{self.order.order_number} to {self.delivery_partner.email}"
