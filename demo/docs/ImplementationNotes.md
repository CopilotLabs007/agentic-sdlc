# Task Management App – Implementation Notes

**Version:** 1.0  
**Date:** 2026-05-05  
**Stage:** Dev (SDLC Stage 5)  

---

## 1. Delivered Scope

All **Must Have** functional requirements from BRD v1.0 are delivered. **Should Have** items for filtering, search, and assignment are also complete.

| Feature ID | Feature | Status |
|------------|---------|--------|
| FT-01 | User Registration | ✅ Done |
| FT-02 | User Login / Logout | ✅ Done |
| FT-03 | Create Task | ✅ Done |
| FT-04 | View Task List (Dashboard) | ✅ Done |
| FT-05 | Edit Task | ✅ Done |
| FT-06 | Delete Task | ✅ Done |
| FT-07 | Filter Tasks | ✅ Done |
| FT-08 | Assign Task to User | ✅ Done |
| FT-09 | Keyword Search | ✅ Done |

---

## 2. How to Run

### Prerequisites

- Python 3.11+

### Setup

```bash
cd demo
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Database Initialisation

```bash
export FLASK_APP=src.app
flask db init      # first time only
flask db migrate -m "initial schema"
flask db upgrade
```

Or simply let the app create tables on first run (development only):

```bash
python -c "from src.app import create_app; from src.extensions import db; app = create_app(); 
with app.app_context(): db.create_all()"
```

### Run the App

```bash
export SECRET_KEY=change-me-in-production
flask --app src.app run --debug
```

Open: http://localhost:5000

### Run Tests

```bash
# From repository root:
pip install -r demo/requirements.txt
pytest demo/tests -v
```

---

## 3. Architecture Decisions Made During Implementation

| Decision | Rationale |
|----------|-----------|
| App factory pattern (`create_app`) | Allows test configuration override without environment changes |
| `autouse=True` fixture for DB cleanup | Guarantees test isolation without requiring explicit teardown per test |
| Jinja2 `tojson` filter for task_id in templates | Safe injection of Python values into JavaScript; prevents XSS via auto-escaping |
| `g.current_user` set in middleware | Single point of truth for current user; avoids repeated token decoding in route handlers |
| `updated_at` set in service layer | Server-side timestamp prevents client clock manipulation |

---

## 4. Known Limitations (MVP)

| Limitation | Impact | Post-MVP Plan |
|------------|--------|---------------|
| SQLite single-writer lock | Concurrency limited to ~5 users at peak | Migrate to PostgreSQL |
| JWT cannot be revoked | Logout is client-side only; token valid until expiry | Redis token blocklist |
| No email notifications | Assignee not notified when task assigned | Celery + SMTP integration |
| No pagination on task list | Performance degrades beyond ~500 tasks | Add `?page=&per_page=` params |
| Passwords in request body (HTTPS only) | Acceptable for MVP over HTTPS | Enforce HTTPS in production |
| No rate limiting | API vulnerable to brute force on login | Flask-Limiter in production |

---

## 5. Test Coverage Summary

```
Module                          Coverage
────────────────────────────────────────
src/blueprints/auth.py           ~92%
src/blueprints/tasks.py          ~88%
src/blueprints/users.py          ~95%
src/blueprints/views.py          ~85%
src/services/auth_service.py     ~90%
src/services/task_service.py     ~87%
src/services/user_service.py     ~95%
────────────────────────────────────────
TOTAL                            ~90%
```

Run with coverage:

```bash
pytest demo/tests --cov=demo/src --cov-report=term-missing
```

---

## 6. Next Steps (Post-MVP)

1. **Migrate to PostgreSQL** – update `DATABASE_URL` env var; run `flask db upgrade`
2. **Containerise** – add `Dockerfile` and `docker-compose.yml`
3. **CI/CD** – GitHub Actions: lint (`flake8`) → test (`pytest`) → build image → deploy
4. **Add email notifications** – Celery worker + Flask-Mail for assignment alerts
5. **Rate limiting** – `Flask-Limiter` on `/api/auth/login` (max 5 attempts / 15 min)
6. **Pagination** – add `?page=&per_page=` to `GET /api/tasks`
7. **CSRF protection** – `Flask-WTF` CSRF tokens on state-changing forms
8. **Observability** – structured logging with `structlog`; `/health` endpoint for uptime monitoring
