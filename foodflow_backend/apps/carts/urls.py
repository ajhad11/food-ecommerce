from django.urls import path
from apps.carts.views import (
    CartView, AddCartItemView, UpdateCartItemView,
    ClearCartView, ApplyCouponView, RemoveCouponView,
    UpdateCartInstructionsView
)

urlpatterns = [
    path('', CartView.as_view(), name='cart-detail'),
    path('items/', AddCartItemView.as_view(), name='cart-add-item'),
    path('items/<int:pk>/', UpdateCartItemView.as_view(), name='cart-update-item'),
    path('clear/', ClearCartView.as_view(), name='cart-clear'),
    path('apply-coupon/', ApplyCouponView.as_view(), name='cart-apply-coupon'),
    path('remove-coupon/', RemoveCouponView.as_view(), name='cart-remove-coupon'),
    path('instructions/', UpdateCartInstructionsView.as_view(), name='cart-instructions'),
]
