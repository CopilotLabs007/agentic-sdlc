# Task Management App – Wireframes

**Version:** 1.0  
**Date:** 2026-05-05  
**Input Artifacts:** BRD v1.0, HLD v1.0, Features v1.0  

---

## Wireframe Index

| Page | File | Covers |
|------|------|--------|
| Login | [login.md](login.md) | FT-02 (Login) |
| Register | [register.md](register.md) | FT-01 (Registration) |
| Dashboard | [dashboard.md](dashboard.md) | FT-04, FT-07, FT-09 |
| Task Form (Create/Edit) | [task_form.md](task_form.md) | FT-03, FT-05, FT-08 |
| Task Detail | [task_detail.md](task_detail.md) | FT-05, FT-06 |

---

## Navigation Flow

```
                    ┌─────────┐
                    │  Login  │──► Register
                    └────┬────┘
                         │ (auth success)
                         ▼
                   ┌──────────────┐
                   │  Dashboard   │
                   │  (task list) │
                   └──┬───────────┘
          ┌───────────┤
          │           │
          ▼           ▼
   ┌────────────┐  ┌─────────────┐
   │  New Task  │  │ Task Detail │
   │  (form)    │  │  + Edit     │
   └────────────┘  └─────────────┘
```

---

## Design Tokens

| Token | Value | Usage |
|-------|-------|-------|
| Primary | `#2563EB` (blue-600) | Buttons, links, active state |
| Success | `#16A34A` (green-600) | Done status badge |
| Warning | `#D97706` (amber-600) | In-progress status badge |
| Neutral | `#6B7280` (gray-500) | To-do status badge |
| Danger | `#DC2626` (red-600) | High priority, delete action |
| Surface | `#F9FAFB` (gray-50) | Page background |
| Card | `#FFFFFF` | Card background |
| Border | `#E5E7EB` (gray-200) | Card borders, dividers |
| Text Primary | `#111827` (gray-900) | Headings, body text |
| Text Secondary | `#6B7280` (gray-500) | Labels, metadata |

---

## Shared Layout

```
┌──────────────────────────────────────────────────────────┐
│ HEADER                                                   │
│  [☑ TaskApp]          🔍 Search...    [Alice ▾]  [Logout]│
├──────────────────────────────────────────────────────────┤
│                                                          │
│  PAGE CONTENT (varies per page)                         │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

- Header is fixed; page content scrolls independently
- `[☑ TaskApp]` logo links to dashboard
- `🔍 Search...` triggers FT-09 keyword search (debounced 300 ms)
- `[Alice ▾]` shows logged-in user initials; click expands profile menu
- `[Logout]` clears JWT and redirects to login
