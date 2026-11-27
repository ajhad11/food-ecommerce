from django.db import models
from django.conf import settings
from decimal import Decimal
from apps.core.models import TimeStampedModel
from apps.restaurants.models import Restaurant
from apps.menu.models import FoodItem, FoodVariant, FoodAddon

class Cart(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart')
    restaurant = models.ForeignKey(Restaurant, on_delete=models.SET_NULL, null=True, blank=True, related_name='carts')
    special_instructions = models.TextField(blank=True)
    coupon = models.ForeignKey('promotions.Coupon', on_delete=models.SET_NULL, null=True, blank=True, related_name='applied_carts')

    class Meta:
        db_table = 'foodflow_carts'

    def __str__(self):
        return f"Cart of {self.user.email}"

    def calculate_subtotal(self):
        subtotal = Decimal('0.00')
        for item in self.items.all():
            subtotal += item.calculate_total()
        return subtotal

class CartItem(TimeStampedModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    variant = models.ForeignKey(FoodVariant, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    selected_addons = models.ManyToManyField(FoodAddon, blank=True)
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = 'foodflow_cart_items'

    def calculate_unit_price(self):
        price = self.variant.price if self.variant else self.food_item.current_price
        for addon in self.selected_addons.all():
            price += addon.price
        return price

    def calculate_total(self):
        return self.calculate_unit_price() * self.quantity

    def __str__(self):
        return f"{self.quantity}x {self.food_item.name} in cart"
