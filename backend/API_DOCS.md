# Sahara Backend API Documentation

Base URL for local development:

```text
http://127.0.0.1:8000
```

All request and response bodies are JSON unless an endpoint says it uses `multipart/form-data`.

## Overview

Sahara supports two flows:

- Anonymous citizen flow: no login required. Citizens use a `session_id` and 6-digit `pin`.
- Police flow: JWT authentication required. Police access is filtered by role and police unit.

Police roles:

- `OFFICER`: can access only cases assigned to them.
- `SUPERVISOR`: can access cases in their own police unit.
- `UNIT_ADMIN`: can access cases in their own police unit.
- `SYSTEM_ADMIN`: can access all cases.

Case statuses:

```text
DRAFT
SUBMITTED
UNDER_REVIEW
IN_PROGRESS
CLOSED
```

## Authentication

### Police Login

```http
POST /api/auth/login/
```

Request:

```json
{
  "username": "cyber_supervisor",
  "password": "password123"
}
```

Response:

```json
{
  "refresh": "refresh-token",
  "access": "access-token"
}
```

Use the access token for police endpoints:

```http
Authorization: Bearer access-token
```

### Refresh Token

```http
POST /api/auth/refresh/
```

Request:

```json
{
  "refresh": "refresh-token"
}
```

Response:

```json
{
  "access": "new-access-token"
}
```

### Logout

```http
POST /api/auth/logout/
```

Headers:

```http
Authorization: Bearer access-token
```

Response:

```json
{
  "message": "Successfully logged out."
}
```

Note: logout is client-side token deletion. This endpoint exists for a clean UI flow.

## Citizen APIs

Citizen endpoints do not use JWT. They validate access with `session_id` and `pin`.

### Create Anonymous Session

```http
POST /api/session/create/
```

Request with generated PIN:

```json
{}
```

Optional request with custom PIN:

```json
{
  "pin": "123456"
}
```

Response:

```json
{
  "session_id": "SH-92A4-7F1C",
  "pin": "123456",
  "message": "Keep this Session ID and PIN safe to track your case."
}
```

Validation notes:

- If `pin` is missing or invalid, the backend generates a 6-digit PIN.
- Session IDs are generated in the format `SH-XXXX-XXXX`.

### Analyze Incident

```http
POST /api/ai/analyze/
```

Request:

```json
{
  "description": "Someone is threatening to post my private photos online."
}
```

Response:

```json
{
  "category": "Cyber Harassment",
  "subcategory": "Digital Blackmail / Extortion",
  "risk_level": "Critical",
  "urgency_score": 95,
  "incident_summary": "Incident details a potential cyber harassment case. Summary: Someone is threatening to post my private photos online.",
  "timeline": [
    {
      "event": "Report Generated",
      "timestamp": "2026-06-12T16:00:00Z",
      "description": "System registered anonymous description and generated preliminary analysis."
    }
  ],
  "rights_information": [
    "Right to remain anonymous throughout the preliminary phase.",
    "Right to file an official First Information Report (FIR).",
    "Right to receive protection under domestic safety guidelines."
  ],
  "safety_recommendations": [
    "Do not respond to demands or threats from the blackmailer.",
    "Take screenshots of all chats, profiles, and communications.",
    "Enable multi-factor authentication (MFA) on all social media accounts."
  ],
  "evidence_recommendations": [
    "Screenshots of threat messages.",
    "Links to the perpetrator's profiles.",
    "Original media files if blackmail is involved."
  ],
  "recommended_police_unit": "Cyber Bureau"
}
```

Validation errors:

```json
{
  "error": "description is required."
}
```

### Create Draft Case

```http
POST /api/cases/create/
```

Request:

```json
{
  "session_id": "SH-92A4-7F1C",
  "pin": "123456",
  "title": "Online blackmail case",
  "description": "Someone is threatening to post my private photos online."
}
```

Response:

```json
{
  "case_id": 1,
  "status": "DRAFT",
  "category": "Cyber Harassment",
  "risk_level": "Critical",
  "urgency_score": 95,
  "recommended_police_unit": "Cyber Bureau",
  "summary": "Incident details a potential cyber harassment case. Summary: Someone is threatening to post my private photos online."
}
```

Behavior:

- Validates `session_id` and `pin`.
- Runs the mock AI analysis.
- Creates a `DRAFT` case.
- Assigns a police unit when the recommended unit exists in the database.

Validation errors:

```json
{
  "error": "session_id, pin, and description are required."
}
```

```json
{
  "error": "Invalid session_id or PIN."
}
```

### Upload Evidence

```http
POST /api/evidence/upload/
```

Content type:

```http
multipart/form-data
```

Form fields:

```text
session_id=SH-92A4-7F1C
pin=123456
case_id=1
file=<uploaded-file>
```

Response:

```json
{
  "evidence_id": 1,
  "sha256_hash": "e3b0c44298fc1c149afbf4c8996fb924...",
  "message": "Evidence uploaded and integrity hash generated."
}
```

Behavior:

- Validates `session_id` and `pin`.
- Confirms the case belongs to the anonymous session.
- Stores the file under `media/evidence/`.
- Generates a SHA-256 hash for evidence integrity verification.

Validation errors:

```json
{
  "error": "case_id, session_id, pin, and file are required."
}
```

```json
{
  "error": "Case not found or not associated with this session."
}
```

### Generate Case Report

```http
POST /api/cases/generate-report/
```

Request:

```json
{
  "session_id": "SH-92A4-7F1C",
  "pin": "123456",
  "case_id": 1
}
```

Response:

```json
{
  "case_id": 1,
  "category": "Cyber Harassment",
  "risk_level": "Critical",
  "urgency_score": 95,
  "summary": "Incident details a potential cyber harassment case...",
  "timeline": [
    {
      "event": "Report Generated",
      "timestamp": "2026-06-12T16:00:00Z",
      "description": "System registered anonymous description and generated preliminary analysis."
    }
  ],
  "recommended_police_unit": "Cyber Bureau",
  "evidence": [
    {
      "file_name": "screenshot.png",
      "sha256_hash": "e3b0c44298fc1c149afbf4c8996fb924..."
    }
  ],
  "status": "DRAFT"
}
```

### Submit Official Report

```http
POST /api/report/submit/
```

Request:

```json
{
  "session_id": "SH-92A4-7F1C",
  "pin": "123456",
  "case_id": 1,
  "full_name": "Demo Reporter",
  "citizenship_number": "12-34-56-78901",
  "phone_number": "9800000000"
}
```

Response:

```json
{
  "message": "Report submitted successfully.",
  "case_id": 1,
  "status": "SUBMITTED"
}
```

Behavior:

- Validates `session_id` and `pin`.
- Confirms the case belongs to the anonymous session.
- Stores official identity details in `OfficialReport`.
- Changes case status to `SUBMITTED`.
- Appends a submission event to the case timeline.

### Check Citizen Case Status

```http
POST /api/cases/status/
```

Request:

```json
{
  "session_id": "SH-92A4-7F1C",
  "pin": "123456"
}
```

Response:

```json
[
  {
    "case_id": 1,
    "title": "Online blackmail case",
    "category": "Cyber Harassment",
    "risk_level": "Critical",
    "status": "SUBMITTED",
    "created_at": "2026-06-12T16:00:00.000000+00:00Z"
  }
]
```

## Police APIs

All police endpoints require:

```http
Authorization: Bearer access-token
```

### List Police Cases

```http
GET /api/police/cases/
```

Response:

```json
[
  {
    "id": 1,
    "title": "Online blackmail case",
    "category": "Cyber Harassment",
    "risk_level": "Critical",
    "urgency_score": 95,
    "status": "SUBMITTED",
    "assigned_unit_name": "Cyber Bureau",
    "assigned_officer_username": "cyber_officer",
    "created_at": "2026-06-12T16:00:00Z"
  }
]
```

Role filtering:

- `OFFICER`: only assigned cases.
- `SUPERVISOR`: cases assigned to their police unit.
- `UNIT_ADMIN`: cases assigned to their police unit.
- `SYSTEM_ADMIN`: all cases.

### Get Police Case Detail

```http
GET /api/police/cases/{case_id}/
```

Response:

```json
{
  "id": 1,
  "anonymous_user": 1,
  "anonymous_user_details": {
    "id": 1,
    "session_id": "SH-92A4-7F1C",
    "pin": "123456",
    "created_at": "2026-06-12T16:00:00Z"
  },
  "assigned_unit": 1,
  "assigned_unit_details": {
    "id": 1,
    "name": "Cyber Bureau",
    "description": "Handles cybersecurity threats, cyberbullying, scams, hacking, and online harassment."
  },
  "assigned_officer": 3,
  "assigned_officer_details": {
    "id": 3,
    "username": "cyber_officer",
    "email": "cyberoff@sahara.gov",
    "role": "OFFICER",
    "police_unit": 1,
    "police_unit_details": {
      "id": 1,
      "name": "Cyber Bureau",
      "description": "Handles cybersecurity threats, cyberbullying, scams, hacking, and online harassment."
    }
  },
  "title": "Online blackmail case",
  "category": "Cyber Harassment",
  "risk_level": "Critical",
  "urgency_score": 95,
  "description": "Someone is threatening to post my private photos online.",
  "ai_summary": "Incident details a potential cyber harassment case...",
  "timeline": [],
  "status": "SUBMITTED",
  "created_at": "2026-06-12T16:00:00Z",
  "evidences": [
    {
      "id": 1,
      "case": 1,
      "file": "/media/evidence/screenshot.png",
      "sha256_hash": "e3b0c44298fc1c149afbf4c8996fb924...",
      "uploaded_at": "2026-06-12T16:05:00Z"
    }
  ],
  "notes": [],
  "official_report": {
    "id": 1,
    "case": 1,
    "full_name": "Demo Reporter",
    "citizenship_number": "12-34-56-78901",
    "phone_number": "9800000000",
    "submitted_at": "2026-06-12T16:10:00Z"
  }
}
```

Notes:

- `official_report` is returned only when the case status is not `DRAFT`.
- Users outside the allowed role/unit scope receive `403`.

### Update Case Status

```http
PATCH /api/police/cases/{case_id}/status/
```

Request:

```json
{
  "status": "UNDER_REVIEW"
}
```

Response:

Returns the full police case detail.

Allowed users:

- Assigned `OFFICER`
- Unit `SUPERVISOR`
- Unit `UNIT_ADMIN`
- `SYSTEM_ADMIN`

Validation error:

```json
{
  "error": "Invalid status. Choose from: ['DRAFT', 'SUBMITTED', 'UNDER_REVIEW', 'IN_PROGRESS', 'CLOSED']"
}
```

### Assign Case To Officer

```http
POST /api/police/cases/{case_id}/assign/
```

Request:

```json
{
  "officer_id": 3
}
```

Response:

Returns the full police case detail.

Allowed users:

- `SUPERVISOR`
- `UNIT_ADMIN`
- `SYSTEM_ADMIN`

Rules:

- Assigned user must have role `OFFICER`.
- `SUPERVISOR` and `UNIT_ADMIN` can only assign officers from their own police unit.
- `SYSTEM_ADMIN` can assign any officer.

Validation errors:

```json
{
  "error": "officer_id is required."
}
```

```json
{
  "error": "Assigned user must have the role of OFFICER."
}
```

```json
{
  "error": "You can only assign officers from your own police unit."
}
```

### Add Police Note

```http
POST /api/police/cases/{case_id}/note/
```

Request:

```json
{
  "note": "Called the reporter and verified the submitted evidence."
}
```

Response:

```json
{
  "id": 1,
  "case": 1,
  "author": 3,
  "author_details": {
    "id": 3,
    "username": "cyber_officer",
    "email": "cyberoff@sahara.gov",
    "role": "OFFICER",
    "police_unit": 1,
    "police_unit_details": {
      "id": 1,
      "name": "Cyber Bureau",
      "description": "Handles cybersecurity threats, cyberbullying, scams, hacking, and online harassment."
    }
  },
  "note": "Called the reporter and verified the submitted evidence.",
  "created_at": "2026-06-12T16:20:00Z"
}
```

Allowed users:

- Any police user who can view the case.

Validation error:

```json
{
  "error": "note is required."
}
```

## Mock AI Classification Rules

The current AI implementation is rule-based and lives in:

```text
ai_engine/services/analyze_incident.py
```

Category routing:

- Cyber keywords: `photo`, `blackmail`, `online`, `facebook`, `instagram`, `message`
  - Category: `Cyber Harassment`
  - Unit: `Cyber Bureau`
- Domestic violence keywords: `husband`, `wife`, `beat`, `violence`, `home`, `family`
  - Category: `Domestic Violence`
  - Unit: `Women and Children Service Directorate`
- Human trafficking keywords: `job`, `foreign`, `passport`, `trafficking`, `agent`
  - Category: `Human Trafficking Risk`
  - Unit: `Human Trafficking Bureau`
- Otherwise:
  - Category: `General Safety Concern`
  - Unit: `Local Police Station`

Risk routing:

- `Critical`: urgency score `95`
- `High`: urgency score `80`
- `Medium`: urgency score `55`
- `Low`: urgency score `25`

## Demo Data

Seed demo units and users:

```powershell
python manage.py seed_demo_data
```

Demo users:

```text
system_admin / password123
cyber_supervisor / password123
cyber_officer / password123
women_supervisor / password123
women_officer / password123
```

Seeded police units:

```text
Cyber Bureau
Women and Children Service Directorate
Human Trafficking Bureau
Local Police Station
```

## Recommended Demo Flow

1. `POST /api/session/create/`
2. Save `session_id` and `pin`.
3. `POST /api/ai/analyze/`
4. `POST /api/cases/create/`
5. `POST /api/evidence/upload/`
6. `POST /api/cases/generate-report/`
7. `POST /api/report/submit/`
8. `POST /api/auth/login/` as `cyber_supervisor`.
9. `GET /api/police/cases/`
10. `POST /api/police/cases/{case_id}/assign/`
11. `POST /api/auth/login/` as `cyber_officer`.
12. `GET /api/police/cases/`
13. `POST /api/police/cases/{case_id}/note/`
14. `PATCH /api/police/cases/{case_id}/status/`

## Common Error Responses

Missing required fields:

```json
{
  "error": "session_id, pin, and description are required."
}
```

Invalid citizen credentials:

```json
{
  "error": "Invalid session_id or PIN."
}
```

Case ownership failure:

```json
{
  "error": "Case not found or not associated with this session."
}
```

Police permission failure:

```json
{
  "error": "You do not have permission to view this case."
}
```

Unauthenticated police request:

```json
{
  "detail": "Authentication credentials were not provided."
}
```
