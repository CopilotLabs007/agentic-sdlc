# Task Management App – Architecture Plan

**Version:** 1.0  
**Date:** 2026-05-05  
**Input Artifacts:** BRD v1.0 · Epics v1.0 · Features v1.0 · HLD v1.0 · DataModel v1.0  

---

## Executive Summary

The Task Management App MVP is a lightweight, browser-based productivity tool that lets individuals and small teams create, track, and complete tasks. The architecture follows a classic three-layer pattern (Presentation → API → Data) packaged in a single Flask process for the MVP, with a clear migration path to a containerised, horizontally-scalable deployment.

**Key architectural decisions:**
- **Stateless JWT authentication** – enables horizontal scaling without a shared session store
- **Flask Blueprints** – enforce domain separation within the monolith so individual modules can be extracted to microservices post-MVP
- **SQLAlchemy ORM with SQLite** – zero-ops MVP storage with a one-config swap to PostgreSQL
- **Server-rendered Jinja2 + progressive JS** – no frontend build toolchain; fast first contentful paint

---

## System Context

### Diagram

```mermaid
C4Context
    title System Context – Task Management App

    Person(user, "Team Member", "Creates, assigns, and tracks tasks via a web browser")
    Person(admin, "Admin / Owner", "Manages team members and task ownership")

    System(taskApp, "Task Management App", "Web app for creating, assigning, and tracking tasks to completion")

    System_Ext(emailSvc, "Email Service (Future)", "Sends assignment notifications – post-MVP")
    System_Ext(oauthProvider, "OAuth Provider (Future)", "Social login – post-MVP")

    Rel(user, taskApp, "Uses", "HTTPS / Browser")
    Rel(admin, taskApp, "Administers", "HTTPS / Browser")
    Rel(taskApp, emailSvc, "Sends notifications (Future)", "SMTP / API")
    Rel(taskApp, oauthProvider, "Authenticates (Future)", "OAuth 2.0")
```

### Explanation

**Overview:** The Task Management App sits at the centre of a small ecosystem. For the MVP, the only external actors are human users (team members and task owners) interacting via a standard web browser over HTTPS. Two external systems are shown but scoped to post-MVP: an Email Service for assignment notifications and an OAuth Provider for social login.

**Design Decisions:**
- Keeping external dependencies to zero for MVP eliminates integration risk and deployment complexity.
- The boundary is drawn tightly around the single application process, making the MVP independently deployable on any machine with Python installed.

**NFR Considerations:**
- *Security:* All browser traffic over HTTPS; no sensitive data crosses to external systems at MVP.
- *Maintainability:* The clean system boundary makes it straightforward to add integrations iteratively.

---

## Architecture Overview

The MVP uses a **Monolithic Layered Architecture** with three logical layers:

| Layer | Technology | Responsibility |
|-------|-----------|----------------|
| Presentation | Jinja2 templates + Vanilla JS | Render HTML, handle user events, call REST API |
| Application / API | Flask Blueprints + Service classes | Request routing, business logic, JWT validation |
| Data | SQLAlchemy ORM + SQLite | Persistence, query execution, schema migration |

This is deliberately simple. The blueprint-per-domain structure inside Flask mirrors a future microservices decomposition boundary, so the code organisation already reflects the target architecture even within the monolith.

---

## Component Architecture

### Diagram

```mermaid
graph TD
    subgraph Browser["Browser (Client)"]
        UI["HTML/CSS/JS\n(Jinja2 templates)"]
    end

    subgraph FlaskApp["Flask Application Process"]
        subgraph Blueprints["Route Layer (Blueprints)"]
            AuthBP["Auth Blueprint\n/api/auth/*"]
            TaskBP["Tasks Blueprint\n/api/tasks/*"]
            UserBP["Users Blueprint\n/api/users/*"]
            ViewBP["Views Blueprint\n/ (HTML pages)"]
        end

        subgraph Services["Service Layer"]
            AuthSvc["auth_service\nJWT · bcrypt · validation"]
            TaskSvc["task_service\nCRUD · ownership · filters"]
            UserSvc["user_service\nLookup · search"]
        end

        subgraph DataAccess["Data Access Layer"]
            UserModel["User Model\n(SQLAlchemy)"]
            TaskModel["Task Model\n(SQLAlchemy)"]
            DBSession["db session\n(Flask-SQLAlchemy)"]
        end

        Middleware["JWT Middleware\n@require_auth decorator"]
    end

    subgraph Storage["Storage"]
        SQLite["SQLite\ntasks.db"]
    end

    UI -->|"HTTP REST JSON"| AuthBP
    UI -->|"HTTP REST JSON"| TaskBP
    UI -->|"HTTP REST JSON"| UserBP
    UI -->|"HTTP GET (HTML)"| ViewBP

    AuthBP --> Middleware
    TaskBP --> Middleware
    UserBP --> Middleware

    AuthBP --> AuthSvc
    TaskBP --> TaskSvc
    UserBP --> UserSvc

    AuthSvc --> UserModel
    TaskSvc --> TaskModel
    TaskSvc --> UserModel
    UserSvc --> UserModel

    UserModel --> DBSession
    TaskModel --> DBSession
    DBSession --> SQLite
```

### Explanation

**Key Components:**

| Component | Purpose |
|-----------|---------|
| **Auth Blueprint** | Handles `/api/auth/register`, `/api/auth/login`. No JWT required. |
| **Tasks Blueprint** | Handles all task CRUD routes. All routes require JWT via middleware. |
| **Users Blueprint** | Handles user search (for assignee lookup). Requires JWT. |
| **Views Blueprint** | Serves HTML pages (dashboard, login, register, task form) using Jinja2. |
| **JWT Middleware** | `@require_auth` decorator: extracts and validates JWT, injects `current_user` into request context. |
| **Auth Service** | Verifies bcrypt hashes, signs/verifies JWTs, enforces password policy. |
| **Task Service** | Enforces ownership rules (owner vs. assignee permissions), builds filter queries, validates field constraints. |
| **User Service** | Email-based user lookup for assignee selection. |
| **SQLAlchemy Models** | `User` and `Task` ORM models with relationship declarations. |
| **db session** | Managed by Flask-SQLAlchemy; request-scoped sessions with automatic cleanup. |

**NFR Considerations:**
- *Maintainability:* Service layer decouples HTTP routing from business logic – routes stay thin; services are independently testable.
- *Security:* JWT middleware is the single enforcement point for authentication – no risk of accidentally unprotected routes if blueprint applies it as a `before_request` hook.
- *Scalability:* Adding a second Flask worker or containerising requires only environment variable changes; no sticky sessions.

---

## Deployment Architecture

### Phase 1: MVP (Local / Single Server)

```mermaid
graph TD
    subgraph Developer["Developer Machine / Single VPS"]
        subgraph VEnv["Python venv"]
            Flask["Flask Dev Server\n:5000"]
        end
        SQLiteFile["tasks.db\n(file on disk)"]
        StaticFiles["static/\ntemplates/"]
    end

    Browser["Web Browser\nlocalhost:5000"]

    Browser -->|"HTTP"| Flask
    Flask -->|"File I/O"| SQLiteFile
    Flask -->|"Reads"| StaticFiles
```

### Phase 2: Production-Ready (Cloud)

```mermaid
graph TD
    subgraph Internet
        Users["Users\n(browsers)"]
    end

    subgraph CloudProvider["Cloud Provider (e.g., AWS / GCP / Azure)"]
        subgraph PublicZone["Public Zone"]
            LB["Load Balancer\n(HTTPS termination)"]
        end

        subgraph AppZone["Private App Zone"]
            App1["Flask App\nContainer 1"]
            App2["Flask App\nContainer 2"]
        end

        subgraph DataZone["Private Data Zone"]
            PG["PostgreSQL\n(Managed DB)"]
        end

        subgraph StaticZone["CDN"]
            CDN["CDN\n(static assets)"]
        end
    end

    Users -->|"HTTPS"| LB
    LB --> App1
    LB --> App2
    App1 --> PG
    App2 --> PG
    Users -->|"Static assets"| CDN
```

### Explanation

**Phase 1 (MVP):** A single Flask development server runs on a developer machine or cheap VPS. SQLite persists data as a file on the same host. This requires zero infrastructure setup and runs with a single `flask run` command.

**Phase 2 (Production):**
- HTTPS is terminated at a load balancer (e.g., AWS ALB, GCP HTTPS LB)
- Multiple Flask containers run behind the load balancer (horizontal scaling)
- PostgreSQL replaces SQLite (connection string change only)
- Static assets (CSS, JS) served from a CDN to reduce app server load

**NFR Considerations:**
- *Reliability:* Phase 2 has no single point of failure at the app tier; the managed DB provides automated backups and failover.
- *Scalability:* Stateless JWT means any app container can serve any request.
- *Security:* App and data zones are in private subnets; only the load balancer is internet-facing.
- *Performance:* CDN handles static asset delivery; app servers handle only API and dynamic HTML.

---

## Data Flow

### Diagram

```mermaid
flowchart TD
    Browser(["Browser"])

    subgraph Authentication
        LoginForm["Login Form\n{email, password}"]
        AuthAPI["POST /api/auth/login"]
        BcryptCheck["bcrypt.verify()\npassword check"]
        JWTIssue["jwt.encode()\nissue token"]
        TokenStore["localStorage\nstore JWT"]
    end

    subgraph TaskCRUD["Task Operations"]
        Dashboard["GET /api/tasks\n?status=&priority=&q="]
        SQLQuery["SQLAlchemy Query\nfilter by owner/assignee\nstatus, priority, keyword"]
        Serialize["Serialize to JSON\n(Task list)"]
        TaskCreate["POST /api/tasks\n{title, priority, ...}"]
        Validate["Input Validation\nmarshmallow schema"]
        DBWrite["INSERT tasks\nset created_at, updated_at"]
        TaskEdit["PUT /api/tasks/:id\n{fields to update}"]
        OwnerCheck["Ownership Check\nowner vs assignee rules"]
        DBUpdate["UPDATE tasks\nset updated_at = now()"]
        TaskDelete["DELETE /api/tasks/:id"]
        OwnerOnly["Owner-only check\n403 if not owner"]
        DBDelete["DELETE FROM tasks"]
    end

    subgraph DataStore
        SQLite[("SQLite\ntasks.db")]
    end

    Browser -->|"Submit credentials"| LoginForm
    LoginForm --> AuthAPI
    AuthAPI --> BcryptCheck
    BcryptCheck -->|"Match"| JWTIssue
    JWTIssue --> TokenStore

    Browser -->|"Load dashboard\n+ JWT header"| Dashboard
    Dashboard --> SQLQuery
    SQLQuery --> SQLite
    SQLite -->|"Rows"| Serialize
    Serialize -->|"JSON"| Browser

    Browser -->|"Create task form"| TaskCreate
    TaskCreate --> Validate
    Validate -->|"Valid"| DBWrite
    DBWrite --> SQLite

    Browser -->|"Edit task form"| TaskEdit
    TaskEdit --> OwnerCheck
    OwnerCheck -->|"Permitted"| DBUpdate
    DBUpdate --> SQLite

    Browser -->|"Delete task"| TaskDelete
    TaskDelete --> OwnerOnly
    OwnerOnly -->|"Owner confirmed"| DBDelete
    DBDelete --> SQLite
```

### Explanation

**Overview:** This diagram traces data from user input through validation, business logic, persistence, and back to the browser.

**Key Data Flows:**
1. **Authentication:** Credentials travel over HTTPS → bcrypt hash comparison → JWT issued and returned → stored in `localStorage` for subsequent requests.
2. **Task Listing:** JWT validated → SQLAlchemy builds a parameterised query with filters → rows serialised to JSON → rendered by JS on the dashboard.
3. **Task Creation:** Form data → schema validation (reject invalid inputs early) → INSERT with server-set timestamps → optimistic UI update.
4. **Task Edit:** Ownership rules checked in service layer before UPDATE → `updated_at` refreshed by server (never trusted from client).
5. **Task Delete:** Owner-only guard → hard DELETE (no soft-delete at MVP).

**Security:** All user-supplied values pass through marshmallow schema validation before reaching the ORM. SQLAlchemy uses parameterised queries, preventing SQL injection.

**NFR – Performance:** Indexed columns (`owner_id`, `assignee_id`, `status`) ensure filter queries are O(log n) even as the task count grows.

---

## Key Workflows

### Sequence Diagram: Create and Assign a Task

```mermaid
sequenceDiagram
    actor User as Team Member
    participant Browser
    participant Flask as Flask API
    participant Auth as JWT Middleware
    participant TaskSvc as Task Service
    participant DB as SQLite

    User->>Browser: Click "New Task"
    Browser->>Flask: GET /tasks/new (HTML)
    Flask-->>Browser: Render task form (HTML)

    User->>Browser: Fill form + click Save
    Browser->>Flask: POST /api/tasks\n{title, priority, due_date, assignee_email}
    Flask->>Auth: Validate JWT
    Auth-->>Flask: current_user = Alice

    Flask->>TaskSvc: create_task(data, owner=Alice)
    TaskSvc->>DB: SELECT users WHERE email = assignee_email
    DB-->>TaskSvc: assignee = Bob

    TaskSvc->>DB: INSERT INTO tasks\n(title, priority, due_date, owner_id=1, assignee_id=2,\nstatus='to-do', created_at=now(), updated_at=now())
    DB-->>TaskSvc: task.id = 42

    TaskSvc-->>Flask: Task object
    Flask-->>Browser: HTTP 201 {task: {...}}
    Browser->>User: Task card appears on dashboard
    Note over Browser,User: Bob sees task on his dashboard\non next page load
```

### Sequence Diagram: User Login

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Flask as Flask API
    participant AuthSvc as Auth Service
    participant DB as SQLite

    User->>Browser: Enter email + password, click Login
    Browser->>Flask: POST /api/auth/login\n{email, password}

    Flask->>AuthSvc: login(email, password)
    AuthSvc->>DB: SELECT * FROM users WHERE email = ?
    DB-->>AuthSvc: user row (or None)

    alt User not found or password wrong
        AuthSvc-->>Flask: AuthError("Invalid credentials")
        Flask-->>Browser: HTTP 401 {error: "Invalid credentials"}
        Browser->>User: Show error message
    else Credentials valid
        AuthSvc->>AuthSvc: bcrypt.verify(password, hash) ✓
        AuthSvc->>AuthSvc: jwt.encode({sub, email, exp})
        AuthSvc-->>Flask: JWT token string
        Flask-->>Browser: HTTP 200 {token: "eyJ..."}
        Browser->>Browser: localStorage.setItem("token", ...)
        Browser->>User: Redirect to /dashboard
    end
```

### Explanation

**Create and Assign Task:** Illustrates the full happy-path for the most common combined operation. Note that the assignee lookup happens server-side – the client only sends an email address; the user ID resolution is authoritative at the API layer.

**User Login:** Shows both success and failure paths. The single "Invalid credentials" message prevents user enumeration (an attacker cannot distinguish between "user not found" and "wrong password").

---

## Entity Relationship (Reference)

```mermaid
erDiagram
    users {
        int id PK
        string name
        string email UK
        string password_hash
        datetime created_at
    }
    tasks {
        int id PK
        string title
        text description
        string priority
        string status
        date due_date
        int owner_id FK
        int assignee_id FK
        datetime created_at
        datetime updated_at
    }
    users ||--o{ tasks : "owns"
    users ||--o{ tasks : "assigned to"
```

---

## Phased Development

### Phase 1: MVP (Initial Implementation)

**Scope:** Single-process Flask app with SQLite. Delivers all Must Have features. No infrastructure automation.

**Architecture characteristics:**
- Single Flask worker process
- SQLite database file on local disk
- No caching layer
- Basic bcrypt + JWT authentication
- Server-side Jinja2 rendering with progressive JS enhancement
- pytest suite for API routes

**Deliverables:**
- `src/app.py` – Flask app factory
- `src/models.py` – SQLAlchemy models
- `src/blueprints/` – auth, tasks, users, views blueprints
- `src/services/` – auth, task, user services
- `src/templates/` – Jinja2 HTML templates
- `tests/` – pytest test suite
- `requirements.txt`

### Phase 2: Production-Ready

**Scope:** Containerised deployment, PostgreSQL, automated CI/CD, caching.

| Enhancement | Detail |
|-------------|--------|
| Database | SQLite → PostgreSQL (connection string change, Alembic migration) |
| Deployment | Docker + Docker Compose → Kubernetes |
| CI/CD | GitHub Actions: lint → test → build image → deploy |
| Caching | Redis for frequently read task lists (< 5-min TTL) |
| Async tasks | Celery for email notifications (assignment alerts) |
| Observability | Structured logging (structlog), health check endpoint `/health` |
| Security | Rate limiting (Flask-Limiter), CORS policy, Content Security Policy headers |

### Migration Path

```
Phase 1 (MVP)                     Phase 2 (Production)
─────────────────────────────────────────────────────────
flask run (dev server)      ──►  Gunicorn + Docker
SQLite (tasks.db)           ──►  PostgreSQL (managed)
Direct deploy on host       ──►  Kubernetes / Cloud Run
No caching                  ──►  Redis task-list cache
Manual restart              ──►  GitHub Actions CI/CD
print() debugging           ──►  structlog + Datadog / GCP Logging
```

**Migration is incremental** – each step is an independent change that does not require re-architecting the application code due to the layered design.

---

## Non-Functional Requirements Analysis

### Scalability

- **Horizontal:** Stateless JWT authentication allows multiple app instances behind a load balancer with no shared session state.
- **Database:** SQLAlchemy connection string swap from SQLite to PostgreSQL with connection pooling supports higher concurrency.
- **Static assets:** CDN offloads static file serving from app instances.
- **API pagination:** `GET /api/tasks` supports `?page=` and `?per_page=` parameters to limit payload size as task counts grow.

### Performance

- **Indexed queries:** `owner_id`, `assignee_id`, `status`, `due_date` columns are indexed to ensure sub-millisecond query times for typical dashboard loads.
- **Selective serialisation:** API responses include only the fields required by the frontend (no over-fetching).
- **Progressive JS:** Server-rendered HTML ensures first contentful paint without waiting for JS; JS enhances the page after load.
- **Target:** Dashboard load < 1 second for up to 200 tasks on a single-core VPS (NFR-01).

### Security

| Control | Implementation |
|---------|---------------|
| Password storage | bcrypt with work factor 12 |
| Session management | JWT, HS256, 24 h expiry, `SECRET_KEY` from env var |
| Input validation | marshmallow schemas on all POST/PUT bodies |
| SQL injection | SQLAlchemy parameterised queries |
| XSS | Jinja2 auto-escaping enabled; Content Security Policy header (Phase 2) |
| CSRF | SameSite cookie policy + CSRF token on state-changing forms (Phase 2) |
| User enumeration | Single generic error message on login failure |
| Transport | HTTPS enforced at load balancer (Phase 2); HTTP-only for MVP dev |

### Reliability

- **SQLite WAL mode:** Allows concurrent reads while a write is in progress; reduces lock contention.
- **Structured error handlers:** All unhandled exceptions return a JSON error response (no HTML error pages leaking stack traces).
- **Health endpoint:** `GET /health` returns `{"status": "ok"}` for load balancer health checks (Phase 2).
- **Database migrations:** Flask-Migrate/Alembic ensures schema changes are versioned and reversible.
- **Graceful shutdown:** Gunicorn handles SIGTERM gracefully (Phase 2).

### Maintainability

- **Blueprint-per-domain:** Each business domain (auth, tasks, users) has its own blueprint directory, making it easy to locate and modify related code.
- **Service layer:** Business logic is separate from HTTP routing, enabling unit testing without HTTP overhead.
- **Test coverage target:** ≥ 70 % on API routes (NFR-05).
- **Dependency injection:** Flask's application factory pattern (`create_app()`) allows test configuration to override production settings.
- **Alembic migrations:** Database schema changes are tracked in version control alongside code.

---

## Risks and Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| SQLite write contention under concurrent use | Medium | Medium | Enable WAL mode; migrate to PostgreSQL before > 5 concurrent writers |
| JWT cannot be revoked before expiry | High | Low | Keep TTL at 24 h; implement token blocklist (Redis) in Phase 2 |
| `SECRET_KEY` exposure | Low | High | Load from environment variable; never commit to source control; rotate on suspected leak |
| SQLite data loss on host failure | Medium | High | Daily automated backup of `tasks.db` to object storage; PostgreSQL in Phase 2 for managed backups |
| XSS via task description | Low | Medium | Jinja2 auto-escaping is on by default; add CSP header in Phase 2 |

---

## Technology Stack Recommendations

| Component | MVP Choice | Production Choice | Justification |
|-----------|-----------|------------------|---------------|
| Language | Python 3.11+ | Python 3.11+ | Team familiarity; rich Flask ecosystem |
| Web framework | Flask 3.x | Flask 3.x | Lightweight, flexible; Blueprints scale to microservices |
| ORM | Flask-SQLAlchemy 3.x | Flask-SQLAlchemy 3.x | Abstracts DB engine; easy SQLite → PostgreSQL swap |
| Database | SQLite | PostgreSQL 15+ (managed) | SQLite = zero-ops MVP; PostgreSQL = production reliability |
| Auth | PyJWT + bcrypt | PyJWT + bcrypt | Battle-tested; no external auth service dependency |
| Validation | marshmallow | marshmallow | Declarative schemas; good error messages |
| Testing | pytest + pytest-flask | pytest + pytest-flask + coverage | Ecosystem standard |
| WSGI server | Flask dev server | Gunicorn | Dev server not production-safe |
| Container | (none) | Docker + Compose | Reproducible deployments |
| CI/CD | (none) | GitHub Actions | Native GitHub integration |

---

## Next Steps

For the implementation team:

1. **Sprint 0 – Setup:** Initialise Flask app factory, SQLAlchemy config, Flask-Migrate, pytest config
2. **Sprint 1 – Auth (EP-01):** Implement User model, auth service, auth blueprint, login/register templates, JWT middleware
3. **Sprint 1 – Tasks CRUD (EP-02):** Implement Task model, task service, tasks blueprint, dashboard + task form templates
4. **Sprint 2 – Discovery (EP-03):** Add filter/search query parameters, update dashboard JS
5. **Sprint 2 – Assignment (EP-04):** Add assignee field to task form, user lookup endpoint
6. **Sprint 3 – Hardening:** Achieve ≥ 70 % test coverage, add error handlers, validate all NFRs
7. **Post-MVP:** PostgreSQL migration, Docker packaging, GitHub Actions CI/CD pipeline
