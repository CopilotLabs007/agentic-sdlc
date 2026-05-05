# Task Management App – Data Model

**Version:** 1.0  
**Date:** 2026-05-05  
**Input Artifacts:** HLD v1.0, Features v1.0  

---

## 1. Entity Relationship Diagram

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

    users ||--o{ tasks : "owns (owner_id)"
    users ||--o{ tasks : "assigned to (assignee_id)"
```

---

## 2. Entity Definitions

### 2.1 `users`

Stores registered user accounts. Each user has a unique email address used for authentication and assignee lookup.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PK, AUTO INCREMENT | Surrogate primary key |
| `name` | VARCHAR(100) | NOT NULL | Display name |
| `email` | VARCHAR(255) | NOT NULL, UNIQUE | Login credential and lookup key |
| `password_hash` | VARCHAR(255) | NOT NULL | bcrypt hash of the user's password |
| `created_at` | DATETIME | NOT NULL, DEFAULT NOW | Account creation timestamp |

**Indexes:**
- PRIMARY KEY on `id`
- UNIQUE INDEX on `email`

---

### 2.2 `tasks`

The central entity. A task is owned by one user and optionally assigned to another. Priority and status are stored as constrained string values.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PK, AUTO INCREMENT | Surrogate primary key |
| `title` | VARCHAR(200) | NOT NULL | Short task title |
| `description` | TEXT | NULLABLE | Detailed description |
| `priority` | VARCHAR(10) | NOT NULL, DEFAULT 'medium' | `low`, `medium`, `high` |
| `status` | VARCHAR(20) | NOT NULL, DEFAULT 'to-do' | `to-do`, `in-progress`, `done` |
| `due_date` | DATE | NULLABLE | Optional deadline |
| `owner_id` | INTEGER | NOT NULL, FK → users.id | User who created the task |
| `assignee_id` | INTEGER | NULLABLE, FK → users.id | User the task is delegated to |
| `created_at` | DATETIME | NOT NULL, DEFAULT NOW | Task creation timestamp |
| `updated_at` | DATETIME | NOT NULL, DEFAULT NOW | Last modification timestamp |

**Indexes:**
- PRIMARY KEY on `id`
- INDEX on `owner_id` (most queries filter by owner)
- INDEX on `assignee_id` (dashboard also shows assigned tasks)
- INDEX on `status` (frequent filter)
- INDEX on `due_date` (ordering and overdue detection)

**Check Constraints:**
- `priority IN ('low', 'medium', 'high')`
- `status IN ('to-do', 'in-progress', 'done')`

---

## 3. Relationships

| Relationship | Type | Description |
|---|---|---|
| `users` → `tasks` (owner) | One-to-Many | A user can own zero or many tasks. Every task must have exactly one owner. |
| `users` → `tasks` (assignee) | One-to-Many (optional) | A user can be assigned zero or many tasks. A task may have no assignee (NULL). |

---

## 4. Data Validation Rules

| Field | Rule |
|-------|------|
| `email` | Must match RFC 5322 pattern; enforced at API layer and DB UNIQUE constraint |
| `password` | Min 8 characters; stored as bcrypt hash (never plain text) |
| `title` | 1–200 characters; required |
| `description` | 0–2000 characters |
| `priority` | Must be one of: `low`, `medium`, `high` |
| `status` | Must be one of: `to-do`, `in-progress`, `done` |
| `due_date` | ISO 8601 date string (YYYY-MM-DD); optional |
| `owner_id` | Must reference an existing user |
| `assignee_id` | If provided, must reference an existing user |

---

## 5. Data Dictionary

| Term | Definition |
|------|-----------|
| **Owner** | The user who created the task and has full edit/delete rights |
| **Assignee** | The user delegated to complete the task; can only change status |
| **Priority** | Urgency signal: `low` (nice to have), `medium` (standard), `high` (urgent) |
| **Status** | Lifecycle stage: `to-do` (not started), `in-progress` (active), `done` (complete) |
| **Overdue** | A task where `due_date < today` and `status ≠ done` |

---

## 6. Migration Strategy

The MVP uses SQLite via SQLAlchemy. The schema is managed by `Flask-Migrate` (Alembic).

**To migrate to PostgreSQL post-MVP:**
1. Update `SQLALCHEMY_DATABASE_URI` in config to point to a PostgreSQL DSN
2. Run `flask db upgrade` – no schema changes required; all types are compatible
3. Optionally enable connection pooling via SQLAlchemy pool settings

---

## 7. Sample Data

```sql
-- Users
INSERT INTO users (name, email, password_hash, created_at) VALUES
  ('Alice Admin', 'alice@example.com', '<bcrypt_hash>', '2026-05-01 09:00:00'),
  ('Bob Builder', 'bob@example.com', '<bcrypt_hash>', '2026-05-01 09:05:00');

-- Tasks
INSERT INTO tasks (title, description, priority, status, due_date, owner_id, assignee_id, created_at, updated_at) VALUES
  ('Design login screen', 'Create wireframes for the login and registration pages', 'high', 'done', '2026-05-03', 1, 2, '2026-05-01 10:00:00', '2026-05-03 15:00:00'),
  ('Implement REST API', 'Build Flask endpoints for task CRUD', 'high', 'in-progress', '2026-05-07', 1, 1, '2026-05-02 09:00:00', '2026-05-04 11:00:00'),
  ('Write unit tests', NULL, 'medium', 'to-do', '2026-05-09', 1, NULL, '2026-05-04 08:00:00', '2026-05-04 08:00:00');
```
