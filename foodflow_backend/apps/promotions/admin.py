from django.contrib import admin
from apps.promotions.models import Coupon, CouponUsage

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_percentage', 'flat_discount', 'max_discount', 'min_order_value', 'valid_until', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('code', 'description')

@admin.register(CouponUsage)
class CouponUsageAdmin(admin.ModelAdmin):
    list_display = ('coupon', 'user', 'order', 'created_at')
    search_fields = ('coupon__code', 'user__email')
