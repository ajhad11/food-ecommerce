from django.urls import path
from apps.menu.views import (
    FoodItemListView, FoodItemDetailView,
    RestaurantMenuManagementView, FoodItemToggleAvailabilityView
)

urlpatterns = [
    path('food-items/', FoodItemListView.as_view(), name='food-item-list'),
    path('food-items/<int:pk>/', FoodItemDetailView.as_view(), name='food-item-detail'),
    path('food-items/<int:pk>/toggle-availability/', FoodItemToggleAvailabilityView.as_view(), name='food-item-toggle'),
    path('restaurant/menu/', RestaurantMenuManagementView.as_view(), name='restaurant-menu-manage'),
]
