from django.urls import path
from apps.promotions.views import CouponListView

urlpatterns = [
    path('coupons/', CouponListView.as_view(), name='coupon-list'),
]
