from rest_framework import serializers
from apps.addresses.models import Address

class AddressSerializer(serializers.ModelSerializer):
    formatted_address = serializers.ReadOnlyField()

    class Meta:
        model = Address
        fields = [
            'id', 'title', 'house_flat', 'street_area', 'landmark',
            'city', 'postal_code', 'latitude', 'longitude', 'is_default',
            'formatted_address', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        # If this is the user's first address, automatically make it default
        if not Address.objects.filter(user=validated_data['user']).exists():
            validated_data['is_default'] = True
        return super().create(validated_data)
