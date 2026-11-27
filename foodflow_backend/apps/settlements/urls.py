from django.urls import path
from apps.settlements.views import RestaurantSettlementListView, DeliveryPayoutListView

urlpatterns = [
    path('restaurants/', RestaurantSettlementListView.as_view(), name='settlement-restaurant-list'),
    path('delivery-partners/', DeliveryPayoutListView.as_view(), name='settlement-driver-list'),
]
