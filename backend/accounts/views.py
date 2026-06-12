import random
import string
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import AnonymousSession
from .serializers import AnonymousSessionSerializer

class AnonymousSessionCreateView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        # Generate SH-XXXX-XXXX session id
        part1 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        part2 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        session_id = f"SH-{part1}-{part2}"
        
        # Ensure uniqueness
        while AnonymousSession.objects.filter(session_id=session_id).exists():
            part1 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
            part2 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
            session_id = f"SH-{part1}-{part2}"

        # Support submitted PIN or generate one
        pin = request.data.get('pin')
        if not pin or not (isinstance(pin, str) and len(pin) == 6 and pin.isdigit()):
            pin = ''.join(random.choices(string.digits, k=6))
        
        session = AnonymousSession.objects.create(session_id=session_id, pin=pin)
        
        return Response({
            "session_id": session.session_id,
            "pin": session.pin,
            "message": "Keep this Session ID and PIN safe to track your case."
        }, status=status.HTTP_201_CREATED)



class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # JWT logout is primarily handled on the client side (destroying the tokens), 
        # but we provide a success endpoint for clean logout flows.
        return Response({"message": "Successfully logged out."}, status=status.HTTP_200_OK)
