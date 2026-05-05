# Epics – Task Management App MVP

**Derived from:** BRD v1.0  
**Version:** 1.0  

---

## Epic Overview

| Epic ID | Epic Name | Business Objective | Priority |
|---------|-----------|--------------------|---------|
| EP-01 | User Authentication & Identity | BO-3 | Must Have |
| EP-02 | Task Lifecycle Management | BO-1, BO-2 | Must Have |
| EP-03 | Task Discovery & Navigation | BO-2 | Should Have |
| EP-04 | Collaboration & Assignment | BO-1 | Should Have |

---

## EP-01 – User Authentication & Identity

**Goal:** Allow users to securely register, log in, and manage their identity so that all subsequent actions are attributable and private.

**Business Value:** Zero-friction onboarding is a core objective (BO-3). Without authentication there is no personalised experience.

**Acceptance Criteria:**

- A new visitor can register using an email address and password
- Duplicate email registration is rejected with a clear error
- A registered user can log in and receive a session token (JWT)
- An invalid login attempt returns a generic error (no user enumeration)
- Authenticated routes return 401 when called without a valid token
- Passwords are never stored in plain text

**Out of Scope for this Epic:**

- OAuth / social login
- Password reset via email
- Multi-factor authentication

**Estimated Size:** Medium (3–5 story points)

---

## EP-02 – Task Lifecycle Management

**Goal:** Provide full CRUD operations on tasks so that users can capture, update, and close out work items.

**Business Value:** This is the core value proposition of the product and directly supports BO-1 (reducing coordination overhead) and BO-2 (real-time visibility).

**Acceptance Criteria:**

- Authenticated user can create a task with title, description, priority, due date
- Task is created in "to-do" status by default
- User can edit any field of a task they own
- User can move a task through statuses: to-do → in-progress → done
- User can delete a task they own; deleted tasks are permanently removed
- All tasks carry created_at and updated_at timestamps set by the server

**Out of Scope for this Epic:**

- File attachments
- Comments / activity log
- Sub-tasks

**Estimated Size:** Large (8–13 story points)

---

## EP-03 – Task Discovery & Navigation

**Goal:** Give users a clear, filterable view of their tasks so they can quickly find what needs attention.

**Business Value:** Visibility (BO-2) is only achieved if users can locate relevant tasks without scrolling through noise.

**Acceptance Criteria:**

- Dashboard shows all tasks owned by or assigned to the logged-in user
- User can filter task list by status (to-do / in-progress / done)
- User can filter task list by priority (low / medium / high)
- Filters can be combined
- Results update without full page reload
- Keyword search across task titles is available

**Out of Scope for this Epic:**

- Saved filter presets
- Advanced Boolean search
- Sorting by multiple columns simultaneously

**Estimated Size:** Medium (5–8 story points)

---

## EP-04 – Collaboration & Assignment

**Goal:** Allow a task owner to delegate work by assigning tasks to other registered users.

**Business Value:** Team coordination (BO-1) requires shared ownership of tasks.

**Acceptance Criteria:**

- Task owner can assign a task to any registered user by searching their email
- Assigned user sees the task on their dashboard
- Task owner can re-assign or unassign a task
- Assignee cannot delete a task they do not own

**Out of Scope for this Epic:**

- Team / workspace management
- Notifications to assignee
- Assignment history

**Estimated Size:** Small (2–3 story points)

---

## Epic Dependency Map

```
EP-01 (Auth)
    └─► EP-02 (Task CRUD)
            └─► EP-03 (Discovery)
            └─► EP-04 (Assignment)
```

All subsequent epics depend on EP-01 being completed first. EP-03 and EP-04 can be developed in parallel once EP-02 is stable.
