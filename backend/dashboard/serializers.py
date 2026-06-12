from rest_framework import serializers
from .models import PoliceUnit

class PoliceUnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = PoliceUnit
        fields = '__all__'
