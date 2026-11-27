from django.contrib import admin
from apps.payments.models import Payment, Refund

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'method', 'status', 'amount', 'transaction_id', 'created_at')
    list_filter = ('status', 'method')
    search_fields = ('order__order_number', 'transaction_id', 'gateway_order_id')

@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ('id', 'payment', 'amount', 'status', 'created_at')
    list_filter = ('status',)
