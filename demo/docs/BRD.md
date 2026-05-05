# Business Requirements Document (BRD)
## Task Management App – MVP

**Version:** 1.0  
**Date:** 2026-05-05  
**Status:** Approved  

---

## 1. Executive Summary

The Task Management App is a lightweight, web-based application that enables individuals and small teams to create, organise, assign, and track tasks through completion. The MVP focuses on the core task lifecycle: creation → assignment → progress tracking → completion, delivered as a single-page experience backed by a Python/Flask REST API and a SQLite datastore.

---

## 2. Business Objectives

| # | Objective | Success Metric |
|---|-----------|---------------|
| BO-1 | Reduce time spent coordinating work via email/chat | Team reports ≥ 30 % fewer status-update messages in 30 days |
| BO-2 | Give every team member real-time visibility into task status | All tasks visible on dashboard within 1 second of update |
| BO-3 | Provide a zero-friction onboarding path | New user can create first task within 2 minutes of sign-up |

---

## 3. Scope

### 3.1 In Scope (MVP)

- User registration and login (email + password)
- Create, read, update, delete (CRUD) tasks
- Task fields: title, description, priority (low / medium / high), due date, status (to-do / in-progress / done), assignee
- Personal dashboard listing tasks assigned to the logged-in user
- Simple search/filter by status and priority
- Basic audit log (created_at, updated_at)

### 3.2 Out of Scope (Post-MVP)

- Team workspaces / organisations
- File attachments
- Real-time notifications (WebSocket / push)
- Third-party integrations (Slack, Jira, GitHub)
- Mobile native apps
- Advanced reporting and analytics
- Role-based access control beyond owner/assignee

---

## 4. Stakeholders

| Role | Name/Team | Interest |
|------|-----------|---------|
| Product Owner | TBD | Feature prioritisation |
| Development Team | Engineering | Implementation |
| End Users | Individual contributors / small teams | Daily use |
| QA | Engineering | Quality assurance |

---

## 5. Functional Requirements

| ID | Requirement | Priority |
|----|-------------|---------|
| FR-01 | Users can register with email and password | Must Have |
| FR-02 | Users can log in and receive a session token | Must Have |
| FR-03 | Authenticated users can create a new task | Must Have |
| FR-04 | Users can view a list of all tasks they own or are assigned | Must Have |
| FR-05 | Users can update task title, description, priority, due date, status | Must Have |
| FR-06 | Users can delete a task they own | Must Have |
| FR-07 | Users can assign a task to another registered user | Should Have |
| FR-08 | Users can filter tasks by status and priority | Should Have |
| FR-09 | System records created_at and updated_at timestamps | Must Have |
| FR-10 | Users can search tasks by title keyword | Could Have |

---

## 6. Non-Functional Requirements

| ID | Category | Requirement |
|----|----------|-------------|
| NFR-01 | Performance | Dashboard loads in < 1 second for up to 200 tasks |
| NFR-02 | Security | Passwords hashed with bcrypt; JWT session tokens |
| NFR-03 | Reliability | 99 % uptime target for MVP (single-instance acceptable) |
| NFR-04 | Usability | Core flows completable in ≤ 3 clicks |
| NFR-05 | Maintainability | Test coverage ≥ 70 % for API layer |
| NFR-06 | Scalability | Architecture must support horizontal scaling post-MVP |

---

## 7. Constraints

- Technology stack: Python 3.11+, Flask, SQLite (dev/MVP), pytest
- Delivery timeline: 2-week sprint MVP
- Single developer or pair; no dedicated DevOps at MVP stage
- No external paid services

---

## 8. Assumptions

- Users have access to a modern web browser (Chrome / Firefox / Edge)
- Team size ≤ 20 users for MVP load expectations
- Email uniqueness enforced at the database level

---

## 9. Success Criteria

- All Must Have functional requirements delivered and tested
- Application starts cleanly with `flask run`
- `pytest -q` passes with ≥ 70 % coverage on API routes
- A new user can complete the full task lifecycle (create → assign → complete) without external guidance
