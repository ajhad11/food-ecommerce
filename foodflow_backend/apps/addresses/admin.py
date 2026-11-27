from django.contrib import admin
from apps.addresses.models import Address

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'house_flat', 'street_area', 'city', 'postal_code', 'is_default')
    list_filter = ('is_default', 'city')
    search_fields = ('user__email', 'title', 'house_flat', 'street_area', 'city', 'postal_code')
