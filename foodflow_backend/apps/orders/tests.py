from decimal import Decimal
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from django.core.exceptions import ValidationError

from apps.restaurants.models import Restaurant
from apps.menu.models import FoodItem, MenuCategory
from apps.addresses.models import Address
from apps.carts.models import Cart, CartItem
from apps.orders.models import Order
from apps.orders.services import OrderService
from apps.deliveries.models import DeliveryPartnerProfile

User = get_user_model()

class OrderWorkflowAndStateMachineTests(TestCase):
    def setUp(self):
        # 1. Users
        self.customer = User.objects.create_user(
            email='cust@test.com', username='cust', password='Password123', role='CUSTOMER'
        )
        self.manager = User.objects.create_user(
            email='mgr@test.com', username='mgr', password='Password123', role='RESTAURANT_MANAGER'
        )
        self.driver = User.objects.create_user(
            email='driver@test.com', username='driver', password='Password123', role='DELIVERY_PARTNER'
        )
        self.delivery_profile = DeliveryPartnerProfile.objects.create(
            user=self.driver, is_online=True, is_approved=True
        )

        # 2. Restaurant
        self.restaurant = Restaurant.objects.create(
            owner=self.manager,
            name='Test Kitchen',
            cuisine_type='Indian',
            address='123 Test St',
            phone_number='1234567890',
            is_active=True,
            is_approved=True,
            commission_rate=Decimal('15.00')
        )

        # 3. Food item
        self.category = MenuCategory.objects.create(restaurant=self.restaurant, name='Mains')
        self.item = FoodItem.objects.create(
            restaurant=self.restaurant,
            category=self.category,
            name='Test Biryani',
            price=Decimal('200.00'),
            is_available=True
        )

        # 4. Address
        self.address = Address.objects.create(
            user=self.customer,
            title='Home',
            house_flat='1A',
            street_area='Main Road',
            city='TestCity',
            postal_code='123456',
            is_default=True
        )

        self.client = APIClient()

    def test_order_creation_and_server_price_validation(self):
        # Add item to cart
        cart = Cart.objects.create(user=self.customer, restaurant=self.restaurant)
        CartItem.objects.create(cart=cart, food_item=self.item, quantity=2)

        order = OrderService.create_order_from_cart(
            user=self.customer,
            address_id=self.address.id,
            payment_method='COD'
        )

        # 2 * 200 = 400 subtotal
        # delivery_fee = 40 (since subtotal < 500)
        # tax = 5% of 400 = 20.00
        # total = 460.00
        self.assertEqual(order.subtotal, Decimal('400.00'))
        self.assertEqual(order.delivery_fee, Decimal('40.00'))
        self.assertEqual(order.tax_amount, Decimal('20.00'))
        self.assertEqual(order.total_amount, Decimal('460.00'))
        self.assertEqual(order.status, Order.Status.PENDING)

        # Verify cart was cleared
        self.assertEqual(cart.items.count(), 0)

    def test_state_machine_transitions_and_role_protection(self):
        cart = Cart.objects.create(user=self.customer, restaurant=self.restaurant)
        CartItem.objects.create(cart=cart, food_item=self.item, quantity=1)
        order = OrderService.create_order_from_cart(user=self.customer, address_id=self.address.id)

        # 1. Customer cannot transition order to ACCEPTED
        with self.assertRaises(ValidationError):
            OrderService.transition_order_status(order, Order.Status.ACCEPTED, self.customer)

        # 2. Restaurant manager accepts order
        order = OrderService.transition_order_status(order, Order.Status.ACCEPTED, self.manager, prep_time=30)
        self.assertEqual(order.status, Order.Status.ACCEPTED)

        # 3. Customer cannot cancel accepted order
        with self.assertRaises(ValidationError):
            OrderService.transition_order_status(order, Order.Status.CANCELLED, self.customer)

        # 4. Restaurant transitions to PREPARING then READY_FOR_PICKUP
        order = OrderService.transition_order_status(order, Order.Status.PREPARING, self.manager)
        order = OrderService.transition_order_status(order, Order.Status.READY_FOR_PICKUP, self.manager)
        self.assertEqual(order.status, Order.Status.READY_FOR_PICKUP)

        # 5. Restaurant cannot mark DELIVERED
        with self.assertRaises(ValidationError):
            OrderService.transition_order_status(order, Order.Status.DELIVERED, self.manager)

        # 6. Delivery partner confirms pickup
        order = OrderService.transition_order_status(order, Order.Status.PICKED_UP, self.driver)
        order = OrderService.transition_order_status(order, Order.Status.OUT_FOR_DELIVERY, self.driver)

        # 7. Delivery partner cannot complete without valid OTP
        with self.assertRaises(ValidationError):
            OrderService.transition_order_status(order, Order.Status.DELIVERED, self.driver, delivery_otp='0000')

        # 8. Delivery partner completes with valid OTP
        order = OrderService.transition_order_status(
            order, Order.Status.DELIVERED, self.driver, delivery_otp=order.delivery_otp
        )
        self.assertEqual(order.status, Order.Status.DELIVERED)
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)
