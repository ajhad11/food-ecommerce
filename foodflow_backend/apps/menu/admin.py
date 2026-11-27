from django.contrib import admin
from apps.menu.models import MenuCategory, FoodItem, FoodVariant, FoodAddon

class FoodVariantInline(admin.TabularInline):
    model = FoodVariant
    extra = 1

class FoodAddonInline(admin.TabularInline):
    model = FoodAddon
    extra = 1

@admin.register(MenuCategory)
class MenuCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant', 'display_order', 'created_at')
    list_filter = ('restaurant',)
    search_fields = ('name', 'restaurant__name')

@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant', 'category', 'price', 'discount_price', 'is_veg', 'is_available', 'is_recommended')
    list_filter = ('restaurant', 'is_veg', 'is_available', 'is_recommended')
    search_fields = ('name', 'restaurant__name', 'description')
    inlines = [FoodVariantInline, FoodAddonInline]
