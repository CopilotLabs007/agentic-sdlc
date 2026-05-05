# Features – Task Management App MVP

**Derived from:** Epics v1.0  
**Version:** 1.0  

---

## Feature Traceability Matrix

| Feature ID | Feature Name | Parent Epic | BRD Ref | Priority |
|------------|--------------|-------------|---------|---------|
| FT-01 | User Registration | EP-01 | FR-01 | Must Have |
| FT-02 | User Login / Logout | EP-01 | FR-02 | Must Have |
| FT-03 | Create Task | EP-02 | FR-03, FR-09 | Must Have |
| FT-04 | View Task List (Dashboard) | EP-02, EP-03 | FR-04 | Must Have |
| FT-05 | Edit Task | EP-02 | FR-05 | Must Have |
| FT-06 | Delete Task | EP-02 | FR-06 | Must Have |
| FT-07 | Filter Tasks | EP-03 | FR-08 | Should Have |
| FT-08 | Assign Task to User | EP-04 | FR-07 | Should Have |
| FT-09 | Keyword Search | EP-03 | FR-10 | Could Have |

---

## FT-01 – User Registration

**Epic:** EP-01  
**Priority:** Must Have  

**Description:**  
A new visitor can create an account by providing their name, email address, and a password. The system validates uniqueness of the email and stores a hashed password.

**User Story:**  
> As a new visitor, I want to register with my email and a password so that I can access the Task Management App securely.

**Acceptance Criteria:**
1. Registration form collects: full name, email, password, confirm password
2. Email format is validated client-side and server-side
3. Password must be ≥ 8 characters
4. Confirm password must match password
5. Duplicate email returns HTTP 409 with message "Email already registered"
6. On success, user is redirected to dashboard (auto-logged in)
7. Password is stored as a bcrypt hash; plain text never persists

**API Endpoint:** `POST /api/auth/register`

---

## FT-02 – User Login / Logout

**Epic:** EP-01  
**Priority:** Must Have  

**Description:**  
Registered users can log in with email and password to receive a JWT, and log out to invalidate the session client-side.

**User Story:**  
> As a registered user, I want to log in with my email and password so that I can manage my tasks securely.

**Acceptance Criteria:**
1. Login form collects email and password
2. Invalid credentials return HTTP 401 with generic message (no user enumeration)
3. Successful login returns a JWT (expires in 24 h)
4. JWT is stored in `localStorage` by the client
5. Logout clears the JWT and redirects to login page
6. Protected routes return HTTP 401 when JWT is absent or expired

**API Endpoints:** `POST /api/auth/login`, `POST /api/auth/logout`

---

## FT-03 – Create Task

**Epic:** EP-02  
**Priority:** Must Have  

**Description:**  
Authenticated users can create a task by providing a title and optionally a description, priority, and due date.

**User Story:**  
> As an authenticated user, I want to create a new task so that I can track a piece of work.

**Acceptance Criteria:**
1. Create Task form collects: title (required), description, priority (default: medium), due date
2. Title ≤ 200 characters; description ≤ 2000 characters
3. Task is created with status = "to-do" and owner = logged-in user
4. created_at and updated_at set by server on creation
5. On success, task appears at top of dashboard list
6. Missing title returns HTTP 400 with field-level error

**API Endpoint:** `POST /api/tasks`

---

## FT-04 – View Task List (Dashboard)

**Epic:** EP-02, EP-03  
**Priority:** Must Have  

**Description:**  
The dashboard displays all tasks the user owns or is assigned to, sorted by due date ascending (overdue first).

**User Story:**  
> As an authenticated user, I want to see all my tasks on a dashboard so that I know what needs attention.

**Acceptance Criteria:**
1. Dashboard visible immediately after login
2. Shows tasks owned by or assigned to the logged-in user
3. Each task card displays: title, priority badge, status badge, due date, assignee avatar/initials
4. Overdue tasks (due date < today, status ≠ done) are visually highlighted
5. Empty state shown when no tasks exist: "No tasks yet – create your first one!"
6. Page loads in < 1 second for up to 200 tasks

**API Endpoint:** `GET /api/tasks`

---

## FT-05 – Edit Task

**Epic:** EP-02  
**Priority:** Must Have  

**Description:**  
Task owners can update any field of a task. Assignees can update the status only.

**User Story:**  
> As a task owner, I want to edit my task details so that I can keep information up to date.

**Acceptance Criteria:**
1. Edit form pre-populates all current task values
2. Task owner can change: title, description, priority, due date, status, assignee
3. Assignee (non-owner) can change status only; other fields are read-only
4. updated_at is refreshed on every successful edit
5. Non-owner/non-assignee receives HTTP 403
6. Optimistic UI update on save (no full page reload)

**API Endpoint:** `PUT /api/tasks/<id>`

---

## FT-06 – Delete Task

**Epic:** EP-02  
**Priority:** Must Have  

**Description:**  
Task owners can permanently delete a task after confirming the action.

**User Story:**  
> As a task owner, I want to delete a task I no longer need.

**Acceptance Criteria:**
1. Delete option available only to task owner
2. Confirmation dialog shown before deletion: "Delete this task? This cannot be undone."
3. On confirm, task is permanently removed from the database
4. Task disappears from dashboard immediately (optimistic removal)
5. Non-owner delete attempt returns HTTP 403

**API Endpoint:** `DELETE /api/tasks/<id>`

---

## FT-07 – Filter Tasks

**Epic:** EP-03  
**Priority:** Should Have  

**Description:**  
Users can filter the task dashboard by status and/or priority using dropdown controls.

**User Story:**  
> As a user, I want to filter tasks by status and priority so that I can focus on what matters most.

**Acceptance Criteria:**
1. Filter bar shows dropdowns for Status and Priority
2. Both filters can be applied simultaneously
3. "All" option resets each filter
4. Filtered results update without page reload
5. Active filter state preserved on task edit/delete

**API Endpoint:** `GET /api/tasks?status=<>&priority=<>`

---

## FT-08 – Assign Task to User

**Epic:** EP-04  
**Priority:** Should Have  

**Description:**  
Task owners can assign a task to another registered user, who will then see it on their dashboard.

**User Story:**  
> As a task owner, I want to assign a task to a team member so they know it's their responsibility.

**Acceptance Criteria:**
1. Assignee field in task form accepts a registered user's email
2. Only registered users can be assigned (validated server-side)
3. Assigned user sees task on their dashboard under "Assigned to Me"
4. Owner can change or clear the assignee
5. Assigning to self is permitted

**API Endpoint:** `PUT /api/tasks/<id>` (assignee_id field)

---

## FT-09 – Keyword Search

**Epic:** EP-03  
**Priority:** Could Have  

**Description:**  
Users can search tasks by typing a keyword that is matched against task titles.

**User Story:**  
> As a user, I want to search tasks by keyword so that I can find a specific task quickly.

**Acceptance Criteria:**
1. Search input is present in the dashboard header
2. Search is triggered on Enter or after 300 ms debounce
3. Matches are case-insensitive and substring-based
4. Search can be combined with status/priority filters
5. No results state: "No tasks match your search."

**API Endpoint:** `GET /api/tasks?q=<keyword>`
