import 'package:flutter/foundation.dart';

class ApiConstants {
  ApiConstants._();

  // Dynamic base URL resolver:
  // Android Emulator uses 10.0.2.2, Web/Desktop uses 127.0.0.1, physical device uses custom IP.
  static String get baseUrl {
    if (kIsWeb) {
      return 'http://127.0.0.1:8000/api/v1';
    } else if (defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:8000/api/v1';
    } else {
      return 'http://127.0.0.1:8000/api/v1';
    }
  }

  // Auth endpoints
  static const String register = '/auth/register/';
  static const String login = '/auth/login/';
  static const String tokenRefresh = '/auth/token/refresh/';
  static const String currentUser = '/auth/me/';
  static const String logout = '/auth/logout/';
  static const String passwordReset = '/auth/password-reset/';

  // Restaurants & Menus
  static const String restaurants = '/restaurants/';
  static const String foodItems = '/food-items/';
  static const String restaurantDashboard = '/restaurants/dashboard/';
  static const String restaurantMenu = '/restaurant/menu/';

  // Cart
  static const String cart = '/cart/';
  static const String cartItems = '/cart/items/';
  static const String clearCart = '/cart/clear/';
  static const String applyCoupon = '/cart/apply-coupon/';
  static const String removeCoupon = '/cart/remove-coupon/';

  // Addresses
  static const String addresses = '/addresses/';

  // Orders
  static const String orders = '/orders/';

  // Delivery
  static const String deliveryDashboard = '/delivery/dashboard/';
  static const String deliveryAvailability = '/delivery/toggle-availability/';
  static const String deliveryAssignments = '/delivery/assignments/';

  // Admin
  static const String adminDashboard = '/admin/dashboard/';
  static const String adminUsers = '/admin/users/';

  // Promotions
  static const String coupons = '/promotions/coupons/';
}
