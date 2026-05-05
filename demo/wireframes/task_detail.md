# Wireframe: Task Detail

**Features:** FT-05 (View/Edit), FT-06 (Delete)  
**Route:** `/tasks/<id>`  

---

## Layout (Task Owner View)

```
┌──────────────────────────────────────────────────────────────────┐
│ HEADER  ☑ TaskApp       🔍 Search...          [AB ▾]  [Logout]  │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ← Back to dashboard                                             │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Implement REST API                     [✏ Edit] [🗑 Del]│   │
│  │                                                          │   │
│  │  Status       Priority     Due Date     Assigned to      │   │
│  │  [IN-PROGRESS] [HIGH]      May 7, 2026  Bob Builder      │   │
│  │                                                          │   │
│  │  ─────────────────────────────────────────────────────   │   │
│  │                                                          │   │
│  │  Description                                             │   │
│  │  Build Flask endpoints for task CRUD including auth,     │   │
│  │  tasks blueprint, and service layer.                     │   │
│  │                                                          │   │
│  │  ─────────────────────────────────────────────────────   │   │
│  │                                                          │   │
│  │  Metadata                                                │   │
│  │  Created:  May 2, 2026 at 9:00 AM  by Alice Admin        │   │
│  │  Updated:  May 4, 2026 at 11:00 AM                       │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## Layout (Assignee View – read-only)

Same layout but `[✏ Edit]` opens the status-only edit form, and `[🗑 Del]` is hidden.

```
│  Implement REST API                       [✏ Update Status]     │
│                                                                  │
│  Status       Priority     Due Date     Owner                    │
│  [IN-PROGRESS] [HIGH]      May 7, 2026  Alice Admin              │
```

---

## Status Change Inline (Quick Update)

Users can change status directly from the detail view via a dropdown (no separate edit page needed):

```
│  Status                                                          │
│  ┌──────────────────────────────┐                               │
│  │  In-Progress               ▾ │                               │
│  └──────────────────────────────┘                               │
│                         [Save Status]                            │
```

---

## Component Annotations

| # | Element | Owner | Assignee |
|---|---------|-------|---------|
| 1 | Task title | Read-only (click Edit) | Read-only |
| 2 | Status dropdown | Editable inline | Editable inline |
| 3 | Priority badge | Read-only | Read-only |
| 4 | Due date | Read-only | Read-only |
| 5 | Assigned to | Shows user name | Shows "You" |
| 6 | Description | Read-only | Read-only |
| 7 | Edit button | Opens `/tasks/<id>/edit` | Opens status-only edit |
| 8 | Delete button | Visible; triggers modal | Hidden |
| 9 | Created/Updated | Shown for all | Shown for all |

---

## Navigation

- `← Back to dashboard` always returns to `/dashboard` with filters preserved
- `[✏ Edit]` navigates to `/tasks/<id>/edit`
- After delete confirmation → redirect to `/dashboard` with success toast

---

## Success / Error Toasts

```
┌──────────────────────────────────────────────────────────────────┐
│ HEADER                                                           │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ ✓  Task status updated to Done                       ✕   │   │
│  └──────────────────────────────────────────────────────────┘   │
```

- Toasts appear below the header, auto-dismiss after 4 seconds
- Green background for success, red for errors
- ✕ allows manual dismissal
