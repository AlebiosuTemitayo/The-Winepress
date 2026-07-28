# Threshing Floor — Progress

_Last updated: Stage 7 complete_

## ✅ Stage 1 — Foundation (DONE)
Django project + `accounts` app, custom User model (role, status), email login, register/login/logout/forgot-reset password, pending approval enforced at login, dark theme + gold/white accents, sidebar/topbar shell.

## ✅ Stage 2 — Member Directory & Permissions (DONE)
`MemberProfile` (skills + notes), Member Directory, "My Profile", in-app Admin approval UI, member/role management, **Permissions system** (`accounts.Permission` — reusable grant/revoke mechanism), Audit log, self-demotion safeguard.

## ✅ Stage 3 — Tasks (DONE)
`tasks` app — Task CRUD, status flow (Pending → Accepted → In Progress → Completed/Cancelled), `task_create` permission for Members, comments, attachments, list + Kanban views, in-app notifications with a topbar bell icon.

## ✅ Stage 4 — Calendar & Events (DONE)
`events` app — Event CRUD, `event_create` permission, flexible custom timelines, member assignment, coordinator role (automatic edit rights), `event_edit` temporary permission properly linked to a real Event, Month/Week/Day calendars with a themed click-to-create flow (click an empty date → confirm → create; click a date with one event → straight to it; two+ events → day view with its own "+ New Event" button).

## ✅ Stage 5 — Inventory & QR (DONE, then expanded on request)

New `inventory` app:
- **Equipment CRUD** — name, status (Available/Checked Out/Maintenance/Damaged/Lost), managed by Admins or Members with the `inventory_upload` permission (built in Stage 2). Only the edit form (not create) exposes status — new items always start Available, but a manager can manually correct status (e.g. Maintenance) later, logged to history.
- **Categories — admin-managed, multi-select** (expanded from the original single fixed-choice design): `EquipmentCategory` is its own model, seeded with Camera/Audio/Livestream/Editing/Setup/Other via a data migration, but **Admins can create their own custom categories** too (`/inventory/categories/`). Each item can belong to **multiple** categories (e.g. a laptop tagged both Editing and Livestream) via a `ManyToManyField`.
- **QR codes** — every item gets a unique code, QR image generated on the fly (`qrcode` + Pillow, no stored image files)
- **Camera-based check-in/check-out** — `/inventory/scan/` opens the device camera (via the `html5-qrcode` JS library from CDN) and decodes QR codes live; a manual code-entry field is always available underneath as a fallback for devices without a camera, or for testing
- **Event equipment sheet** — replaces the free-text `equipment_notes` field removed from Event in Stage 4. Add real inventory items to an event, mark them Assigned → Taken → Returned/Missing/Damaged, either from the sheet page or by scanning (scoped to that event via `?event=<id>`). Auto-discrepancy detection shows a red banner for anything Missing/Damaged.
- **Inventory Sheets** (`inventory.InventoryAudit` + `InventoryAuditRow`) — a periodic full audit/count, separate from the day-to-day catalog. Start one with a title/date/location/who's-taking-it, then fill in rows either by scanning each item's QR (`/inventory/audits/<id>/scan/`, auto-fills the row, alphabetically sorted) or typing a name manually (including equipment not in the catalog). Each row's State (Good/Damaged-working/Damaged-not-working/Missing/Lost) requires a Description unless it's Good. **An audit updates the linked item's live status too** — audits and the everyday checkout/checkin system share the same source of truth (`InventoryItem.status`), per explicit decision. Downloadable as CSV.
- **Damage Reports** (`inventory.DamageReport`) — any approved non-Guest user (not just managers) can file one: unit, equipment (catalog item or free text), date/time it happened, description. Filing one automatically marks the linked item Damaged, logs to history, and notifies all Admins via the existing notification bell (reusing `tasks.Notification`, which has a generic `link` field for exactly this kind of cross-app use). The aggregated Damage Reports list itself stays manager-only; a reporter who isn't a manager gets redirected somewhere they *can* see after filing (their item's page, or the inventory list) instead of hitting a 403 on the manager-only list.
- **Redesigned inventory toolbar**: "File Damage Report" is a prominent button visible to any non-Guest (matches who's allowed to file one). "+ Add Inventory" (start a new audit sheet) is prominent for managers. Everything else — Add Item, Scan QR, Inventory Sheets list, Damage Reports list, Manage Categories, History — lives behind a ⋮ overflow menu for managers only, keeping the page decluttered.
- **Immutable history log** (`inventory.InventoryHistory`) — every add/checkout/checkin/status-change/event-assignment/audit/damage-report action is permanently logged with who and when. Genuinely immutable: no edit/delete views exist anywhere, and the Django admin panel explicitly blocks both for this model, even for superusers.
- Item deletion is blocked once an item has any real activity history (only a freshly-added, never-used item can be hard deleted) — protects the historical record; damaged/lost equipment should be marked as such instead of deleted.
- Access control tested thoroughly: Guests view-only everywhere and can't file damage reports; a Guest granted any inventory permission by mistake is still blocked (Guest safeguard pattern); regular Members can file damage reports but can't manage inventory, run audits, or manage categories; a real bug was caught and fixed where the audit scan-to-fill form silently failed validation (fields referenced in `initial` instead of actually being submitted) — now fixed by injecting the resolved item into the POST data before validating.

### Default admin login (dev only — change this before deploying)
- Email: `admin@threshingfloor.local`
- Password: `ThreshFloor2026!`

## ✅ Stage 6 — SOP & Search (DONE)

New `sop` app + new `sitesearch` app:
- **SOP categories are admin-managed** (same pattern as Inventory's `EquipmentCategory`), not a fixed list — Admins can add new ones from `/sop/categories/` as the department's structure evolves
- **SOP pages** hold admin-authored HTML content (headings, lists, tables, blockquotes), rendered through a scoped stylesheet so an Admin never needs to know Tailwind classes — just plain HTML tags
- **Real departmental content loaded**: the actual Layers of Truth Church Media Department SOP was seeded via a data migration (7 categories, 10 pages) — Organizational Overview, Audio Unit, Video Unit (+ pre-service checklist), Graphics Unit (+ flyer QA checklist), Projection Unit, Facilities & Power Management, and Service Timelines & QA (+ post-production QA checklist). Includes the real leadership table, signal chain diagrams, fault-response tables, and shutdown checklists verbatim from the source document.
- **Admin-edit / everyone-read** exactly per the original spec — no permission-grant extension for Members here, kept intentionally simple
- **Global search** (`/search/`, also in the topbar on every page) — searches Tasks, Events, Members, Equipment, and SOP pages simultaneously, grouped by type, available to every approved user including Guests (read-only, consistent with the rest of the app)

### Default admin login (dev only — change this before deploying)
- Email: `admin@threshingfloor.local`
- Password: `ThreshFloor2026!`

## ✅ Stage 7 — Reports & Notifications (DONE)

New `reports` app + generalized notification system + scheduled reminders:

- **Attendance tracking (added mid-stage, by request)**: `events.EventAttendance` — a "Check In" button on an event's detail page, only enabled on the day of the event while it's still Upcoming. Anyone approved (including Guests) can check themselves in.
- **7 reports, each with an on-screen view and a "Download CSV" button** (`/reports/`, Admin-only): Tasks (status breakdown + list), Attendance (per-event and per-member), Equipment Usage (checkout frequency per item), Missing Equipment (Lost items + anything marked Missing after an event), Inventory History (the full immutable log, exportable), Member Performance (tasks completed / events assigned / events attended per member), Monthly Activity (tasks completed, events held, damage reports filed — grouped by month)
- **Full cross-app notification center**: the `tasks.Notification` model gained a `category` field (Task/Event/Inventory/Damage Report/Member/SOP) and now every part of the app notifies through it — new pending registrations notify Admins, approvals/role changes notify the affected member, event assignment/edit/cancellation notifies assigned members and the coordinator, and publishing or editing an SOP page notifies every approved member (except whoever made the edit). The notifications page and topbar bell now show a category badge per entry.
- **Scheduled 24h/1h event reminders — a real scheduled trigger, not a lazy on-page-load check**, per explicit request. Uses `APScheduler` running an in-process background job every 5 minutes (`events/scheduler.py`), checking every Upcoming event with a `start_time` set and firing a one-time notification to assigned members, the coordinator, and the creator when the event crosses the 24h and 1h marks (`Event.reminder_24h_sent` / `reminder_1h_sent` prevent duplicates). Startup guarding in `events/apps.py` correctly avoids double-starting under `runserver`'s dev autoreloader, while still starting normally in production (no `manage.py runserver` involved there) — this took a real fix mid-build, since the first version of the guard would have accidentally *never* started the scheduler in production.
- Added `Event.start_time` (optional) — required for reminders to fire on a specific event; without it, an event simply has no scheduled reminders.
- Global search (Stage 6) already covers everything reports touch, so no changes needed there.

### Default admin login (dev only — change this before deploying)
- Email: `admin@threshingfloor.local`
- Password: `ThreshFloor2026!`

## ⏭️ Stage 8 — Settings & Polish (NEXT)
- WhatsApp link storage + redirect button
- Full audit log views (currently Stage 2's audit log only covers permission/role changes — expand to more actions if desired)
- Mobile responsiveness pass
- Light/dark mode toggle
- Final QA across all three roles (Admin/Member/Guest)

## Not started yet
Nothing — Stage 8 is the last one.

## Notes for future you (or another AI tool)
- Tech stack is locked: Django + Django ORM + HTMX. No React/FastAPI/Java.
- Equipment tracking is QR-based, not RFID — confirmed built this way in Stage 5.
- WhatsApp integration is link/redirect only — no in-app calling.
- Naming is final: **Threshing Floor**.
- Deliberately deferred to post-v1: offline-first sync, auto-expiring permissions (manual revoke for now), full audit log on every action (high-stakes actions only for now), PDF/Excel export (CSV first), Kanban drag-and-drop.
- Running in GitHub Codespaces: `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` in `settings.py` already include `.app.github.dev` and `localhost:8000` — if you switch environments (e.g. deploy for real), revisit those two settings.
- Template gotcha (Stage 3): chaining `|default:` filters where the fallback itself does attribute access on a possibly-`None` object throws a hard error instead of failing silently. Use `{% if %}` blocks instead.
- Sidebar active-page highlighting uses `request.resolver_match.app_name` for Tasks/Calendar/Inventory (stays highlighted across all their sub-pages), and exact `request.path` matching for single-page Accounts sections.
- Guest-safety pattern: every `can_create_X` / `can_manage_X` helper on the User model checks `if self.role == self.Role.GUEST: return False` FIRST, before checking Admin status or granted permissions — this guarantees a Guest stays fully read-only even if an Admin accidentally grants them a permission meant for Members. Follow this pattern for any new permission-gated capability.
- New external dependency Stage 5: `qrcode` + `Pillow` (Python, for generating QR images server-side) and `html5-qrcode` (JS, loaded from unpkg CDN in `templates/inventory/scan.html`, for camera-based scanning in the browser).
- New external dependency Stage 7: `APScheduler` (Python, in-process background job scheduler — no separate service/Celery/Redis needed). Runs `events.scheduler.check_event_reminders` every 5 minutes via `events/apps.py`'s `ready()`. If you ever need to disable it (e.g. running many `manage.py` management commands in a loop and don't want threads spinning up), set the env var `THRESHING_FLOOR_DISABLE_SCHEDULER=1`.
- APScheduler + Django's dev autoreloader gotcha: `runserver` spawns a watcher process and a real one; only the real one sets `RUN_MAIN=true`. The scheduler startup code in `events/apps.py` accounts for this — but the check is scoped specifically to when `runserver` is the command being run, since a production WSGI server (gunicorn etc.) never sets `RUN_MAIN` and isn't invoked via `manage.py runserver`. Getting this check backwards would silently prevent the scheduler from ever starting in production — worth remembering if this logic ever gets touched again.


