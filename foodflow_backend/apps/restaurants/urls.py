from django.urls import path
from apps.restaurants.views import (
    RestaurantListView, RestaurantDetailView,
    RestaurantRegisterView, RestaurantManagerDashboardView
)

urlpatterns = [
    path('', RestaurantListView.as_view(), name='restaurant-list'),
    path('register/', RestaurantRegisterView.as_view(), name='restaurant-register'),
    path('dashboard/', RestaurantManagerDashboardView.as_view(), name='restaurant-dashboard'),
    path('<int:pk>/', RestaurantDetailView.as_view(), name='restaurant-detail'),
]
