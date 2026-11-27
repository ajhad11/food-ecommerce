from django.db import models
from apps.core.models import TimeStampedModel
from apps.restaurants.models import Restaurant

class MenuCategory(TimeStampedModel):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'foodflow_menu_categories'
        ordering = ['display_order', 'name']
        verbose_name_plural = 'Menu Categories'

    def __str__(self):
        return f"{self.restaurant.name} - {self.name}"

class FoodItem(TimeStampedModel):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='food_items')
    category = models.ForeignKey(MenuCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='items')
    name = models.CharField(max_length=255, db_index=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    discount_price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    image = models.ImageField(upload_to='food_items/', null=True, blank=True)
    is_veg = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True, db_index=True)
    preparation_time = models.PositiveIntegerField(default=20, help_text="Time in minutes")
    is_recommended = models.BooleanField(default=False)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=4.5)

    class Meta:
        db_table = 'foodflow_food_items'
        ordering = ['-is_recommended', 'name']

    @property
    def current_price(self):
        return self.discount_price if self.discount_price is not None and self.discount_price > 0 else self.price

    def __str__(self):
        return f"{self.name} ({self.restaurant.name}) - ₹{self.price}"

class FoodVariant(TimeStampedModel):
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE, related_name='variants')
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        db_table = 'foodflow_food_variants'

    def __str__(self):
        return f"{self.food_item.name} - {self.name} (₹{self.price})"

class FoodAddon(TimeStampedModel):
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE, related_name='addons')
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        db_table = 'foodflow_food_addons'

    def __str__(self):
        return f"{self.food_item.name} + {self.name} (₹{self.price})"
