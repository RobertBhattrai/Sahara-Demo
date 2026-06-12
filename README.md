# Sahara (सहारा) — Backend

> **AI-assisted incident awareness and reporting support platform.**
>
> Sahara lets citizens anonymously report safety incidents. An AI engine
> classifies incidents, assesses risk, and routes cases to the appropriate
> police unit. Police officers use a JWT-protected dashboard with hierarchical
> role-based access.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | Django 6 + Django REST Framework |
| Auth | SimpleJWT (JWT for police, PIN+Session for citizens) |
| Database | PostgreSQL (SQLite fallback for dev) |
| CORS | django-cors-headers |
| Config | python-dotenv |
| AI | Mocked service layer (Gemini-ready) |
| Evidence | SHA-256 file integrity hashing |

---

## Project Structure

```
backend/
├── accounts/       # Custom User model, AnonymousSession, JWT auth, RBAC permissions
├── cases/          # Case model, OfficialReport, CaseNote, citizen + police views
├── evidence/       # Evidence model, SHA-256 auto-hash on upload
├── ai_engine/      # Mock AI services (classify, summarise, timeline, suggest unit)
├── dashboard/      # PoliceUnit model, seed management commands
├── config/         # settings.py, urls.py, wsgi/asgi
└── manage.py
```

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-org/sahara.git
cd sahara/backend
```

### 2. Create and activate a virtual environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and fill in your values — especially `SECRET_KEY` and database
credentials. **Never commit the real `.env` file.**

### 5. Apply migrations
```bash
python manage.py migrate
```

### 6. Seed demo data
```bash
python manage.py seed_demo_data
```

This creates the four police units and five demo police accounts (all with
password `password123`):

| Username | Role | Unit |
|---|---|---|
| `system_admin` | SYSTEM_ADMIN | — |
| `cyber_supervisor` | SUPERVISOR | Cyber Bureau |
| `cyber_officer` | OFFICER | Cyber Bureau |
| `women_supervisor` | SUPERVISOR | Women & Children Directorate |
| `women_officer` | OFFICER | Women & Children Directorate |

### 7. Start the development server
```bash
python manage.py runserver
```

API root is available at `http://127.0.0.1:8000/`.

---

## API Overview

### Citizen (anonymous — no login required)

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/session/create/` | Create anonymous session (returns session_id + PIN) |
| POST | `/api/ai/analyze/` | Preview AI classification for a description |
| POST | `/api/cases/create/` | Create a draft case |
| POST | `/api/evidence/upload/` | Upload evidence file (SHA-256 hashed) |
| POST | `/api/cases/generate-report/` | Generate tamper-proof case report |
| POST | `/api/report/submit/` | Submit official report with identity details |
| POST | `/api/cases/status/` | Check status of all your cases |

### Police (JWT required — `Authorization: Bearer <token>`)

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login/` | Obtain JWT access + refresh tokens |
| POST | `/api/auth/refresh/` | Refresh access token |
| GET | `/api/police/cases/` | List cases (filtered by role) |
| GET | `/api/police/cases/<id>/` | Case detail including evidence + notes |
| PATCH | `/api/police/cases/<id>/status/` | Update case status |
| POST | `/api/police/cases/<id>/assign/` | Assign officer to case |
| POST | `/api/police/cases/<id>/note/` | Add officer note |

---

## Role-Based Access Control

| Role | Visibility |
|---|---|
| `OFFICER` | Only cases assigned directly to them |
| `SUPERVISOR` | All cases in their police unit |
| `UNIT_ADMIN` | All cases in their police unit |
| `SYSTEM_ADMIN` | All cases system-wide |

---

## Running Tests
```bash
python manage.py test
```

---

## Contributing

**Branch naming**
```
feature/short-description
fix/short-description
```

**Commit style** (conventional commits)
```
feat: add anonymous session API
fix: restrict officer to assigned cases only
docs: update API table in README
chore: freeze requirements.txt
```

**Important rules**
- Never commit `.env` — use `.env.example` instead.
- Never commit `db.sqlite3` or anything under `media/`.
- Always run `python manage.py check` before opening a PR.
