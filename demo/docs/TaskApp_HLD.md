# Task Management App – High Level Design (HLD)

**Version:** 1.0  
**Date:** 2026-05-05  
**Input Artifacts:** BRD v1.0, Epics v1.0, Features v1.0  

---

## 1. Overview

The Task Management App is a single-tier web application for the MVP. It follows a classic three-layer architecture: a browser-rendered HTML/JS frontend, a Python/Flask REST API layer, and a SQLite persistence layer. For the MVP, all three layers run within a single Flask process. The design is intentionally simple to optimise for rapid delivery while keeping a clear separation of concerns that will allow each layer to be independently scaled or replaced post-MVP.

---

## 2. Architectural Style

| Attribute | Decision | Rationale |
|-----------|----------|-----------|
| Pattern | Layered (Presentation → API → Data) | Simple, well-understood; appropriate for MVP team size |
| Communication | HTTP REST (JSON) | Wide tooling support; easy to test and debug |
| Authentication | JWT (stateless) | Scales horizontally without shared session store |
| Data store | SQLite → PostgreSQL path | Zero-ops for MVP; migration path via SQLAlchemy |
| Frontend | Server-side Jinja2 + vanilla JS | No build toolchain required for MVP |

---

## 3. Module Breakdown

### 3.1 Module Map

```
┌─────────────────────────────────────────────────────────┐
│                    Browser (Client)                     │
│  HTML / CSS / Vanilla JS  (Jinja2 templates)            │
└───────────────────────┬─────────────────────────────────┘
                        │ HTTP / JSON
┌───────────────────────▼─────────────────────────────────┐
│                  Flask Application                      │
│                                                         │
│  ┌────────────┐  ┌────────────┐  ┌──────────────────┐  │
│  │   Auth     │  │   Tasks    │  │    Users         │  │
│  │  Blueprint │  │  Blueprint │  │   Blueprint      │  │
│  └─────┬──────┘  └─────┬──────┘  └────────┬─────────┘  │
│        │               │                  │             │
│  ┌─────▼───────────────▼──────────────────▼──────────┐  │
│  │               Service Layer                       │  │
│  │  auth_service  │  task_service  │  user_service   │  │
│  └─────────────────────────┬──────────────────────────┘  │
│                            │                             │
│  ┌─────────────────────────▼──────────────────────────┐  │
│  │           Data Access Layer (SQLAlchemy)            │  │
│  │    User model  │  Task model  │  db session        │  │
│  └─────────────────────────┬──────────────────────────┘  │
└────────────────────────────┼────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │   SQLite DB     │
                    │  tasks.db       │
                    └─────────────────┘
```

### 3.2 Module Descriptions

| Module | Responsibility |
|--------|----------------|
| **Auth Blueprint** | `/api/auth/*` routes: register, login, logout. Issues and validates JWT tokens. |
| **Tasks Blueprint** | `/api/tasks/*` routes: CRUD operations, filtering, search. Enforces ownership rules. |
| **Users Blueprint** | `/api/users/*` routes: user lookup for assignee search. |
| **Auth Service** | Business logic for credential validation, JWT creation/verification, password hashing. |
| **Task Service** | Business logic for task ownership checks, status transitions, filter/search queries. |
| **User Service** | Business logic for user lookup and email search. |
| **Data Models** | SQLAlchemy ORM models: `User`, `Task`. Database session management. |
| **Templates** | Jinja2 HTML templates for dashboard, task form, auth pages. |

---

## 4. Interface Contracts

### 4.1 REST API Summary

| Method | Path | Auth Required | Description |
|--------|------|---------------|-------------|
| POST | `/api/auth/register` | No | Register new user |
| POST | `/api/auth/login` | No | Login, returns JWT |
| POST | `/api/auth/logout` | Yes | Client-side JWT removal |
| GET | `/api/tasks` | Yes | List tasks (with optional filters) |
| POST | `/api/tasks` | Yes | Create task |
| GET | `/api/tasks/<id>` | Yes | Get single task |
| PUT | `/api/tasks/<id>` | Yes | Update task |
| DELETE | `/api/tasks/<id>` | Yes | Delete task (owner only) |
| GET | `/api/users` | Yes | Search users by email |

### 4.2 JWT Contract

```
Header:  { "alg": "HS256", "typ": "JWT" }
Payload: { "sub": <user_id>, "email": <email>, "exp": <unix_ts> }
Secret:  Flask SECRET_KEY (env var)
TTL:     86400 seconds (24 hours)
```

---

## 5. Data Model Summary

*(Full entity definitions in TaskApp_DataModel.md)*

| Entity | Key Fields | Relationships |
|--------|-----------|---------------|
| `users` | id, name, email, password_hash, created_at | Has many tasks (owner), has many tasks (assignee) |
| `tasks` | id, title, description, priority, status, due_date, owner_id, assignee_id, created_at, updated_at | Belongs to user (owner), belongs to user (assignee) |

---

## 6. Component Interactions

### 6.1 Request Lifecycle

1. Browser sends HTTP request with `Authorization: Bearer <JWT>` header
2. Flask `@require_auth` decorator validates token via `auth_service.verify_token()`
3. Blueprint route handler delegates business logic to the relevant service
4. Service interacts with SQLAlchemy models / db session
5. Response serialised to JSON and returned

### 6.2 Authentication Flow

1. `POST /api/auth/login` with `{email, password}`
2. `auth_service` fetches user by email, verifies bcrypt hash
3. On success: JWT signed with `SECRET_KEY`, returned in response body
4. Client stores JWT in `localStorage`; attaches to subsequent requests

---

## 7. Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Language | Python | 3.11+ |
| Web Framework | Flask | 3.x |
| ORM | Flask-SQLAlchemy | 3.x |
| Auth | PyJWT + bcrypt | latest |
| Database | SQLite (MVP) | built-in |
| Testing | pytest + pytest-flask | latest |
| Frontend | Jinja2 + Vanilla JS | built-in |

---

## 8. NFR Mapping

| NFR | Design Decision |
|-----|----------------|
| NFR-01 Performance | SQLAlchemy indexed queries on `owner_id`, `assignee_id`, `status`; paginated API responses |
| NFR-02 Security | bcrypt password hashing; JWT with expiry; input validation via marshmallow schemas |
| NFR-03 Reliability | SQLite WAL mode enabled; Flask error handlers return structured JSON errors |
| NFR-04 Usability | Server-rendered initial HTML for fast first paint; JS enhances without requiring it |
| NFR-05 Maintainability | Blueprint-per-domain structure; service layer decouples routes from business logic |
| NFR-06 Scalability | Stateless JWT means any instance can serve any request; SQLite → PostgreSQL swap via config |

---

## 9. Assumptions and Risks

| Item | Detail |
|------|--------|
| Assumption | SQLite is adequate for ≤ 20 concurrent users at MVP |
| Assumption | Single Flask worker process is sufficient for MVP load |
| Risk | SQLite write contention under simultaneous updates | Mitigation: WAL mode; plan PostgreSQL migration for post-MVP |
| Risk | JWT cannot be revoked before expiry | Mitigation: Short TTL (24 h); logout is client-side only at MVP |
