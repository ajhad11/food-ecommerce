from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from apps.reviews.models import Review
from apps.orders.models import Order
from rest_framework import serializers

class ReviewSerializer(serializers.ModelSerializer):
    customer_name = serializers.ReadOnlyField(source='customer.get_full_name')

    class Meta:
        model = Review
        fields = ['id', 'order', 'restaurant', 'customer_name', 'rating', 'food_rating', 'delivery_rating', 'comment', 'created_at']
        read_only_fields = ['id', 'created_at', 'restaurant']

class OrderReviewCreateView(generics.CreateAPIView):
    """Allows customer to review a delivered order."""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        order_id = request.data.get('order')
        order = get_object_or_404(Order, pk=order_id, customer=request.user)

        if order.status != Order.Status.DELIVERED:
            return Response({'detail': 'You can only review delivered orders.'}, status=status.HTTP_400_BAD_REQUEST)

        if hasattr(order, 'review'):
            return Response({'detail': 'You have already reviewed this order.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save(customer=request.user, restaurant=order.restaurant)

        return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)

class RestaurantReviewsListView(generics.ListAPIView):
    """Lists reviews for a restaurant."""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        restaurant_id = self.kwargs.get('restaurant_id')
        return Review.objects.filter(restaurant_id=restaurant_id)
