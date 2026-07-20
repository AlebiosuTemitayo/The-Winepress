# Threshing Floor — Progress

_Last updated: Stage 3 complete_

## ✅ Stage 1 — Foundation (DONE)
See below sections — condensed here since Stages 2-3 build on it.
- Django project + `accounts` app, custom User model (role, status), email login
- Register/login/logout/forgot-reset password, pending approval enforced at login
- Dark theme + gold/white accents, sidebar/topbar shell

## ✅ Stage 2 — Member Directory & Permissions (DONE)
- `MemberProfile` (skills + notes), auto-created per user
- Member Directory, "My Profile" pages
- In-app Admin approval UI, member/role management
- **Permissions system** (`accounts.Permission`) — reusable grant/revoke mechanism, currently supports: `inventory_upload`, `event_edit`, `task_create`
- Audit log — approvals, rejections, role changes, permission grants/revokes
- Self-demotion safeguard: an Admin can't remove their own Admin role from the Manage Members page

## ✅ Stage 3 — Tasks (DONE)

New `tasks` app:
- **Task model** — title, description, priority (Low/Medium/High/Urgent), due date, status, creator, assignee
- **Status flow**: Pending → Accepted → In Progress → Completed, with Cancel available to the creator/Admin at any point before Completed. Only the assignee or an Admin can advance status.
- **Task creation permission**: Admins can always create tasks. Members need the `task_create` permission (grant it from Manage Members → Permissions, same UI built in Stage 2) — useful for e.g. an event coordinator who needs to create tasks for their event.
- **Comments** — any Approved Member/Admin can comment; Guests are read-only (view only, no comment/create/attach)
- **Attachments** — any file type, no size cap for now; served from `/media/` in dev
- **List/table view** (`/tasks/`) — filter by status or "assigned to me"
- **Kanban view** (`/tasks/kanban/`) — columns by status; drag-and-drop is deferred to a later polish pass, status changes happen from the task detail page for now
- **Notifications** (`tasks.Notification`) — created when a task is assigned or its status changes; bell icon + unread count in the topbar, full list at `/tasks/notifications/`
- Access control tested: Guests can view but not create/comment/attach; only assignee or Admin can advance status; only creator or Admin can edit/delete/cancel a task; only Admin (or task_create-permitted Members) can create tasks

### Default admin login (dev only — change this before deploying)
- Email: `admin@threshingfloor.local`
- Password: `ThreshFloor2026!`

## ⏭️ Stage 4 — Calendar & Events (NEXT)
- Event CRUD with full timeline (arrival → setup → service → pack-up)
- Assign members/equipment to events
- Event coordinator role + temporary editing permissions (the `event_edit` Permission kind from Stage 2 will finally connect to a real Event model instead of a free-text reference)
- Month/week/day calendar views

## Not started yet
- Stage 5 — Inventory & QR
- Stage 6 — SOP & Search
- Stage 7 — Reports & Notifications (full notification center; Stage 3 already has the foundation)
- Stage 8 — Settings & Polish

## Notes for future you (or another AI tool)
- Tech stack is locked: Django + Django ORM + HTMX. No React/FastAPI/Java.
- Equipment tracking is QR-based, not RFID.
- WhatsApp integration is link/redirect only — no in-app calling.
- Naming is final: **Threshing Floor**.
- Deliberately deferred to post-v1: offline-first sync, auto-expiring permissions (manual revoke for now), full audit log on every action (high-stakes actions only for now), PDF/Excel export (CSV first), Kanban drag-and-drop.
- Running in GitHub Codespaces: `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` in `settings.py` already include `.app.github.dev` and `localhost:8000` — if you switch environments (e.g. deploy for real), revisit those two settings.
- Template gotcha learned in Stage 3: chaining `|default:` filters where the fallback itself does attribute access on a possibly-`None` object (e.g. `task.assigned_to.get_full_name|default:task.assigned_to.email`) throws a hard `VariableDoesNotExist` error instead of failing silently. Use `{% if %}` blocks instead when the object itself might be `None`.


