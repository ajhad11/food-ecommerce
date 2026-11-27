from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

from apps.accounts.models import UserProfile
from apps.addresses.models import Address
from apps.restaurants.models import Restaurant, RestaurantStaff
from apps.menu.models import MenuCategory, FoodItem, FoodVariant, FoodAddon
from apps.deliveries.models import DeliveryPartnerProfile, DeliveryAssignment
from apps.promotions.models import Coupon
from apps.orders.models import Order, OrderItem, OrderStatusHistory

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds initial test data for FoodFlow (Roles, Restaurants, Menus, Coupons, Sample Orders)'

    def handle(self, *args, **options):
        self.stdout.write("Starting FoodFlow database seeding...")

        # 1. Seed Users
        # Admin
        admin_user, _ = User.objects.get_or_create(
            email='admin@foodflow.com',
            defaults={
                'username': 'admin',
                'first_name': 'Super',
                'last_name': 'Admin',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
                'is_verified': True,
                'phone_number': '+91 9876543210'
            }
        )
        admin_user.set_password('Admin@123')
        admin_user.save()
        UserProfile.objects.get_or_create(user=admin_user)

        # Restaurant Manager
        manager_user, _ = User.objects.get_or_create(
            email='manager@spicecraft.com',
            defaults={
                'username': 'spice_manager',
                'first_name': 'Aarif',
                'last_name': 'Rahman',
                'role': User.Role.RESTAURANT_MANAGER,
                'is_verified': True,
                'phone_number': '+91 9845012345'
            }
        )
        manager_user.set_password('Manager@123')
        manager_user.save()
        UserProfile.objects.get_or_create(user=manager_user)

        # Delivery Partner
        driver_user, _ = User.objects.get_or_create(
            email='driver@foodflow.com',
            defaults={
                'username': 'speedy_driver',
                'first_name': 'Rahul',
                'last_name': 'Verma',
                'role': User.Role.DELIVERY_PARTNER,
                'is_verified': True,
                'phone_number': '+91 9740123456'
            }
        )
        driver_user.set_password('Driver@123')
        driver_user.save()
        UserProfile.objects.get_or_create(user=driver_user)
        DeliveryPartnerProfile.objects.get_or_create(
            user=driver_user,
            defaults={
                'vehicle_type': 'Motorcycle',
                'vehicle_number': 'KL-11-BV-4021',
                'license_number': 'DL-KL-202200192',
                'is_online': True,
                'is_approved': True,
                'total_deliveries': 42,
                'total_earnings': Decimal('1470.00')
            }
        )

        # Customer
        customer_user, _ = User.objects.get_or_create(
            email='customer@foodflow.com',
            defaults={
                'username': 'john_customer',
                'first_name': 'John',
                'last_name': 'Doe',
                'role': User.Role.CUSTOMER,
                'is_verified': True,
                'phone_number': '+91 9123456789'
            }
        )
        customer_user.set_password('Customer@123')
        customer_user.save()
        UserProfile.objects.get_or_create(user=customer_user, defaults={'loyalty_points': 120})

        # 2. Seed Addresses for Customer
        addr1, _ = Address.objects.get_or_create(
            user=customer_user,
            title='Home',
            defaults={
                'house_flat': 'Flat 4B, Coral Heights',
                'street_area': 'Beach Road, Calicut',
                'landmark': 'Near Lighthouse Cafe',
                'city': 'Kozhikode',
                'postal_code': '673001',
                'latitude': Decimal('11.258800'),
                'longitude': Decimal('75.780400'),
                'is_default': True,
            }
        )
        Address.objects.get_or_create(
            user=customer_user,
            title='Office',
            defaults={
                'house_flat': 'Tech Hub 3rd Floor',
                'street_area': 'Cyberpark, Mavoor Road',
                'landmark': 'Opposite Metro Station',
                'city': 'Kozhikode',
                'postal_code': '673016',
                'latitude': Decimal('11.272100'),
                'longitude': Decimal('75.821300'),
                'is_default': False,
            }
        )

        # 3. Seed Restaurants
        r1, _ = Restaurant.objects.get_or_create(
            name='The Spice Craft Kitchen',
            defaults={
                'owner': manager_user,
                'description': 'Authentic Dum Biryanis, rich Mughlai gravies, and aromatic Kebabs crafted with heritage spices.',
                'cuisine_type': 'Biryani, North Indian, Mughlai',
                'address': 'Ground Floor, City Center Mall, Mavoor Road, Kozhikode',
                'phone_number': '+91 495 2721000',
                'email': 'orders@spicecraft.com',
                'is_active': True,
                'is_approved': True,
                'rating': Decimal('4.8'),
                'total_ratings': 240,
                'estimated_delivery_time': 28,
                'cost_for_two': Decimal('450.00'),
                'commission_rate': Decimal('15.00')
            }
        )
        RestaurantStaff.objects.get_or_create(restaurant=r1, user=manager_user, defaults={'role': 'MANAGER'})

        r2, _ = Restaurant.objects.get_or_create(
            name='Burger Forge & Co.',
            defaults={
                'owner': manager_user,
                'description': 'Smash patties, gourmet brioche burgers, crispy loaded fries, and thick artisanal shakes.',
                'cuisine_type': 'Burgers, American, Fast Food',
                'address': 'Shop 12, Food Square, Beach Promenade, Kozhikode',
                'phone_number': '+91 495 2334000',
                'email': 'hello@burgerforge.com',
                'is_active': True,
                'is_approved': True,
                'rating': Decimal('4.7'),
                'total_ratings': 185,
                'estimated_delivery_time': 22,
                'cost_for_two': Decimal('380.00'),
                'commission_rate': Decimal('15.00')
            }
        )

        r3, _ = Restaurant.objects.get_or_create(
            name='Wok & Roll Asian Bistro',
            defaults={
                'owner': admin_user,
                'description': 'Authentic Asian stir-fry, sizzling dim sums, Hakka noodles, and rich ramen bowls.',
                'cuisine_type': 'Pan-Asian, Chinese, Thai',
                'address': '4th Floor, HiLite Mall, Calicut',
                'phone_number': '+91 495 2445000',
                'is_active': True,
                'is_approved': True,
                'rating': Decimal('4.6'),
                'total_ratings': 142,
                'estimated_delivery_time': 32,
                'cost_for_two': Decimal('520.00'),
                'commission_rate': Decimal('15.00')
            }
        )

        r4, _ = Restaurant.objects.get_or_create(
            name='Green Oasis Cafe',
            defaults={
                'owner': admin_user,
                'description': 'Fresh organic salads, nutrient smoothie bowls, artisanal avocado toasts, and cold brew coffees.',
                'cuisine_type': 'Healthy, Salads, Vegan, Cafe',
                'address': 'Bypass Road, Pt Usha Road, Kozhikode',
                'phone_number': '+91 495 2556000',
                'is_active': True,
                'is_approved': True,
                'rating': Decimal('4.9'),
                'total_ratings': 98,
                'estimated_delivery_time': 20,
                'cost_for_two': Decimal('320.00'),
                'commission_rate': Decimal('15.00')
            }
        )

        # 4. Seed Menu for Restaurant 1 (The Spice Craft Kitchen)
        cat_biryani, _ = MenuCategory.objects.get_or_create(restaurant=r1, name='Signature Biryanis', defaults={'display_order': 1})
        cat_gravy, _ = MenuCategory.objects.get_or_create(restaurant=r1, name='Mughlai Curries', defaults={'display_order': 2})
        cat_breads, _ = MenuCategory.objects.get_or_create(restaurant=r1, name='Tandoor & Breads', defaults={'display_order': 3})
        cat_beverages, _ = MenuCategory.objects.get_or_create(restaurant=r1, name='Desserts & Drinks', defaults={'display_order': 4})

        # Food Items
        item_biryani, _ = FoodItem.objects.get_or_create(
            restaurant=r1,
            name='Royal Dum Chicken Biryani',
            defaults={
                'category': cat_biryani,
                'description': 'Slow-cooked aromatic basmati rice layered with succulent marinated chicken, saffron, and fried onions. Served with mirchi ka salan and raita.',
                'price': Decimal('280.00'),
                'discount_price': Decimal('249.00'),
                'is_veg': False,
                'is_available': True,
                'is_recommended': True,
                'preparation_time': 25,
                'rating': Decimal('4.9')
            }
        )
        FoodVariant.objects.get_or_create(food_item=item_biryani, name='Regular (1 Person)', defaults={'price': Decimal('249.00')})
        FoodVariant.objects.get_or_create(food_item=item_biryani, name='Family Pack (3 Persons)', defaults={'price': Decimal('680.00')})
        FoodAddon.objects.get_or_create(food_item=item_biryani, name='Extra Raita', defaults={'price': Decimal('30.00')})
        FoodAddon.objects.get_or_create(food_item=item_biryani, name='Boiled Egg (2 pcs)', defaults={'price': Decimal('40.00')})

        item_butter_chicken, _ = FoodItem.objects.get_or_create(
            restaurant=r1,
            name='Smoked Butter Chicken',
            defaults={
                'category': cat_gravy,
                'description': 'Charcoal-grilled chicken tikka simmered in a velvety tomato, butter, and cashew cream gravy with fenugreek leaves.',
                'price': Decimal('320.00'),
                'discount_price': Decimal('299.00'),
                'is_veg': False,
                'is_available': True,
                'is_recommended': True,
                'preparation_time': 20,
                'rating': Decimal('4.8')
            }
        )

        item_paneer_tikka, _ = FoodItem.objects.get_or_create(
            restaurant=r1,
            name='Paneer Tikka Masala',
            defaults={
                'category': cat_gravy,
                'description': 'Charred cottage cheese cubes in a spiced onion-tomato masala topped with fresh cream and coriander.',
                'price': Decimal('260.00'),
                'is_veg': True,
                'is_available': True,
                'is_recommended': True,
                'preparation_time': 18,
                'rating': Decimal('4.7')
            }
        )

        item_naan, _ = FoodItem.objects.get_or_create(
            restaurant=r1,
            name='Garlic Butter Naan',
            defaults={
                'category': cat_breads,
                'description': 'Clay-oven baked leavened flatbread brushed with roasted garlic butter and cilantro.',
                'price': Decimal('60.00'),
                'is_veg': True,
                'is_available': True,
                'preparation_time': 10,
                'rating': Decimal('4.6')
            }
        )

        item_gulab, _ = FoodItem.objects.get_or_create(
            restaurant=r1,
            name='Hot Gulab Jamun (2 pcs)',
            defaults={
                'category': cat_beverages,
                'description': 'Golden milk-solid dumplings soaked in warm rose and cardamom scented sugar syrup.',
                'price': Decimal('80.00'),
                'is_veg': True,
                'is_available': True,
                'preparation_time': 5,
                'rating': Decimal('4.8')
            }
        )

        # 5. Seed Menu for Restaurant 2 (Burger Forge & Co.)
        cat_burgers, _ = MenuCategory.objects.get_or_create(restaurant=r2, name='Smash Burgers', defaults={'display_order': 1})
        cat_sides, _ = MenuCategory.objects.get_or_create(restaurant=r2, name='Loaded Sides', defaults={'display_order': 2})

        item_smash, _ = FoodItem.objects.get_or_create(
            restaurant=r2,
            name='Classic Double Smash Burger',
            defaults={
                'category': cat_burgers,
                'description': 'Two smashed beef-style patties with caramelized crust, melted American cheddar, house secret sauce, and dill pickles in toasted brioche.',
                'price': Decimal('240.00'),
                'discount_price': Decimal('219.00'),
                'is_veg': False,
                'is_available': True,
                'is_recommended': True,
                'preparation_time': 15,
                'rating': Decimal('4.8')
            }
        )
        FoodAddon.objects.get_or_create(food_item=item_smash, name='Extra Cheddar Cheese Slice', defaults={'price': Decimal('35.00')})
        FoodAddon.objects.get_or_create(food_item=item_smash, name='Crispy Bacon Strip', defaults={'price': Decimal('50.00')})

        item_veg_burger, _ = FoodItem.objects.get_or_create(
            restaurant=r2,
            name='Crispy Truffle Mushroom Burger',
            defaults={
                'category': cat_burgers,
                'description': 'Panko-crusted portobello mushroom stuffed with gouda cheese, truffle aioli, and baby arugula.',
                'price': Decimal('220.00'),
                'is_veg': True,
                'is_available': True,
                'is_recommended': True,
                'preparation_time': 15,
                'rating': Decimal('4.7')
            }
        )

        item_fries, _ = FoodItem.objects.get_or_create(
            restaurant=r2,
            name='Peri Peri Seasoned Crinkle Fries',
            defaults={
                'category': cat_sides,
                'description': 'Extra crispy golden fries tossed in house peri-peri dust served with garlic mayo dip.',
                'price': Decimal('110.00'),
                'is_veg': True,
                'is_available': True,
                'preparation_time': 10,
                'rating': Decimal('4.6')
            }
        )

        # 6. Seed Coupons
        Coupon.objects.get_or_create(
            code='FOODFLOW50',
            defaults={
                'description': '50% off on your favorite food up to ₹100',
                'discount_percentage': Decimal('50.00'),
                'max_discount': Decimal('100.00'),
                'min_order_value': Decimal('199.00'),
                'valid_until': timezone.now() + timedelta(days=60),
                'is_active': True
            }
        )
        Coupon.objects.get_or_create(
            code='WELCOME100',
            defaults={
                'description': 'Flat ₹100 discount on orders above ₹399',
                'flat_discount': Decimal('100.00'),
                'min_order_value': Decimal('399.00'),
                'valid_until': timezone.now() + timedelta(days=90),
                'is_active': True
            }
        )
        Coupon.objects.get_or_create(
            code='FREEDEL',
            defaults={
                'description': 'Free delivery discount on orders above ₹149',
                'flat_discount': Decimal('40.00'),
                'min_order_value': Decimal('149.00'),
                'valid_until': timezone.now() + timedelta(days=90),
                'is_active': True
            }
        )

        # 7. Seed Sample Orders
        sample_order, created = Order.objects.get_or_create(
            order_number='FF-20261017-DEMO1',
            defaults={
                'customer': customer_user,
                'restaurant': r1,
                'delivery_partner': driver_user,
                'status': Order.Status.OUT_FOR_DELIVERY,
                'delivery_address_title': addr1.title,
                'delivery_address_text': addr1.formatted_address,
                'delivery_phone': customer_user.phone_number,
                'subtotal': Decimal('548.00'),
                'tax_amount': Decimal('27.40'),
                'delivery_fee': Decimal('0.00'),
                'discount_amount': Decimal('100.00'),
                'total_amount': Decimal('475.40'),
                'commission_amount': Decimal('82.20'),
                'delivery_partner_earning': Decimal('35.00'),
                'restaurant_net_payout': Decimal('465.80'),
                'payment_method': Order.PaymentMethod.COD,
                'payment_status': Order.PaymentStatus.PENDING,
                'delivery_otp': '7823',
                'pickup_code': '4192',
                'special_instructions': 'Please ring the bell twice and leave near doorstep.',
                'estimated_prep_time': 25,
            }
        )
        if created:
            OrderItem.objects.create(
                order=sample_order,
                food_item=item_biryani,
                item_name=item_biryani.name,
                item_price=Decimal('249.00'),
                quantity=2,
                total_price=Decimal('498.00')
            )
            OrderItem.objects.create(
                order=sample_order,
                food_item=item_naan,
                item_name=item_naan.name,
                item_price=Decimal('60.00'),
                quantity=1,
                total_price=Decimal('60.00')
            )
            OrderStatusHistory.objects.create(order=sample_order, status=Order.Status.PENDING, notes="Order placed by customer")
            OrderStatusHistory.objects.create(order=sample_order, status=Order.Status.ACCEPTED, notes="Accepted by restaurant")
            OrderStatusHistory.objects.create(order=sample_order, status=Order.Status.PREPARING, notes="Food being prepared in kitchen")
            OrderStatusHistory.objects.create(order=sample_order, status=Order.Status.READY_FOR_PICKUP, notes="Packed and ready for pickup")
            OrderStatusHistory.objects.create(order=sample_order, status=Order.Status.PICKED_UP, notes="Picked up by Rahul Verma")
            OrderStatusHistory.objects.create(order=sample_order, status=Order.Status.OUT_FOR_DELIVERY, notes="On the way to customer")

            DeliveryAssignment.objects.create(
                order=sample_order,
                delivery_partner=driver_user,
                status=DeliveryAssignment.AssignmentStatus.ACCEPTED,
                accepted_at=timezone.now() - timedelta(minutes=20),
                picked_up_at=timezone.now() - timedelta(minutes=8)
            )

        self.stdout.write(self.style.SUCCESS("FoodFlow database seeded successfully!"))
        self.stdout.write("""
Test Accounts Ready:
  Administrator:       admin@foodflow.com       / Admin@123
  Restaurant Manager:  manager@spicecraft.com  / Manager@123
  Delivery Partner:    driver@foodflow.com      / Driver@123
  Customer:            customer@foodflow.com    / Customer@123
""")
