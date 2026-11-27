from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.addresses.models import Address
from apps.addresses.serializers import AddressSerializer

class AddressViewSet(viewsets.ModelViewSet):
    """CRUD operations for customer delivery addresses."""
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'], url_path='set-default')
    def set_default(self, request, pk=None):
        address = self.get_object()
        address.is_default = True
        address.save()
        return Response({'success': True, 'message': 'Default address updated'}, status=status.HTTP_200_OK)
