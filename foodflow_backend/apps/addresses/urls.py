from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.addresses.views import AddressViewSet

router = DefaultRouter()
router.register(r'', AddressViewSet, basename='address')

urlpatterns = [
    path('', include(router.urls)),
]
