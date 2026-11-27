from django.urls import path
from apps.deliveries.views import (
    DeliveryDashboardView, ToggleAvailabilityView,
    DeliveryAssignmentsListView, ConfirmPickupView,
    StartDeliveryView, ConfirmDeliveryView
)

urlpatterns = [
    path('dashboard/', DeliveryDashboardView.as_view(), name='delivery-dashboard'),
    path('toggle-availability/', ToggleAvailabilityView.as_view(), name='delivery-toggle-availability'),
    path('assignments/', DeliveryAssignmentsListView.as_view(), name='delivery-assignments'),
    path('assignments/<int:order_id>/pickup/', ConfirmPickupView.as_view(), name='delivery-confirm-pickup'),
    path('assignments/<int:order_id>/start/', StartDeliveryView.as_view(), name='delivery-start-delivery'),
    path('assignments/<int:order_id>/complete/', ConfirmDeliveryView.as_view(), name='delivery-confirm-delivery'),
]
