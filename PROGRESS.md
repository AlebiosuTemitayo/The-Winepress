# Threshing Floor — Progress

_Last updated: Stage 4 complete_

## ✅ Stage 1 — Foundation (DONE)
Django project + `accounts` app, custom User model (role, status), email login, register/login/logout/forgot-reset password, pending approval enforced at login, dark theme + gold/white accents, sidebar/topbar shell.

## ✅ Stage 2 — Member Directory & Permissions (DONE)
`MemberProfile` (skills + notes), Member Directory, "My Profile", in-app Admin approval UI, member/role management, **Permissions system** (`accounts.Permission` — reusable grant/revoke mechanism), Audit log, self-demotion safeguard.

## ✅ Stage 3 — Tasks (DONE)
`tasks` app — Task CRUD, status flow (Pending → Accepted → In Progress → Completed/Cancelled), `task_create` permission for Members, comments, attachments, list + Kanban views, in-app notifications with a topbar bell icon.

## ✅ Stage 4 — Calendar & Events (DONE)

New `events` app:
- **Event model** — title, description, location, date, status (Upcoming/Completed/Cancelled), coordinator, creator
- **Event creation permission**: Admins can always create events; Members need the `event_create` permission (same pattern as Task Creation) — grant it from Manage Members → Permissions
- **Flexible timeline** — the creator adds their own labeled items with a time each (e.g. "Arrival" 8:00am, "Sound Check" 8:30am, "Service Start" 10:00am, "Pack-up" 12:30pm) rather than a fixed set of stages
- **Member assignment** — assign approved members to an event with an optional role note (e.g. "Camera 2")
- **Equipment** — free-text notes field for now; will connect to real Inventory items once Stage 5 builds that out
- **Event coordinator** — automatically gets edit rights to that specific event, no separate permission grant needed
- **Temporary event edit permission** — the `event_edit` Permission kind from Stage 2 is now properly linked to a real `Event` via a foreign key (previously just a free-text label). Admins pick the actual event from a dropdown on the Manage Members → Permissions page.
- **Calendar views** — Month, Week, and Day, all built server-side with Python's `calendar` module (no external JS calendar library), consistent with the dark/gold theme
- Access control tested: Guests can view but not create/edit/assign; only the creator, coordinator, Admin, or someone with a granted `event_edit` permission for that specific event can edit; edge cases (event with no coordinator, no description, no timeline) all render without crashing

### Default admin login (dev only — change this before deploying)
- Email: `admin@threshingfloor.local`
- Password: `ThreshFloor2026!`

## ⏭️ Stage 5 — Inventory & QR (NEXT)
- Equipment CRUD, categories, status tracking (Available/Checked Out/Maintenance/Damaged/Lost)
- QR code generation per item, QR-based check-out/check-in (browser camera scan)
- Event inventory sheet — replaces the free-text `equipment_notes` field on Event with real linked items, taken/returned/missing/damaged with auto-discrepancy detection
- Immutable inventory history

## Not started yet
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
- Template gotcha learned in Stage 3: chaining `|default:` filters where the fallback itself does attribute access on a possibly-`None` object throws a hard error instead of failing silently. Use `{% if %}` blocks instead when the object itself might be `None`. Stage 4 followed this pattern from the start.
- Sidebar active-page highlighting uses `request.resolver_match.app_name` for Tasks and Calendar (so it stays highlighted across all their sub-pages like detail/edit/kanban/calendar-week), and exact `request.path` matching for single-page Accounts sections.



