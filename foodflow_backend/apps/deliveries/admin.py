from django.contrib import admin
from apps.deliveries.models import DeliveryPartnerProfile, DeliveryAssignment

@admin.register(DeliveryPartnerProfile)
class DeliveryPartnerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'vehicle_type', 'is_online', 'is_approved', 'total_deliveries', 'total_earnings', 'created_at')
    list_filter = ('is_online', 'is_approved', 'vehicle_type')
    search_fields = ('user__email', 'vehicle_number', 'license_number')
    actions = ['approve_partners']

    @admin.action(description="Approve selected delivery partners")
    def approve_partners(self, request, queryset):
        queryset.update(is_approved=True)

@admin.register(DeliveryAssignment)
class DeliveryAssignmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'delivery_partner', 'status', 'created_at', 'delivered_at')
    list_filter = ('status',)
    search_fields = ('order__order_number', 'delivery_partner__email')
