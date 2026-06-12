from rest_framework import serializers
from .models import Evidence

class EvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evidence
        fields = ['id', 'case', 'file', 'sha256_hash', 'uploaded_at']
        read_only_fields = ['id', 'sha256_hash', 'uploaded_at']
