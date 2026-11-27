from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from apps.menu.models import MenuCategory, FoodItem, FoodVariant, FoodAddon
from apps.menu.serializers import MenuCategorySerializer, FoodItemSerializer
from apps.core.permissions import IsRestaurantManager
from apps.restaurants.models import Restaurant

class FoodItemListView(generics.ListAPIView):
    """Lists food items with optional filters (search, restaurant, category, veg, recommended)."""
    serializer_class = FoodItemSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = FoodItem.objects.filter(restaurant__is_active=True, restaurant__is_approved=True)

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search) |
                Q(category__name__icontains=search)
            )

        restaurant_id = self.request.query_params.get('restaurant')
        if restaurant_id:
            queryset = queryset.filter(restaurant_id=restaurant_id)

        category_id = self.request.query_params.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        is_veg = self.request.query_params.get('is_veg')
        if is_veg is not None:
            queryset = queryset.filter(is_veg=is_veg.lower() in ['true', '1'])

        is_recommended = self.request.query_params.get('recommended')
        if is_recommended is not None:
            queryset = queryset.filter(is_recommended=True)

        return queryset

class FoodItemDetailView(generics.RetrieveAPIView):
    queryset = FoodItem.objects.all()
    serializer_class = FoodItemSerializer
    permission_classes = [permissions.AllowAny]

class RestaurantMenuManagementView(APIView):
    """Endpoints for a restaurant manager to add/manage menu items and categories."""
    permission_classes = [IsRestaurantManager]

    def get(self, request):
        user = request.user
        restaurant = Restaurant.objects.filter(Q(owner=user) | Q(staff_members__user=user)).first()
        if not restaurant:
            return Response({'detail': 'Restaurant not found'}, status=status.HTTP_404_NOT_FOUND)

        categories = MenuCategory.objects.filter(restaurant=restaurant)
        items = FoodItem.objects.filter(restaurant=restaurant)
        return Response({
            'success': True,
            'categories': MenuCategorySerializer(categories, many=True).data,
            'items': FoodItemSerializer(items, many=True).data,
        })

    def post(self, request):
        user = request.user
        restaurant = Restaurant.objects.filter(Q(owner=user) | Q(staff_members__user=user)).first()
        if not restaurant:
            return Response({'detail': 'Restaurant not found'}, status=status.HTTP_404_NOT_FOUND)

        # Check if creating category or item
        action_type = request.data.get('type', 'item')
        if action_type == 'category':
            serializer = MenuCategorySerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            category = serializer.save(restaurant=restaurant)
            return Response(MenuCategorySerializer(category).data, status=status.HTTP_201_CREATED)
        else:
            data = request.data.copy()
            data['restaurant'] = restaurant.id
            serializer = FoodItemSerializer(data=data)
            serializer.is_valid(raise_exception=True)
            item = serializer.save(restaurant=restaurant)
            return Response(FoodItemSerializer(item).data, status=status.HTTP_201_CREATED)

class FoodItemToggleAvailabilityView(APIView):
    """Allows restaurant manager to toggle item availability."""
    permission_classes = [IsRestaurantManager]

    def post(self, request, pk):
        user = request.user
        restaurant = Restaurant.objects.filter(Q(owner=user) | Q(staff_members__user=user)).first()
        try:
            item = FoodItem.objects.get(pk=pk, restaurant=restaurant)
            item.is_available = not item.is_available
            item.save()
            return Response({'success': True, 'is_available': item.is_available, 'item': FoodItemSerializer(item).data})
        except FoodItem.DoesNotExist:
            return Response({'detail': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)
