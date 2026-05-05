# Wireframe: Dashboard

**Features:** FT-04 (View Tasks), FT-07 (Filter), FT-09 (Search)  
**Route:** `/dashboard`  

---

## Layout (Desktop)

```
┌──────────────────────────────────────────────────────────────────┐
│ HEADER                                                           │
│  ☑ TaskApp          🔍 Search tasks...       [AB ▾]   [Logout]  │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  My Tasks                               [+ New Task] (primary)  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ FILTERS                                                  │   │
│  │  Status: [All ▾]   Priority: [All ▾]                    │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  OVERDUE (1)                                                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ 🔴 Write unit tests          [HIGH]  [TO-DO]             │   │
│  │    Due: 2 days ago  ·  Owner: You  ·  Assigned: —        │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  THIS WEEK (2)                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ 🟡 Implement REST API        [HIGH]  [IN-PROGRESS]       │   │
│  │    Due: May 7  ·  Owner: You  ·  Assigned: You           │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ 🟢 Design login screen       [HIGH]  [DONE]              │   │
│  │    Due: May 3  ·  Owner: You  ·  Assigned: Bob           │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ASSIGNED TO ME (1)                                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ 🔵 Review PR #12             [MEDIUM]  [TO-DO]           │   │
│  │    Due: May 10  ·  Owner: Bob  ·  Assigned: You          │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## Task Card Anatomy

```
┌──────────────────────────────────────────────────────────────────┐
│ [colour dot]  Task title text                 [PRIORITY] [STATUS]│
│               Due: May 9  ·  Owner: Name  ·  Assigned: Name      │
└──────────────────────────────────────────────────────────────────┘
```

| Element | Detail |
|---------|--------|
| Colour dot | 🔴 overdue / 🟡 in-progress / 🟢 done / 🔵 to-do |
| Title | Clickable → navigates to Task Detail (`/tasks/<id>`) |
| Priority badge | `HIGH` (red) / `MEDIUM` (amber) / `LOW` (gray) |
| Status badge | `TO-DO` (gray) / `IN-PROGRESS` (amber) / `DONE` (green) |
| Due date | ISO date formatted as "May 9"; red text if overdue |
| Owner / Assigned | Display names; "You" if current user |

---

## Filter Bar

```
Status: [All ▾]       Priority: [All ▾]
         ──────                  ──────
         All          (●)        All
         To-Do                   Low
         In-Progress             Medium
         Done                    High
```

- Dropdowns update task list instantly (no page reload)
- Both filters can be combined
- "All" resets the respective filter
- Active filter badge shown: `Status: In-Progress ✕`

---

## Search Behaviour

```
🔍 REST...
               ┌─────────────────────────────────────────┐
               │  Results for "REST"                     │
               │                                         │
               │  🟡 Implement REST API    [HIGH][IN-PRG] │
               └─────────────────────────────────────────┘
```

- Triggered on Enter or 300 ms after last keystroke
- Case-insensitive substring match on task title
- Results replace the normal task list sections
- Clear (✕) button resets search and restores full list

---

## Empty States

### No tasks yet

```
│                                                          │
│              📋                                          │
│       No tasks yet                                       │
│  Create your first task to get started.                  │
│       [+ New Task]  (primary button)                     │
│                                                          │
```

### No results for filter/search

```
│                                                          │
│              🔍                                          │
│    No tasks match your filters                           │
│  Try adjusting the status or priority filter.            │
│                                                          │
```

---

## Responsive (Mobile)

- Header collapses search to icon; taps to expand
- Task cards stack full-width
- Filter bar scrolls horizontally
- `[+ New Task]` becomes a floating action button (bottom-right)
