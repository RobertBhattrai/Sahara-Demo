from rest_framework import serializers
from .models import User, AnonymousSession
from dashboard.serializers import PoliceUnitSerializer

class AnonymousSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnonymousSession
        fields = ['id', 'session_id', 'pin', 'created_at']
        read_only_fields = ['id', 'session_id', 'pin', 'created_at']


class UserSerializer(serializers.ModelSerializer):
    police_unit_details = PoliceUnitSerializer(source='police_unit', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'police_unit', 'police_unit_details']
        read_only_fields = ['id']
        extra_kwargs = {
            'password': {'write_only': True, 'required': False}
        }

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = super().create(validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user
