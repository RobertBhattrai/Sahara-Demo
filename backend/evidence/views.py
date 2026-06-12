from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from accounts.models import AnonymousSession
from cases.models import Case
from .models import Evidence
from .serializers import EvidenceSerializer

class EvidenceUploadView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        case_id = request.data.get('case_id') or request.data.get('case')
        session_id = request.data.get('session_id')
        pin = request.data.get('pin')
        file_obj = request.FILES.get('file')

        if not case_id or not session_id or not pin or not file_obj:
            return Response(
                {"error": "case_id, session_id, pin, and file are required."},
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

        # Create the evidence object (which automatically calculates the SHA256 of the uploaded file)
        evidence = Evidence.objects.create(
            case=case,
            file=file_obj
        )

        return Response({
            "evidence_id": evidence.id,
            "sha256_hash": evidence.sha256_hash,
            "message": "Evidence uploaded and integrity hash generated."
        }, status=status.HTTP_201_CREATED)
