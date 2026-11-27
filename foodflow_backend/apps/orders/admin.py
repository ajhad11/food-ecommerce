from django.contrib import admin
from apps.orders.models import Order, OrderItem, OrderStatusHistory

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('item_name', 'item_price', 'quantity', 'variant_name', 'selected_addons_summary', 'total_price')

class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ('status', 'notes', 'updated_by', 'created_at')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'restaurant', 'customer', 'status', 'total_amount', 'payment_method', 'payment_status', 'created_at')
    list_filter = ('status', 'payment_method', 'payment_status', 'created_at')
    search_fields = ('order_number', 'customer__email', 'restaurant__name', 'delivery_phone')
    readonly_fields = ('order_number', 'subtotal', 'tax_amount', 'delivery_fee', 'discount_amount', 'total_amount', 'commission_amount', 'delivery_partner_earning', 'restaurant_net_payout', 'delivery_otp', 'pickup_code')
    inlines = [OrderItemInline, OrderStatusHistoryInline]
