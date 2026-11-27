from django.contrib import admin
from apps.settlements.models import RestaurantSettlement, DeliveryPartnerPayout

@admin.register(RestaurantSettlement)
class RestaurantSettlementAdmin(admin.ModelAdmin):
    list_display = ('restaurant', 'period_start', 'period_end', 'total_orders', 'gross_sales', 'net_payable', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('restaurant__name', 'payment_reference')

@admin.register(DeliveryPartnerPayout)
class DeliveryPartnerPayoutAdmin(admin.ModelAdmin):
    list_display = ('delivery_partner', 'period_start', 'period_end', 'total_deliveries', 'total_earnings', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('delivery_partner__email', 'payment_reference')
