from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.routers import DefaultRouter

from accounts.views import AnonymousSessionCreateView, LogoutView
from cases.views import (
    CitizenCaseCreateView, 
    CitizenCaseStatusView, 
    CitizenCaseReportView, 
    CitizenAIAnalyzeView,
    CitizenReportSubmitView,
    PoliceCaseViewSet
)
from evidence.views import EvidenceUploadView

router = DefaultRouter()
router.register(r'police/cases', PoliceCaseViewSet, basename='police-cases')

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Auth APIs
    path('api/auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/logout/', LogoutView.as_view(), name='auth_logout'),
    
    # Citizen APIs
    path('api/session/create/', AnonymousSessionCreateView.as_view(), name='citizen_session_create'),
    path('api/ai/analyze/', CitizenAIAnalyzeView.as_view(), name='citizen_ai_analyze'),
    path('api/cases/create/', CitizenCaseCreateView.as_view(), name='citizen_case_create'),
    path('api/evidence/upload/', EvidenceUploadView.as_view(), name='citizen_evidence_upload'),
    path('api/cases/generate-report/', CitizenCaseReportView.as_view(), name='citizen_case_report'),
    path('api/cases/status/', CitizenCaseStatusView.as_view(), name='citizen_case_status'),
    path('api/report/submit/', CitizenReportSubmitView.as_view(), name='citizen_report_submit'),
    
    # Police APIs (includes /api/police/cases/, /api/police/cases/<id>/, etc.)
    path('api/', include(router.urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

