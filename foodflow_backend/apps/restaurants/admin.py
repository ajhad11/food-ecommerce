from django.contrib import admin
from apps.restaurants.models import Restaurant, RestaurantStaff

class RestaurantStaffInline(admin.TabularInline):
    model = RestaurantStaff
    extra = 1

@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'cuisine_type', 'is_active', 'is_approved', 'rating', 'commission_rate', 'created_at')
    list_filter = ('is_active', 'is_approved', 'cuisine_type')
    search_fields = ('name', 'owner__email', 'cuisine_type', 'address')
    actions = ['approve_restaurants', 'deactivate_restaurants']
    inlines = [RestaurantStaffInline]

    @admin.action(description="Approve selected restaurants")
    def approve_restaurants(self, request, queryset):
        queryset.update(is_approved=True)

    @admin.action(description="Deactivate selected restaurants")
    def deactivate_restaurants(self, request, queryset):
        queryset.update(is_active=False)

@admin.register(RestaurantStaff)
class RestaurantStaffAdmin(admin.ModelAdmin):
    list_display = ('restaurant', 'user', 'role', 'created_at')
    search_fields = ('restaurant__name', 'user__email')
