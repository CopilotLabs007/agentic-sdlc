# Wireframe: Register Page

**Feature:** FT-01 – User Registration  
**Route:** `/register`  

---

## Layout

```
┌──────────────────────────────────────────────────────────┐
│                                                          │
│                   ☑  TaskApp                             │
│                                                          │
│         ┌──────────────────────────────────┐            │
│         │  Create your account             │            │
│         │                                  │            │
│         │  Full name                       │            │
│         │  ┌──────────────────────────┐    │            │
│         │  │  Alice Admin             │    │            │
│         │  └──────────────────────────┘    │            │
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
│         │  Must be at least 8 characters   │            │
│         │                                  │            │
│         │  Confirm password                │            │
│         │  ┌──────────────────────────┐    │            │
│         │  │  ••••••••                │    │            │
│         │  └──────────────────────────┘    │            │
│         │                                  │            │
│         │  ┌──────────────────────────┐    │            │
│         │  │  Create account (primary)│    │            │
│         │  └──────────────────────────┘    │            │
│         │                                  │            │
│         │  Already have an account?        │            │
│         │  [Sign in] (link)                │            │
│         └──────────────────────────────────┘            │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## Component Annotations

| # | Element | Behaviour |
|---|---------|-----------|
| 1 | Full name field | `type="text"`, required, max 100 chars |
| 2 | Email field | `type="email"`, required; client-side format validation |
| 3 | Password field | `type="password"`, required, min 8 chars; strength hint shown below |
| 4 | Confirm password | Must match password; red border + inline error if mismatch |
| 5 | Create account button | Primary blue; disabled until all fields valid |
| 6 | Sign in link | Navigates to `/login` |

---

## Validation & Error States

### Field-level errors (inline)

```
│  Email address                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  not-an-email                                    │  │
│  └──────────────────────────────────────────────────┘  │
│  ⛔ Please enter a valid email address                  │
```

```
│  Confirm password                                       │
│  ┌──────────────────────────────────────────────────┐  │
│  │  •••••••                                         │  │
│  └──────────────────────────────────────────────────┘  │
│  ⛔ Passwords do not match                              │
```

### Server-level error (duplicate email)

```
│  ┌──────────────────────────────────────────────────┐  │
│  │ ⚠  An account with this email already exists.    │  │
│  │    Sign in instead?                              │  │
│  └──────────────────────────────────────────────────┘  │
```

---

## Success Flow

1. All fields valid → Create account button enabled
2. Submit → spinner on button
3. Account created → auto-logged in (JWT stored)
4. Redirect to `/dashboard`
