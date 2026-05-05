# Wireframe: Task Form (Create / Edit)

**Features:** FT-03 (Create Task), FT-05 (Edit Task), FT-08 (Assign Task)  
**Routes:** `/tasks/new`, `/tasks/<id>/edit`  

---

## Create Layout

```
┌──────────────────────────────────────────────────────────────────┐
│ HEADER  ☑ TaskApp       🔍 Search...          [AB ▾]  [Logout]  │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ← Back to dashboard                                             │
│                                                                  │
│  New Task                                                        │
│  ─────────────────────────────────────────────────────────────  │
│                                                                  │
│  Title *                                                         │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Enter a short, clear task title                           │ │
│  └────────────────────────────────────────────────────────────┘ │
│  0 / 200 characters                                              │
│                                                                  │
│  Description                                                     │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                                                            │ │
│  │  Add more detail (optional)                               │ │
│  │                                                            │ │
│  └────────────────────────────────────────────────────────────┘ │
│  0 / 2000 characters                                             │
│                                                                  │
│  Priority                     Due Date                           │
│  ┌──────────────────────┐     ┌──────────────────────────────┐  │
│  │  Medium            ▾ │     │  YYYY-MM-DD          📅      │  │
│  └──────────────────────┘     └──────────────────────────────┘  │
│                                                                  │
│  Assign to (optional)                                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Search by email...                                        │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  ┌──────────────────┐   ┌────────────────┐                      │
│  │  Create Task (●) │   │  Cancel        │                      │
│  └──────────────────┘   └────────────────┘                      │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## Edit Layout (Task Owner)

Same layout as Create with these differences:

```
│  Edit Task                                                       │
│  ─────────────────────────────────────────────────────────────  │
│  [Title field pre-filled]                                        │
│  [Description field pre-filled]                                  │
│  [Priority: High ▾]     [Due Date: 2026-05-07]                  │
│                                                                  │
│  Status                                                          │
│  ┌──────────────────────────────┐                               │
│  │  In-Progress               ▾ │  ◄── Only visible on Edit     │
│  └──────────────────────────────┘                               │
│                                                                  │
│  Assign to                                                       │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  bob@example.com                               ✕           │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  ┌──────────────────┐   ┌────────────────┐   ┌──────────────┐  │
│  │  Save Changes (●)│   │  Cancel        │   │  🗑 Delete   │  │
│  └──────────────────┘   └────────────────┘   └──────────────┘  │
```

---

## Edit Layout (Assignee – read-only fields)

```
│  Edit Task  (assigned to you)                                   │
│  ─────────────────────────────────────────────────────────────  │
│  Title [read-only, greyed]                                       │
│  Description [read-only, greyed]                                 │
│  Priority [read-only badge]     Due Date [read-only]            │
│                                                                  │
│  Status   ← Only this field is editable                         │
│  ┌──────────────────────────────┐                               │
│  │  In-Progress               ▾ │                               │
│  └──────────────────────────────┘                               │
│                                                                  │
│  ┌──────────────────┐   ┌────────────────┐                      │
│  │  Save Status (●) │   │  Cancel        │                      │
│  └──────────────────┘   └────────────────┘                      │
```

---

## Component Annotations

| # | Element | Behaviour |
|---|---------|-----------|
| 1 | Title | Required; character counter; red border + error if empty on submit |
| 2 | Description | Optional; textarea; resizable |
| 3 | Priority dropdown | Options: Low / Medium (default) / High |
| 4 | Due date picker | Native date input; no date = no deadline |
| 5 | Status dropdown | Only shown on Edit; options: To-Do / In-Progress / Done |
| 6 | Assign to field | Type to search registered users by email; shows matching suggestions |
| 7 | Create / Save button | Primary blue; disabled while submitting |
| 8 | Cancel button | Secondary; navigates back without saving |
| 9 | Delete button | Danger red; triggers confirmation modal; owner-only |

---

## Assignee Search Typeahead

```
│  Assign to (optional)                                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  bob                                                       │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Bob Builder  (bob@example.com)                            │ │
│  │  Bobby Tables (bobby@example.com)                          │ │
│  └────────────────────────────────────────────────────────────┘ │
```

- Minimum 2 characters before search triggers
- Results limited to 5 suggestions
- Click to select; shows selected name as tag with ✕ to clear
- `GET /api/users?q=<email_fragment>`

---

## Delete Confirmation Modal

```
┌──────────────────────────────────────────────────┐
│                                                  │
│  Delete this task?                               │
│                                                  │
│  "Implement REST API"                            │
│                                                  │
│  This action cannot be undone.                   │
│                                                  │
│  ┌──────────────────┐   ┌────────────────────┐  │
│  │  Delete (danger) │   │  Keep Task         │  │
│  └──────────────────┘   └────────────────────┘  │
│                                                  │
└──────────────────────────────────────────────────┘
```

---

## Validation Errors

```
│  Title *                                                         │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                                              [red border]  │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ⛔ Title is required                                            │
```
