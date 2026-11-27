from django.urls import path
from apps.reports.views import (
    AdminDashboardMetricsView, AdminApproveRestaurantView,
    AdminUserManagementView, AdminToggleUserStatusView
)

urlpatterns = [
    path('dashboard/', AdminDashboardMetricsView.as_view(), name='admin-dashboard'),
    path('restaurants/<int:pk>/approve/', AdminApproveRestaurantView.as_view(), name='admin-approve-restaurant'),
    path('users/', AdminUserManagementView.as_view(), name='admin-users'),
    path('users/<int:pk>/toggle-status/', AdminToggleUserStatusView.as_view(), name='admin-toggle-user'),
]
