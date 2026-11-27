from rest_framework import permissions

class IsAdminRole(permissions.BasePermission):
    """Allows access only to Admin role or superusers."""
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and
            (request.user.role == 'ADMIN' or request.user.is_superuser or request.user.is_staff)
        )

class IsRestaurantManager(permissions.BasePermission):
    """Allows access to users with RESTAURANT_MANAGER or ADMIN role."""
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and
            (request.user.role == 'RESTAURANT_MANAGER' or request.user.role == 'ADMIN' or request.user.is_superuser)
        )

class IsDeliveryPartner(permissions.BasePermission):
    """Allows access to users with DELIVERY_PARTNER or ADMIN role."""
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and
            (request.user.role == 'DELIVERY_PARTNER' or request.user.role == 'ADMIN' or request.user.is_superuser)
        )

class IsCustomer(permissions.BasePermission):
    """Allows access to authenticated customers."""
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and
            (request.user.role == 'CUSTOMER' or request.user.role == 'ADMIN' or request.user.is_superuser)
        )

class IsOwnerOrAdmin(permissions.BasePermission):
    """Object-level permission to only allow owners of an object to edit it."""
    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser or getattr(request.user, 'role', '') == 'ADMIN':
            return True
        user_field = getattr(obj, 'user', getattr(obj, 'customer', None))
        return user_field == request.user
