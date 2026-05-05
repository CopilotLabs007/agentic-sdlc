# Wireframe: Login Page

**Feature:** FT-02 – User Login  
**Route:** `/login`  

---

## Layout

```
┌──────────────────────────────────────────────────────────┐
│                                                          │
│                   ☑  TaskApp                             │
│                                                          │
│         ┌──────────────────────────────────┐            │
│         │  Sign in to your account         │            │
│         │                                  │            │
│         │  Email address                   │            │
│         │  ┌──────────────────────────┐    │            │
│         │  │  alice@example.com       │    │            │
│         │  └──────────────────────────┘    │            │
│         │                                  │            │
│         │  Password                        │            │
│         │  ┌──────────────────────────┐    │            │
│         │  │  ••••••••                │    │            │
│         │  └──────────────────────────┘    │            │
│         │                                  │            │
│         │  ┌──────────────────────────┐    │            │
│         │  │     Sign in (primary)    │    │            │
│         │  └──────────────────────────┘    │            │
│         │                                  │            │
│         │  Don't have an account?          │            │
│         │  [Register here] (link)          │            │
│         └──────────────────────────────────┘            │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## Component Annotations

| # | Element | Behaviour |
|---|---------|-----------|
| 1 | Email field | `type="email"`, required, autofocus |
| 2 | Password field | `type="password"`, required |
| 3 | Sign in button | Primary blue; submits form via `POST /api/auth/login` |
| 4 | Error state | Inline error banner below button: "Invalid email or password" (HTTP 401) |
| 5 | Register link | Navigates to `/register` |

---

## Error States

```
│  ┌───────────────────────────────────────────────────┐  │
│  │ ⚠  Invalid email or password. Please try again.   │  │
│  └───────────────────────────────────────────────────┘  │
```

- Error banner appears below the Sign in button
- Both fields retain their values (email stays; password clears)
- No indication of which field is wrong (prevents user enumeration)

---

## Success Flow

1. User submits valid credentials
2. Spinner shown on Sign in button (loading state)
3. JWT stored in `localStorage`
4. Redirect to `/dashboard`
