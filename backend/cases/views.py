import datetime
from django.http import Http404
from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.decorators import action

from accounts.models import AnonymousSession, User
from accounts.permissions import HasPoliceRole
from dashboard.models import PoliceUnit
from ai_engine.services import analyze_incident

from .models import Case, OfficialReport, CaseNote
from .serializers import (
    CaseSerializer, 
    PoliceCaseListSerializer, 
    PoliceCaseDetailSerializer, 
    OfficialReportSerializer,
    CaseNoteSerializer
)
from cases.services.access_control import (
    get_cases_for_user,
    can_view_case,
    can_update_case,
    can_assign_case
)


# ==========================================
# CITIZEN APIS (No authentication required)
# ==========================================

class CitizenCaseCreateView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        session_id = request.data.get('session_id')
        pin = request.data.get('pin')
        description = request.data.get('description')
        title = request.data.get('title', '')
        
        if not session_id or not pin or not description:
            return Response(
                {"error": "session_id, pin, and description are required."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
        try:
            session = AnonymousSession.objects.get(session_id=session_id, pin=pin)
        except AnonymousSession.DoesNotExist:
            return Response(
                {"error": "Invalid session_id or PIN."}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
            
        # Run Mock AI services
        analysis = analyze_incident(description)
        suggested_unit_name = analysis["recommended_police_unit"]
        
        # Look up matching police unit
        assigned_unit = None
        if suggested_unit_name:
            try:
                assigned_unit = PoliceUnit.objects.get(name__iexact=suggested_unit_name)
            except PoliceUnit.DoesNotExist:
                pass
            
        case = Case.objects.create(
            anonymous_user=session,
            assigned_unit=assigned_unit,
            title=title,
            category=analysis["category"],
            risk_level=analysis["risk_level"],
            urgency_score=analysis["urgency_score"],
            description=description,
            ai_summary=analysis["incident_summary"],
            timeline=analysis["timeline"],
            status="DRAFT"
        )
        
        return Response({
            "case_id": case.id,
            "status": case.status,
            "category": case.category,
            "risk_level": case.risk_level,
            "urgency_score": case.urgency_score,
            "recommended_police_unit": suggested_unit_name,
            "summary": case.ai_summary
        }, status=status.HTTP_201_CREATED)


class CitizenCaseStatusView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        session_id = request.data.get('session_id')
        pin = request.data.get('pin')
        
        if not session_id or not pin:
            return Response(
                {"error": "session_id and pin are required."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
        try:
            session = AnonymousSession.objects.get(session_id=session_id, pin=pin)
        except AnonymousSession.DoesNotExist:
            return Response(
                {"error": "Invalid session_id or PIN."}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
            
        cases = Case.objects.filter(anonymous_user=session)
        result = []
        for case in cases:
            result.append({
                "case_id": case.id,
                "title": case.title,
                "category": case.category,
                "risk_level": case.risk_level,
                "status": case.status,
                "created_at": case.created_at.isoformat() + "Z" if case.created_at else ""
            })
            
        return Response(result, status=status.HTTP_200_OK)


class CitizenCaseReportView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        session_id = request.data.get('session_id')
        pin = request.data.get('pin')
        case_id = request.data.get('case_id')
        
        if not session_id or not pin or not case_id:
            return Response(
                {"error": "session_id, pin, and case_id are required."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
        try:
            session = AnonymousSession.objects.get(session_id=session_id, pin=pin)
        except AnonymousSession.DoesNotExist:
            return Response(
                {"error": "Invalid session_id or PIN."}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
            
        try:
            case = Case.objects.get(id=case_id, anonymous_user=session)
        except Case.DoesNotExist:
            return Response(
                {"error": "Case not found or not associated with this session."}, 
                status=status.HTTP_404_NOT_FOUND
            )
            
        # Prepare evidence files list
        evidence_files = []
        for ev in case.evidences.all():
            evidence_files.append({
                "file_name": ev.file.name.split('/')[-1],
                "sha256_hash": ev.sha256_hash
            })
            
        report_data = {
            "case_id": case.id,
            "category": case.category,
            "risk_level": case.risk_level,
            "urgency_score": case.urgency_score,
            "summary": case.ai_summary,
            "timeline": case.timeline,
            "recommended_police_unit": case.assigned_unit.name if case.assigned_unit else "Pending Allocation",
            "evidence": evidence_files,
            "status": case.status
        }
        
        return Response(report_data, status=status.HTTP_200_OK)


class CitizenAIAnalyzeView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        description = request.data.get('description')
        if not description:
            return Response({"error": "description is required."}, status=status.HTTP_400_BAD_REQUEST)
            
        analysis = analyze_incident(description)
        return Response(analysis, status=status.HTTP_200_OK)


class CitizenReportSubmitView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        session_id = request.data.get('session_id')
        pin = request.data.get('pin')
        case_id = request.data.get('case_id')
        full_name = request.data.get('full_name')
        citizenship_number = request.data.get('citizenship_number')
        phone_number = request.data.get('phone_number')
        
        if not all([session_id, pin, case_id, full_name, citizenship_number, phone_number]):
            return Response(
                {"error": "session_id, pin, case_id, full_name, citizenship_number, and phone_number are required."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
        try:
            session = AnonymousSession.objects.get(session_id=session_id, pin=pin)
        except AnonymousSession.DoesNotExist:
            return Response(
                {"error": "Invalid session_id or PIN."}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
            
        try:
            case = Case.objects.get(id=case_id, anonymous_user=session)
        except Case.DoesNotExist:
            return Response(
                {"error": "Case not found or not associated with this session."}, 
                status=status.HTTP_404_NOT_FOUND
            )
            
        # Store official reporter details (identity is separate from anonymous session data via OneToOne model)
        OfficialReport.objects.update_or_create(
            case=case,
            defaults={
                "full_name": full_name,
                "citizenship_number": citizenship_number,
                "phone_number": phone_number
            }
        )
        
        # Change status from DRAFT to SUBMITTED
        old_status = case.status
        case.status = "SUBMITTED"
        
        # Log submission event
        now = datetime.datetime.utcnow().isoformat() + "Z"
        case.timeline.append({
            "event": "Official Report Submitted",
            "timestamp": now,
            "description": f"Incident report formally submitted by reporter. Status transitioned from {old_status} to SUBMITTED."
        })
        case.save()
        
        return Response({
            "message": "Report submitted successfully.",
            "case_id": case.id,
            "status": case.status
        }, status=status.HTTP_200_OK)


# ==========================================
# POLICE APIS (JWT & Role Protected)
# ==========================================

class PoliceCaseViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, HasPoliceRole]

    def get_queryset(self):
        return get_cases_for_user(self.request.user)

    def get_case_or_403(self, pk):
        try:
            case = Case.objects.get(pk=pk)
        except Case.DoesNotExist:
            raise Http404
        return case

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = PoliceCaseListSerializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None, *args, **kwargs):
        case = self.get_case_or_403(pk)
        if not can_view_case(request.user, case):
            return Response(
                {"error": "You do not have permission to view this case."}, 
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = PoliceCaseDetailSerializer(case)
        return Response(serializer.data)

    @action(detail=True, methods=['patch'], url_path='status')
    def update_status(self, request, pk=None):
        case = self.get_case_or_403(pk)
        user = request.user
        
        if not can_update_case(user, case):
            return Response(
                {"error": "You do not have permission to update this case."}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        new_status = request.data.get('status')
        if not new_status or new_status not in dict(Case.STATUS_CHOICES):
            return Response(
                {"error": f"Invalid status. Choose from: {list(dict(Case.STATUS_CHOICES).keys())}"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        old_status = case.status
        case.status = new_status
        
        # Append status change to timeline
        now = datetime.datetime.utcnow().isoformat() + "Z"
        case.timeline.append({
            "event": "Status Updated",
            "timestamp": now,
            "description": f"Status changed from {old_status} to {new_status} by {user.username} ({user.role})."
        })
        case.save()
        return Response(PoliceCaseDetailSerializer(case).data)

    @action(detail=True, methods=['post'], url_path='assign')
    def assign_case(self, request, pk=None):
        case = self.get_case_or_403(pk)
        user = request.user
        
        if not can_assign_case(user, case):
            return Response(
                {"error": "You do not have permission to assign this case."}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        officer_id = request.data.get('officer_id')
        if not officer_id:
            return Response({"error": "officer_id is required."}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            officer = User.objects.get(id=officer_id)
        except User.DoesNotExist:
            return Response({"error": "Officer not found."}, status=status.HTTP_400_BAD_REQUEST)
            
        if officer.role != "OFFICER":
            return Response(
                {"error": "Assigned user must have the role of OFFICER."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
        # Supervisor and Unit Admin can only assign officers from their own police_unit
        if user.role in ["SUPERVISOR", "UNIT_ADMIN"]:
            if officer.police_unit != user.police_unit:
                return Response(
                    {"error": "You can only assign officers from your own police unit."}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        case.assigned_officer = officer
        
        now = datetime.datetime.utcnow().isoformat() + "Z"
        case.timeline.append({
            "event": "Officer Assigned",
            "timestamp": now,
            "description": f"Case assigned to officer '{officer.username}' by {user.username}."
        })
        case.save()
        return Response(PoliceCaseDetailSerializer(case).data)

    @action(detail=True, methods=['post'], url_path='note')
    def add_note(self, request, pk=None):
        case = self.get_case_or_403(pk)
        user = request.user
        
        if not can_view_case(user, case):
            return Response(
                {"error": "You do not have permission to access this case."}, 
                status=status.HTTP_403_FORBIDDEN
            )
            
        note_text = request.data.get('note')
        if not note_text:
            return Response({"error": "note is required."}, status=status.HTTP_400_BAD_REQUEST)
            
        case_note = CaseNote.objects.create(
            case=case,
            author=user,
            note=note_text
        )
        
        now = datetime.datetime.utcnow().isoformat() + "Z"
        case.timeline.append({
            "event": "Officer Note Added",
            "timestamp": now,
            "description": f"{user.username} ({user.role}): {note_text}"
        })
        case.save()
        return Response(CaseNoteSerializer(case_note).data, status=status.HTTP_201_CREATED)
