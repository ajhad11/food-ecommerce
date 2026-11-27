from django.urls import path
from apps.reviews.views import OrderReviewCreateView, RestaurantReviewsListView

urlpatterns = [
    path('submit/', OrderReviewCreateView.as_view(), name='review-submit'),
    path('restaurant/<int:restaurant_id>/', RestaurantReviewsListView.as_view(), name='restaurant-reviews'),
]
