# Threshing Floor — Progress

_Last updated: Stage 1 complete_

## ✅ Stage 1 — Foundation (DONE)

- Django project (`threshing_floor`) + `accounts` app created
- Custom `User` model (`accounts.User`) with:
  - `role`: Admin / Member / Guest
  - `status`: Pending / Approved / Rejected
  - login by **email**, not username (custom `EmailAuthBackend`)
- Auth flow:
  - Register (`/accounts/register/`) — new accounts default to `role=Guest`, `status=Pending`
  - Login (`/accounts/login/`) — blocked with a clear message if account is Pending or Rejected
  - Logout (`/accounts/logout/`)
  - Forgot / reset password (`/accounts/password-reset/...`) — Django's built-in flow, themed, emails print to console in dev (see `EMAIL_BACKEND` in settings)
- Pending account approval: enforced at login; Admins can approve/reject + change role via `/admin/` for now (dedicated in-app UI comes in Stage 2)
- Base template: dark theme, gold/white accents, Tailwind (CDN) + HTMX loaded and ready for Stage 3's Kanban board
- Sidebar + topbar shell with role-aware nav (Admin sees a "Manage Users" link)
- Dashboard placeholder page
- Verified end-to-end: register → pending (login blocked) → admin approves → login succeeds → dashboard loads with correct role

### Default admin login (dev only — change this before deploying)
- Email: `admin@threshingfloor.local`
- Password: `ThreshFloor2026!`

## ⏭️ Stage 2 — Member Directory & Permissions (NEXT)
- Member profiles (skills, contact, joined date)
- In-app Admin UI: approve/reject pending accounts, change roles (replacing reliance on `/admin/`)
- Permissions system (inventory-upload grant, temporary event permissions)
- Audit log foundation (logs permission/role changes first)

## Not started yet
- Stage 3 — Tasks
- Stage 4 — Calendar & Events
- Stage 5 — Inventory & QR
- Stage 6 — SOP & Search
- Stage 7 — Reports & Notifications
- Stage 8 — Settings & Polish

## Notes for future you (or another AI tool)
- Tech stack is locked: Django + Django ORM + HTMX. No React/FastAPI/Java.
- Equipment tracking is QR-based, not RFID.
- WhatsApp integration is link/redirect only — no in-app calling.
- Naming is final: **Threshing Floor**.
- Deliberately deferred to post-v1: offline-first sync, auto-expiring permissions (manual revoke for now), full audit log on every action (high-stakes actions only for now), PDF/Excel export (CSV first).
