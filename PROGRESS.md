# Threshing Floor — Progress

_Last updated: Stage 2 complete_

## ✅ Stage 1 — Foundation (DONE)

- Django project (`threshing_floor`) + `accounts` app created
- Custom `User` model (`accounts.User`) with:
  - `role`: Admin / Member / Guest
  - `status`: Pending / Approved / Rejected
  - login by **email**, not username (custom `EmailAuthBackend`)
- Auth flow: register, login, logout, forgot/reset password (Django's built-in flow, themed, emails print to console in dev)
- Pending account approval: enforced at login
- Base template: dark theme, gold/white accents, Tailwind (CDN) + HTMX loaded and ready for Stage 3's Kanban board
- Sidebar + topbar shell, dashboard placeholder

## ✅ Stage 2 — Member Directory & Permissions (DONE)

- `MemberProfile` model (one-to-one with User): skill checkboxes (Camera/Audio/Livestream/Editing/Setup) + free-text notes. Auto-created via signal whenever a User is created.
- Member Directory page (`/accounts/directory/`) — all approved members, their skills, notes, joined date
- "My Profile" page (`/accounts/profile/`) — each member edits their own skills/notes
- **In-app Admin approval UI** (`/accounts/pending/`) — replaces relying on `/admin/`: lists pending accounts, Admin picks a role and Approves or Rejects in one action
- **Member management** (`/accounts/members/`) — Admin changes any approved member's role
- **Permissions system** (`accounts.Permission` model + `/accounts/members/<id>/permissions/`):
  - `inventory_upload` — lets a Member manage inventory (normally Admin-only)
  - `event_edit` — temporary edit access to a specific event (event FK will connect properly once Events exist in Stage 4; for now it's a free-text event reference)
  - Grant / revoke UI; manually revoked for now (auto-expiry deferred per the v1 plan)
- **Audit log foundation** (`accounts.AuditLogEntry` model + `/accounts/audit-log/`) — logs approvals, rejections, role changes, permission grants/revokes, who did it, and when
- All Admin-only pages return a 403 for non-admins (tested)
- Verified end-to-end: register → admin approves w/ role → member edits profile → shows in directory → admin changes role → admin grants/revokes permission → all actions appear in audit log

### Default admin login (dev only — change this before deploying)
- Email: `admin@threshingfloor.local`
- Password: `ThreshFloor2026!`

## ⏭️ Stage 3 — Tasks (NEXT)
- Task CRUD, assignment, priority, due dates
- Status flow (Pending → Accepted → In Progress → Completed/Cancelled)
- Comments, progress updates, attachments
- List/table view + Kanban board
- Notifications trigger on status change

## Not started yet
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
- Running in GitHub Codespaces: `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` in `settings.py` already include `.app.github.dev` — if you switch environments (e.g. deploy for real), revisit those two settings.

