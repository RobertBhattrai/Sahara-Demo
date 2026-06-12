from rest_framework import serializers
from .models import Case, OfficialReport, CaseNote
from accounts.serializers import AnonymousSessionSerializer, UserSerializer
from dashboard.serializers import PoliceUnitSerializer
from evidence.serializers import EvidenceSerializer

class OfficialReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = OfficialReport
        fields = ['id', 'case', 'full_name', 'citizenship_number', 'phone_number', 'submitted_at']
        read_only_fields = ['id', 'submitted_at']


class CaseNoteSerializer(serializers.ModelSerializer):
    author_details = UserSerializer(source='author', read_only=True)

    class Meta:
        model = CaseNote
        fields = ['id', 'case', 'author', 'author_details', 'note', 'created_at']
        read_only_fields = ['id', 'author', 'created_at']


class CaseSerializer(serializers.ModelSerializer):
    anonymous_user_details = AnonymousSessionSerializer(source='anonymous_user', read_only=True)
    assigned_unit_details = PoliceUnitSerializer(source='assigned_unit', read_only=True)
    assigned_officer_details = UserSerializer(source='assigned_officer', read_only=True)
    evidences = EvidenceSerializer(many=True, read_only=True)
    official_report = OfficialReportSerializer(read_only=True)

    class Meta:
        model = Case
        fields = [
            'id', 
            'anonymous_user', 
            'anonymous_user_details',
            'assigned_unit', 
            'assigned_unit_details',
            'assigned_officer', 
            'assigned_officer_details',
            'title',
            'category', 
            'risk_level', 
            'urgency_score', 
            'description', 
            'ai_summary', 
            'timeline', 
            'status', 
            'created_at',
            'evidences',
            'official_report'
        ]
        read_only_fields = [
            'id', 
            'category', 
            'risk_level', 
            'urgency_score', 
            'ai_summary', 
            'timeline', 
            'created_at'
        ]


class PoliceCaseListSerializer(serializers.ModelSerializer):
    assigned_unit_name = serializers.CharField(source='assigned_unit.name', read_only=True)
    assigned_officer_username = serializers.CharField(source='assigned_officer.username', read_only=True)

    class Meta:
        model = Case
        fields = [
            'id', 
            'title', 
            'category', 
            'risk_level', 
            'urgency_score', 
            'status', 
            'assigned_unit_name', 
            'assigned_officer_username', 
            'created_at'
        ]


class PoliceCaseDetailSerializer(serializers.ModelSerializer):
    anonymous_user_details = AnonymousSessionSerializer(source='anonymous_user', read_only=True)
    assigned_unit_details = PoliceUnitSerializer(source='assigned_unit', read_only=True)
    assigned_officer_details = UserSerializer(source='assigned_officer', read_only=True)
    evidences = EvidenceSerializer(many=True, read_only=True)
    notes = CaseNoteSerializer(many=True, read_only=True)
    official_report = serializers.SerializerMethodField()

    class Meta:
        model = Case
        fields = [
            'id',
            'anonymous_user',
            'anonymous_user_details',
            'assigned_unit',
            'assigned_unit_details',
            'assigned_officer',
            'assigned_officer_details',
            'title',
            'category',
            'risk_level',
            'urgency_score',
            'description',
            'ai_summary',
            'timeline',
            'status',
            'created_at',
            'evidences',
            'notes',
            'official_report'
        ]

    def get_official_report(self, obj):
        # Only return official report details if status is SUBMITTED or beyond
        if obj.status != "DRAFT":
            try:
                report = obj.official_report
                return OfficialReportSerializer(report).data
            except Exception:
                return None
        return None
