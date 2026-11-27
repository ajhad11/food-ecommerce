import random
from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from apps.orders.models import Order, OrderItem, OrderStatusHistory
from apps.carts.models import Cart
from apps.addresses.models import Address
from apps.promotions.models import CouponUsage

ALLOWED_TRANSITIONS = {
    Order.Status.PENDING: [Order.Status.ACCEPTED, Order.Status.REJECTED, Order.Status.CANCELLED],
    Order.Status.ACCEPTED: [Order.Status.PREPARING, Order.Status.CANCELLED],
    Order.Status.PREPARING: [Order.Status.READY_FOR_PICKUP],
    Order.Status.READY_FOR_PICKUP: [Order.Status.PICKED_UP],
    Order.Status.PICKED_UP: [Order.Status.OUT_FOR_DELIVERY],
    Order.Status.OUT_FOR_DELIVERY: [Order.Status.DELIVERED, Order.Status.FAILED_DELIVERY],
    Order.Status.DELIVERED: [],
    Order.Status.REJECTED: [],
    Order.Status.CANCELLED: [],
    Order.Status.FAILED_DELIVERY: [],
}

class OrderService:
    @staticmethod
    def create_order_from_cart(user, address_id, payment_method='COD', special_instructions=''):
        """Creates an order atomically with server-side price calculation."""
        with transaction.atomic():
            cart = Cart.objects.select_for_update().filter(user=user).first()
            if not cart or not cart.items.exists():
                raise ValidationError("Your cart is empty.")

            restaurant = cart.restaurant
            if not restaurant or not restaurant.is_active:
                raise ValidationError("The selected restaurant is not currently taking orders.")

            address = Address.objects.filter(pk=address_id, user=user).first()
            if not address:
                raise ValidationError("Valid delivery address is required.")

            # Calculate prices directly from fresh FoodItem data
            subtotal = Decimal('0.00')
            items_snapshot_data = []

            for cart_item in cart.items.select_related('food_item', 'variant').prefetch_related('selected_addons').all():
                food_item = cart_item.food_item
                if not food_item.is_available:
                    raise ValidationError(f"'{food_item.name}' is no longer available. Please update your cart.")

                unit_price = cart_item.variant.price if cart_item.variant else food_item.current_price
                addons_summary = []
                for addon in cart_item.selected_addons.all():
                    unit_price += addon.price
                    addons_summary.append(f"{addon.name} (+₹{addon.price})")

                item_total = unit_price * cart_item.quantity
                subtotal += item_total

                items_snapshot_data.append({
                    'food_item': food_item,
                    'item_name': food_item.name,
                    'item_price': unit_price,
                    'quantity': cart_item.quantity,
                    'variant_name': cart_item.variant.name if cart_item.variant else '',
                    'selected_addons_summary': ", ".join(addons_summary),
                    'total_price': item_total
                })

            # Delivery Fee: ₹40, or free if subtotal >= 500
            delivery_fee = Decimal('0.00') if subtotal >= Decimal('500.00') else Decimal('40.00')
            # 5% GST
            tax_amount = (subtotal * Decimal('0.05')).quantize(Decimal('0.01'))

            # Coupon discount
            discount_amount = Decimal('0.00')
            coupon = cart.coupon
            if coupon:
                is_valid, msg = coupon.is_valid_for(user, subtotal)
                if is_valid:
                    discount_amount = coupon.calculate_discount(subtotal)
                else:
                    coupon = None

            total_amount = max(Decimal('0.00'), subtotal + delivery_fee + tax_amount - discount_amount)

            # Commission calculations
            comm_rate = restaurant.commission_rate
            comm_amount = (subtotal * (comm_rate / Decimal('100.00'))).quantize(Decimal('0.01'))
            driver_earning = Decimal('35.00')
            restaurant_payout = max(Decimal('0.00'), subtotal - comm_amount)

            # Generate OTPs & numbers
            order_number = f"FF-{timezone.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
            delivery_otp = f"{random.randint(1000, 9999)}"
            pickup_code = f"{random.randint(1000, 9999)}"

            # Payment status
            initial_payment_status = Order.PaymentStatus.PAID if payment_method == 'ONLINE' else Order.PaymentStatus.PENDING

            order = Order.objects.create(
                order_number=order_number,
                customer=user,
                restaurant=restaurant,
                status=Order.Status.PENDING,
                delivery_address_title=address.title,
                delivery_address_text=address.formatted_address,
                delivery_phone=user.phone_number or '',
                delivery_latitude=address.latitude,
                delivery_longitude=address.longitude,
                subtotal=subtotal,
                tax_amount=tax_amount,
                delivery_fee=delivery_fee,
                discount_amount=discount_amount,
                total_amount=total_amount,
                commission_rate=comm_rate,
                commission_amount=comm_amount,
                delivery_partner_earning=driver_earning,
                restaurant_net_payout=restaurant_payout,
                payment_method=payment_method,
                payment_status=initial_payment_status,
                delivery_otp=delivery_otp,
                pickup_code=pickup_code,
                special_instructions=special_instructions or cart.special_instructions,
                estimated_prep_time=25
            )

            # Create order item snapshots
            for item_data in items_snapshot_data:
                OrderItem.objects.create(order=order, **item_data)

            # Record initial status
            OrderStatusHistory.objects.create(
                order=order,
                status=Order.Status.PENDING,
                notes="Order placed by customer",
                updated_by=user
            )

            # Record coupon usage if applied
            if coupon:
                CouponUsage.objects.create(coupon=coupon, user=user, order=order)

            # Automatically broadcast/assign to available delivery partner or queue
            from apps.deliveries.models import DeliveryPartnerProfile, DeliveryAssignment
            online_driver = DeliveryPartnerProfile.objects.filter(is_online=True, is_approved=True).first()
            if online_driver:
                order.delivery_partner = online_driver.user
                order.save(update_fields=['delivery_partner'])
                DeliveryAssignment.objects.create(
                    order=order,
                    delivery_partner=online_driver.user,
                    status=DeliveryAssignment.AssignmentStatus.ASSIGNED
                )

            # Clear cart
            cart.items.all().delete()
            cart.restaurant = None
            cart.coupon = None
            cart.special_instructions = ''
            cart.save()

            return order

    @staticmethod
    def transition_order_status(order, target_status, user, notes='', prep_time=None, rejection_reason='', delivery_otp=None):
        """Validates and applies order status transitions with strict role checks."""
        current_status = order.status

        # Admin override
        is_admin = user.is_superuser or getattr(user, 'role', '') == 'ADMIN'

        # Check state machine transition validity
        if not is_admin:
            allowed = ALLOWED_TRANSITIONS.get(current_status, [])
            if target_status not in allowed:
                raise ValidationError(f"Invalid transition from {current_status} to {target_status}.")

        # Role-specific checks
        if target_status in [Order.Status.ACCEPTED, Order.Status.REJECTED, Order.Status.PREPARING, Order.Status.READY_FOR_PICKUP]:
            # Must be restaurant manager or admin
            if not is_admin and user.role != 'RESTAURANT_MANAGER' and order.restaurant.owner != user:
                raise ValidationError("Only the restaurant manager can perform kitchen status updates.")

            if target_status == Order.Status.ACCEPTED and prep_time:
                order.estimated_prep_time = int(prep_time)
            elif target_status == Order.Status.REJECTED:
                order.rejection_reason = rejection_reason or "Restaurant cannot fulfill the order at this time."

        elif target_status == Order.Status.CANCELLED:
            # Customer can cancel only while PENDING
            if not is_admin and user != order.customer:
                raise ValidationError("Only the ordering customer or an administrator can cancel this order.")
            if not is_admin and current_status != Order.Status.PENDING:
                raise ValidationError("Orders can only be cancelled while pending restaurant acceptance.")
            order.cancellation_reason = notes or "Cancelled by customer"

        elif target_status in [Order.Status.PICKED_UP, Order.Status.OUT_FOR_DELIVERY, Order.Status.DELIVERED, Order.Status.FAILED_DELIVERY]:
            # Must be assigned delivery partner or admin
            if not is_admin and order.delivery_partner != user:
                raise ValidationError("Only the assigned delivery partner can update delivery progress.")

            if target_status == Order.Status.DELIVERED:
                # Require customer OTP verification
                if not is_admin:
                    if not delivery_otp or str(delivery_otp).strip() != str(order.delivery_otp).strip():
                        raise ValidationError("Incorrect delivery verification OTP.")
                order.delivered_at = timezone.now()
                if order.payment_method == Order.PaymentMethod.COD:
                    order.payment_status = Order.PaymentStatus.PAID

        order.status = target_status
        order.save()

        # Record history
        OrderStatusHistory.objects.create(
            order=order,
            status=target_status,
            notes=notes or f"Status changed to {target_status}",
            updated_by=user
        )

        return order
