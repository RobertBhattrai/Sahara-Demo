from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import User, AnonymousSession
from dashboard.models import PoliceUnit
from cases.models import Case, OfficialReport, CaseNote
from evidence.models import Evidence
import json
import hashlib

class SaharaAPITestCase(APITestCase):

    def setUp(self):
        # 1. Create Police Units
        self.cyber_unit = PoliceUnit.objects.create(
            name="Cyber Bureau", 
            description="Cyber threats and hacking"
        )
        self.women_unit = PoliceUnit.objects.create(
            name="Women and Children Service Directorate", 
            description="Domestic violence and safety"
        )
        self.local_unit = PoliceUnit.objects.create(
            name="Local Police Station", 
            description="General cases"
        )

        # 2. Create Police Users
        self.sys_admin = User.objects.create_user(
            username="sysadmin", 
            email="sysadmin@sahara.gov", 
            password="password123", 
            role="SYSTEM_ADMIN"
        )
        self.cyber_supervisor = User.objects.create_user(
            username="cybersup", 
            email="cybersup@sahara.gov", 
            password="password123", 
            role="SUPERVISOR", 
            police_unit=self.cyber_unit
        )
        self.cyber_officer1 = User.objects.create_user(
            username="cyberoff1", 
            email="cyberoff1@sahara.gov", 
            password="password123", 
            role="OFFICER", 
            police_unit=self.cyber_unit
        )
        self.cyber_officer2 = User.objects.create_user(
            username="cyberoff2", 
            email="cyberoff2@sahara.gov", 
            password="password123", 
            role="OFFICER", 
            police_unit=self.cyber_unit
        )
        self.women_officer = User.objects.create_user(
            username="womenoff", 
            email="womenoff@sahara.gov", 
            password="password123", 
            role="OFFICER", 
            police_unit=self.women_unit
        )

    def test_anonymous_citizen_workflow(self):
        # A. Create Anonymous Session (with generated PIN)
        url_create_session = reverse('citizen_session_create')
        response = self.client.post(url_create_session)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('session_id', response.data)
        self.assertIn('pin', response.data)
        self.assertIn('message', response.data)
        
        session_id = response.data['session_id']
        pin = response.data['pin']

        # B. Analyze incident preview
        url_analyze = reverse('citizen_ai_analyze')
        description = "Someone is threatening to post my private photos online."
        response = self.client.post(url_analyze, {"description": description}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['category'], "Cyber Harassment")
        self.assertEqual(response.data['risk_level'], "High")
        self.assertEqual(response.data['recommended_police_unit'], "Cyber Bureau")
        self.assertIn('rights_information', response.data)
        self.assertIn('safety_recommendations', response.data)

        # C. Create Case (starts as DRAFT)
        url_create_case = reverse('citizen_case_create')
        case_payload = {
            "session_id": session_id,
            "pin": pin,
            "description": description,
            "title": "Online blackmail case"
        }
        response = self.client.post(url_create_case, case_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['category'], "Cyber Harassment")
        self.assertEqual(response.data['status'], "DRAFT")
        self.assertEqual(response.data['recommended_police_unit'], "Cyber Bureau")
        
        case_id = response.data['case_id']

        # D. Upload Evidence File & check SHA-256 integrity
        url_upload = reverse('citizen_evidence_upload')
        file_content = b"Mock evidence video/document file content"
        test_file = SimpleUploadedFile("evidence_doc.txt", file_content, content_type="text/plain")
        
        upload_payload = {
            "case_id": case_id,
            "session_id": session_id,
            "pin": pin,
            "file": test_file
        }
        response = self.client.post(url_upload, upload_payload, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        expected_hash = hashlib.sha256(file_content).hexdigest()
        self.assertEqual(response.data['sha256_hash'], expected_hash)
        self.assertIn('message', response.data)
        self.assertEqual(response.data['evidence_id'], 1)

        # E. Check Status API
        url_status = reverse('citizen_case_status')
        status_payload = {
            "session_id": session_id,
            "pin": pin
        }
        response = self.client.post(url_status, status_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['case_id'], case_id)
        self.assertEqual(response.data[0]['status'], "DRAFT")
        self.assertEqual(response.data[0]['title'], "Online blackmail case")

        # F. Generate Verification Report
        url_report = reverse('citizen_case_report')
        report_payload = {
            "session_id": session_id,
            "pin": pin,
            "case_id": case_id
        }
        response = self.client.post(url_report, report_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['case_id'], case_id)
        self.assertEqual(len(response.data['evidence']), 1)
        self.assertEqual(response.data['evidence'][0]['sha256_hash'], expected_hash)
        self.assertEqual(response.data['status'], "DRAFT")

        # G. Submit Official Report
        url_submit_report = reverse('citizen_report_submit')
        submit_payload = {
            "session_id": session_id,
            "pin": pin,
            "case_id": case_id,
            "full_name": "John Doe",
            "citizenship_number": "CT-12345",
            "phone_number": "+1234567890"
        }
        response = self.client.post(url_submit_report, submit_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], "SUBMITTED")
        self.assertEqual(response.data['case_id'], case_id)
        
        # Verify database changes
        case = Case.objects.get(id=case_id)
        self.assertEqual(case.status, "SUBMITTED")
        self.assertTrue(OfficialReport.objects.filter(case=case).exists())
        self.assertEqual(case.official_report.full_name, "John Doe")

    def test_police_jwt_and_hierarchical_rbac(self):
        # Pre-populate some cases
        session = AnonymousSession.objects.create(session_id="SH-TEST-1234", pin="123456")
        
        case_cyber1 = Case.objects.create(
            anonymous_user=session,
            assigned_unit=self.cyber_unit,
            assigned_officer=self.cyber_officer1,
            category="Cyber Harassment",
            risk_level="High",
            urgency_score=80,
            description="Cyber incident 1",
            title="Cyber case 1",
            status="DRAFT",
            timeline=[{"event": "Report Generated", "timestamp": "2026-06-12T21:47:15Z", "description": "Initial AI event."}]
        )
        case_cyber2 = Case.objects.create(
            anonymous_user=session,
            assigned_unit=self.cyber_unit,
            assigned_officer=self.cyber_officer2,
            category="Cyber Harassment",
            risk_level="High",
            urgency_score=80,
            description="Cyber incident 2",
            title="Cyber case 2",
            status="SUBMITTED",
            timeline=[{"event": "Report Generated", "timestamp": "2026-06-12T21:47:15Z", "description": "Initial AI event."}]
        )
        case_women = Case.objects.create(
            anonymous_user=session,
            assigned_unit=self.women_unit,
            assigned_officer=self.women_officer,
            category="Domestic Violence",
            risk_level="Critical",
            urgency_score=95,
            description="Domestic violence incident",
            title="Violence case",
            status="SUBMITTED",
            timeline=[{"event": "Report Generated", "timestamp": "2026-06-12T21:47:15Z", "description": "Initial AI event."}]
        )
        
        # Create OfficialReport for case_cyber2 to test detail visibility rules
        OfficialReport.objects.create(
            case=case_cyber2,
            full_name="Alice Smith",
            citizenship_number="CT-9999",
            phone_number="+987654321"
        )

        # 1. Login to obtain JWT token
        url_login = reverse('token_obtain_pair')
        
        # Login as Cyber Officer 1
        response = self.client.post(url_login, {"username": "cyberoff1", "password": "password123"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        cyber_off1_token = response.data['access']

        # Login as Cyber Supervisor
        response = self.client.post(url_login, {"username": "cybersup", "password": "password123"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        cyber_sup_token = response.data['access']

        # Login as Sys Admin
        response = self.client.post(url_login, {"username": "sysadmin", "password": "password123"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        sys_admin_token = response.data['access']

        # 2. Verify Officer RBAC visibility
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {cyber_off1_token}')
        url_police_cases = reverse('police-cases-list')
        
        response = self.client.get(url_police_cases)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1) # Officer 1 only sees their single assigned cyber case
        self.assertEqual(response.data[0]['id'], case_cyber1.id)

        # Try to view Officer 2's case directly
        url_detail_cyber2 = reverse('police-cases-detail', args=[case_cyber2.id])
        response = self.client.get(url_detail_cyber2)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN) # blocked by can_view_case

        # 3. Verify Supervisor RBAC visibility
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {cyber_sup_token}')
        response = self.client.get(url_police_cases)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2) # Supervisor sees both cases in Cyber Unit (cyber1 and cyber2)
        case_ids = [c['id'] for c in response.data]
        self.assertIn(case_cyber1.id, case_ids)
        self.assertIn(case_cyber2.id, case_ids)
        self.assertNotIn(case_women.id, case_ids) # Cannot see other unit cases

        # 4. Verify System Admin RBAC visibility
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {sys_admin_token}')
        response = self.client.get(url_police_cases)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3) # System Admin sees all cases

        # 5. Check official report visibility on Case Details
        # System admin gets details of case_cyber1 (status DRAFT -> report should be null)
        url_detail_cyber1 = reverse('police-cases-detail', args=[case_cyber1.id])
        response = self.client.get(url_detail_cyber1)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data['official_report'])

        # System admin gets details of case_cyber2 (status SUBMITTED -> report should not be null)
        response = self.client.get(url_detail_cyber2)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(response.data['official_report'])
        self.assertEqual(response.data['official_report']['full_name'], "Alice Smith")

        # 6. Officer status updates
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {cyber_off1_token}')
        url_status_update = reverse('police-cases-update-status', args=[case_cyber1.id])
        response = self.client.patch(url_status_update, {"status": "IN_PROGRESS"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], "IN_PROGRESS")
        self.assertEqual(len(response.data['timeline']), 2) # Initial AI event + Status update event
        self.assertIn("IN_PROGRESS", response.data['timeline'][-1]['description'])

        # Status update with invalid value returns 400
        response = self.client.patch(url_status_update, {"status": "INVALID_STATUS"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # 7. Supervisor assigns case to officer
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {cyber_sup_token}')
        url_assign = reverse('police-cases-assign-case', args=[case_cyber2.id])
        
        # Reassign cyber2 case to officer 1
        response = self.client.post(url_assign, {"officer_id": self.cyber_officer1.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['assigned_officer'], self.cyber_officer1.id)

        # Try to assign to an officer of another unit (women officer) -> should fail
        response = self.client.post(url_assign, {"officer_id": self.women_officer.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # 8. Add Officer Note
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {cyber_off1_token}')
        url_note = reverse('police-cases-add-note', args=[case_cyber1.id])
        note_text = "Found a linked ip address matching local server records."
        response = self.client.post(url_note, {"note": note_text}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['note'], note_text)

        # Verify case timeline was updated with note info
        case_cyber1.refresh_from_db()
        self.assertEqual(case_cyber1.timeline[-1]['event'], "Officer Note Added")
        self.assertIn(note_text, case_cyber1.timeline[-1]['description'])
        self.assertEqual(CaseNote.objects.count(), 1)
