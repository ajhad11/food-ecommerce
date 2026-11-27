from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from apps.carts.models import Cart, CartItem
from apps.carts.serializers import CartSerializer, CartItemSerializer
from apps.menu.models import FoodItem, FoodVariant, FoodAddon
from apps.promotions.models import Coupon

def get_user_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart

class CartView(APIView):
    """Retrieves current user's active cart with pricing breakdown."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        cart = get_user_cart(request.user)
        return Response(CartSerializer(cart).data)

class AddCartItemView(APIView):
    """Adds a food item to user's cart, enforcing single-restaurant rules."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = get_user_cart(request.user)
        food_item_id = request.data.get('food_item_id')
        if not food_item_id:
            return Response({'detail': 'food_item_id is required'}, status=status.HTTP_400_BAD_REQUEST)

        food_item = get_object_or_404(FoodItem, pk=food_item_id)
        if not food_item.is_available:
            return Response({'detail': f"'{food_item.name}' is currently unavailable."}, status=status.HTTP_400_BAD_REQUEST)

        force_replace = request.data.get('force_replace', False)

        # Single restaurant rule
        if cart.restaurant and cart.restaurant != food_item.restaurant and cart.items.exists():
            if not force_replace:
                return Response({
                    'conflict': True,
                    'current_restaurant': cart.restaurant.name,
                    'new_restaurant': food_item.restaurant.name,
                    'message': f"Your cart contains items from {cart.restaurant.name}. Would you like to clear your cart and start a new order from {food_item.restaurant.name}?"
                }, status=status.HTTP_409_CONFLICT)
            else:
                cart.items.all().delete()
                cart.coupon = None

        cart.restaurant = food_item.restaurant
        cart.save()

        variant_id = request.data.get('variant_id')
        variant = FoodVariant.objects.filter(pk=variant_id, food_item=food_item).first() if variant_id else None

        addon_ids = request.data.get('addon_ids', [])
        addons = FoodAddon.objects.filter(id__in=addon_ids, food_item=food_item)

        quantity = int(request.data.get('quantity', 1))
        notes = request.data.get('notes', '')

        # Check if identical item already exists in cart
        cart_item = cart.items.filter(food_item=food_item, variant=variant).first()
        if cart_item:
            cart_item.quantity += quantity
            if notes:
                cart_item.notes = notes
            cart_item.save()
        else:
            cart_item = CartItem.objects.create(
                cart=cart,
                food_item=food_item,
                variant=variant,
                quantity=quantity,
                notes=notes
            )
            if addons.exists():
                cart_item.selected_addons.set(addons)

        return Response({
            'success': True,
            'message': f"Added '{food_item.name}' to cart",
            'cart': CartSerializer(cart).data
        }, status=status.HTTP_200_OK)

class UpdateCartItemView(APIView):
    """Updates quantity or notes for a cart item. If quantity <= 0, deletes item."""
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        cart = get_user_cart(request.user)
        cart_item = get_object_or_404(CartItem, pk=pk, cart=cart)

        quantity = request.data.get('quantity')
        if quantity is not None:
            quantity = int(quantity)
            if quantity <= 0:
                cart_item.delete()
                if not cart.items.exists():
                    cart.restaurant = None
                    cart.coupon = None
                    cart.save()
            else:
                cart_item.quantity = quantity
                cart_item.save()

        notes = request.data.get('notes')
        if notes is not None:
            cart_item.notes = notes
            cart_item.save()

        return Response(CartSerializer(cart).data)

    def delete(self, request, pk):
        cart = get_user_cart(request.user)
        cart_item = get_object_or_404(CartItem, pk=pk, cart=cart)
        cart_item.delete()
        if not cart.items.exists():
            cart.restaurant = None
            cart.coupon = None
            cart.save()
        return Response(CartSerializer(cart).data)

class ClearCartView(APIView):
    """Clears all items from user cart."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = get_user_cart(request.user)
        cart.items.all().delete()
        cart.restaurant = None
        cart.coupon = None
        cart.special_instructions = ''
        cart.save()
        return Response({'success': True, 'message': 'Cart cleared', 'cart': CartSerializer(cart).data})

class ApplyCouponView(APIView):
    """Validates and applies coupon code to cart."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        code = request.data.get('code', '').strip().upper()
        if not code:
            return Response({'detail': 'Coupon code is required'}, status=status.HTTP_400_BAD_REQUEST)

        coupon = Coupon.objects.filter(code=code, is_active=True).first()
        if not coupon:
            return Response({'detail': 'Invalid coupon code'}, status=status.HTTP_400_BAD_REQUEST)

        cart = get_user_cart(request.user)
        subtotal = cart.calculate_subtotal()
        is_valid, msg = coupon.is_valid_for(request.user, subtotal)
        if not is_valid:
            return Response({'detail': msg}, status=status.HTTP_400_BAD_REQUEST)

        cart.coupon = coupon
        cart.save()
        return Response({
            'success': True,
            'message': f'Coupon {coupon.code} applied successfully!',
            'cart': CartSerializer(cart).data
        })

class RemoveCouponView(APIView):
    """Removes applied coupon from cart."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = get_user_cart(request.user)
        cart.coupon = None
        cart.save()
        return Response({
            'success': True,
            'message': 'Coupon removed',
            'cart': CartSerializer(cart).data
        })

class UpdateCartInstructionsView(APIView):
    """Updates special delivery or cooking instructions on the cart."""
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request):
        cart = get_user_cart(request.user)
        instructions = request.data.get('instructions', '')
        cart.special_instructions = instructions
        cart.save()
        return Response({'success': True, 'cart': CartSerializer(cart).data})
