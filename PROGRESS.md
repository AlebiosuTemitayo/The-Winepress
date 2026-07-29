# The Winepress — Progress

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
- Email: `admin@thewinepress.local`
- Password: `Winepress2026!`

## ✅ Stage 6 — SOP & Search (DONE)

New `sop` app + new `sitesearch` app:
- **SOP categories are admin-managed** (same pattern as Inventory's `EquipmentCategory`), not a fixed list — Admins can add new ones from `/sop/categories/` as the department's structure evolves
- **SOP pages** hold admin-authored HTML content (headings, lists, tables, blockquotes), rendered through a scoped stylesheet so an Admin never needs to know Tailwind classes — just plain HTML tags
- **Real departmental content loaded**: the actual Layers of Truth Church Media Department SOP was seeded via a data migration (7 categories, 10 pages) — Organizational Overview, Audio Unit, Video Unit (+ pre-service checklist), Graphics Unit (+ flyer QA checklist), Projection Unit, Facilities & Power Management, and Service Timelines & QA (+ post-production QA checklist). Includes the real leadership table, signal chain diagrams, fault-response tables, and shutdown checklists verbatim from the source document.
- **Admin-edit / everyone-read** exactly per the original spec — no permission-grant extension for Members here, kept intentionally simple
- **Global search** (`/search/`, also in the topbar on every page) — searches Tasks, Events, Members, Equipment, and SOP pages simultaneously, grouped by type, available to every approved user including Guests (read-only, consistent with the rest of the app)

### Default admin login (dev only — change this before deploying)
- Email: `admin@thewinepress.local`
- Password: `Winepress2026!`

## ✅ Stage 7 — Reports & Notifications (DONE)

New `reports` app + generalized notification system + scheduled reminders:

- **Attendance tracking (added mid-stage, by request)**: `events.EventAttendance` — a "Check In" button on an event's detail page, only enabled on the day of the event while it's still Upcoming. Anyone approved (including Guests) can check themselves in.
- **7 reports, each with an on-screen view and a "Download CSV" button** (`/reports/`, Admin-only): Tasks (status breakdown + list), Attendance (per-event and per-member), Equipment Usage (checkout frequency per item), Missing Equipment (Lost items + anything marked Missing after an event), Inventory History (the full immutable log, exportable), Member Performance (tasks completed / events assigned / events attended per member), Monthly Activity (tasks completed, events held, damage reports filed — grouped by month)
- **Full cross-app notification center**: the `tasks.Notification` model gained a `category` field (Task/Event/Inventory/Damage Report/Member/SOP) and now every part of the app notifies through it — new pending registrations notify Admins, approvals/role changes notify the affected member, event assignment/edit/cancellation notifies assigned members and the coordinator, and publishing or editing an SOP page notifies every approved member (except whoever made the edit). The notifications page and topbar bell now show a category badge per entry.
- **Scheduled 24h/1h event reminders — a real scheduled trigger, not a lazy on-page-load check**, per explicit request. Uses `APScheduler` running an in-process background job every 5 minutes (`events/scheduler.py`), checking every Upcoming event with a `start_time` set and firing a one-time notification to assigned members, the coordinator, and the creator when the event crosses the 24h and 1h marks (`Event.reminder_24h_sent` / `reminder_1h_sent` prevent duplicates). Startup guarding in `events/apps.py` correctly avoids double-starting under `runserver`'s dev autoreloader, while still starting normally in production (no `manage.py runserver` involved there) — this took a real fix mid-build, since the first version of the guard would have accidentally *never* started the scheduler in production.
- Added `Event.start_time` (optional) — required for reminders to fire on a specific event; without it, an event simply has no scheduled reminders.
- Global search (Stage 6) already covers everything reports touch, so no changes needed there.

### Default admin login (dev only — change this before deploying)
- Email: `admin@thewinepress.local`
- Password: `Winepress2026!`

## ✅ Stage 8 — Settings & Polish (CODE COMPLETE — awaiting human QA pass)

- **WhatsApp integration — removed from scope entirely** (was never actually built, so nothing to strip). Do not add it.
- **Full audit log — expanded (DONE)**: `AuditLogEntry` now covers Task (deleted/cancelled), Event (created/cancelled/deleted), Inventory (item deleted, damage report filed), and SOP (page created/edited), on top of the original Stage 2 Member actions (approved/rejected/role changed/permission granted/revoked). Each action maps to a `Category` (Member/Task/Event/Inventory/SOP) via `AuditLogEntry.ACTION_CATEGORY`, and a `AuditLogEntry.log(actor, action, target_user=None, detail='')` classmethod is now the standard way any app logs an entry. `audit_log_view` supports filtering by category/actor/date range and is paginated (50/page). New migration: `accounts/migrations/0005_alter_auditlogentry_action_alter_auditlogentry_actor_and_more.py` — **run `python manage.py migrate` after pulling this in.**
  - Deliberately NOT duplicated: Inventory status changes / checkout / checkin stay in `inventory.InventoryHistory` only (Stage 5's dedicated immutable log already covers this in more detail) — the account-level audit log only logs item deletion and damage reports for inventory, to avoid two overlapping logs.
- **Light/dark mode toggle — DONE**: implemented via CSS custom properties. The `tf-*` Tailwind color tokens (`tf-black`, `tf-charcoal`, `tf-surface`, `tf-border`, `tf-gold`, `tf-gold-light`, `tf-white`, `tf-muted`) now resolve to `var(--tf-*)` instead of fixed hex values, with `:root`/`[data-theme="dark"]` and `[data-theme="light"]` blocks in `base.html` providing the two palettes. This means every existing template using `bg-tf-black`, `text-tf-white`, etc. automatically supports both themes — **no other templates needed editing**. Toggle button (sun/moon icon) lives in the topbar; `tfToggleTheme()` in `base.html` flips `data-theme` on `<html>` and persists to `localStorage['tf-theme']`. An inline script in `<head>` applies the saved theme before first paint (no flash of wrong theme).
- **Mobile responsiveness pass — DONE**: sidebar (`templates/partials/sidebar.html`) is now a fixed off-canvas drawer below the `md` breakpoint (slides in via `tfToggleSidebar()`, backdrop click-to-close) and static on desktop as before. Topbar gets a hamburger button on mobile, the "Welcome back" line hides on very narrow screens, and search placeholder text shortens. Main content padding shrinks slightly on mobile (`p-4` vs `p-6`).
- **Final QA across roles — checklist below; run through it after pulling this in.**
- **Rename Threshing Floor → The Winepress — DONE.** Full text pass across every `.py`, `.html`, `.md`, `.txt` file: page titles, sidebar header, `DEFAULT_FROM_EMAIL`, comments/docstrings, this file, README. Dev admin email changed `admin@threshingfloor.local` → `admin@thewinepress.local`, dev password changed to `Winepress2026!`. **NOT renamed:** the Python package folder `threshing_floor/` (settings module, `manage.py`, `wsgi.py`, `asgi.py`) — left as-is since it's an internal technical name, not user-facing, and renaming it is a separate, riskier operation touching import paths. **Also not renamed:** the GitHub repo itself — being done manually.

## Stage 8 Final QA Checklist
Run through as each role (create/use a test account for each if you don't have one handy — Admin, Member, Guest):

**Admin**
- [ ] Audit log page loads, filters by category/actor/date work, pagination works past 50 entries
- [ ] Deleting a task shows up in the audit log
- [ ] Cancelling a task shows up in the audit log
- [ ] Creating, cancelling, and deleting an event all show up in the audit log
- [ ] Deleting an inventory item shows up in the audit log
- [ ] Filing a damage report shows up in the audit log (test as a Member too, not just Admin)
- [ ] Creating and editing an SOP page shows up in the audit log
- [ ] Light/dark toggle works and persists after refresh/logout-login
- [ ] Sidebar collapses to a hamburger drawer on a narrow browser window or real phone

**Member**
- [ ] Can still do everything they could before (task/event CRUD within their permissions, comments, attachments, inventory checkout/checkin if granted, damage reports)
- [ ] Cannot see the Audit Log link in the sidebar (Admin-only)
- [ ] Filing a damage report redirects correctly (not a 403)
- [ ] Light/dark toggle and mobile drawer work the same as Admin

**Guest**
- [ ] Still fully read-only everywhere (no create/edit/delete buttons visible, and hitting a create/edit URL directly still 403s)
- [ ] Cannot file a damage report
- [ ] Search, SOP, calendar viewing all still work
- [ ] Light/dark toggle and mobile drawer work the same as everyone else

**Cross-cutting**
- [ ] `python manage.py migrate` runs clean with no errors after pulling this in
- [ ] No leftover "Threshing Floor" text anywhere in the UI (spot check dashboard, a task, an event, an SOP page, login screen)
- [ ] Existing notification bell / unread count still works (untouched by this stage, but worth a quick look since AuditLogEntry and Notification are separate systems)

## ✅ Post-v1 Additions (Stage 8+): 4 of 5 previously-deferred items now built

These were originally scoped out of v1 (see "Deliberately deferred to post-v1" note below), then built by explicit request after Stage 8 wrapped:

1. **Auto-expiring permissions (DONE)** — `accounts.Permission` gained `expires_at` (optional). All `User.can_*` permission checks now use `Permission.objects.unexpired()`, so an expired-but-still-`active=True` grant is treated as inactive immediately. A new background job (`accounts/scheduler.py`, `expire_permissions()`, same APScheduler pattern as event reminders, runs every 5 min via `accounts/apps.py`) actually flips `active=False` on expired grants and logs a `PERMISSION_EXPIRED` audit entry with `actor=None` (system action). The grant form (`/accounts/members/<id>/permissions/`) has a new optional "Expires" datetime field — leave blank for a permission that never expires, same as before.

2. **Full audit log on (nearly) every action (DONE)** — `AuditLogEntry.Action` expanded again to also cover: Task created/edited, Event edited, Inventory item created/edited (separate from status-changed), inventory checked-out/checked-in, SOP page deleted, SOP category created/deleted. Combined with what Stage 8 already logged (deletions, cancellations, damage reports, member actions), this is now genuinely comprehensive — the only things still *not* logged are low-stakes stuff like comments and attachments. `AuditLogEntry.log(...)` classmethod remains the standard call site.

3. **PDF/Excel export for all 7 Reports (DONE)** — new dependencies `openpyxl` (xlsx) and `reportlab` (pdf), added to `requirements.txt`. Two new shared helpers in `reports/views.py`: `_xlsx_response()` (styled header row, auto column widths) and `_pdf_response()` (landscape table, gold header matching the app's theme, via ReportLab's Platypus). Every report view now branches on `?export=csv|xlsx|pdf` from the same already-computed `header`/`rows`, so there's one source of truth per report — no drift between formats. All 7 report templates got their single "Download CSV" button replaced with a CSV/Excel/PDF button group. **Functionally tested** with Django's test client across all 7 reports × 3 formats (21 combinations) — all return 200 with the correct content-type.

4. **Kanban drag-and-drop (DONE)** — `templates/tasks/task_kanban.html` rewritten with native HTML5 drag-and-drop (no external library — kept it dependency-free). Cards are `draggable` only for the assignee or an Admin (same permission rule as the existing "advance status" button). New endpoint `tasks:task_move` (`task_move_view`, AJAX POST, returns JSON) sets a task's status directly to whichever column it's dropped on — unlike the older "advance" endpoint, this isn't limited to the next sequential status. Optimistic UI: the card moves immediately on drop and reverts with an alert if the server call fails (permission changed mid-session, network error, etc). Task creator gets notified on status change via drag, same as other status-change paths.

**Still deferred: offline-first sync.** This one was intentionally held back — real service-worker + local-storage + conflict-resolution work, meaningfully riskier than the four above, and the user asked for it to be a separate follow-up build rather than bundled in. Not started.

## Offline Viewing (NEW — "Option A" scope, read-only)
Deliberately scoped down from full offline sync per explicit decision: **view-only**, no offline creating/editing/queuing. Rationale: real read-write offline sync (conflict resolution, change queuing) was judged too risky to build reliably; this covers the realistic use case (checking tasks/schedule at a venue with bad WiFi) with much lower risk.
- `static/sw.js` — a Service Worker using a network-first strategy: always tries the real network first (so online users always see fresh data), and only falls back to a cached copy of that exact page if the network request fails. Every successful same-origin GET is cached as you browse — no explicit precaching list to maintain, pages become available offline just by visiting them once online.
- **Deliberately excluded from caching**: POST/PUT/DELETE requests (never intercepted — all writes always go straight to the network, exactly as before) and specific AJAX endpoints (`/assistant/ask/`, Kanban `/move/`) which should fail normally offline rather than silently serving stale data.
- Served from `/sw.js` (site root), not `/static/sw.js` — via a dedicated view in `winepress/views.py` — because a Service Worker's scope defaults to the folder it's served from, and root scope is required for it to intercept full-site page navigation.
- `/offline/` — a themed fallback page shown only if a page fails to load with no network AND no cached copy exists (e.g. a page never visited before going offline). This is the one page precached at Service Worker install time, so it's always available. Uses a shared partial (`partials/offline_body.html`) included from both of `base.html`'s auth/anonymous content blocks — a real bug was caught here where the page rendered blank for logged-out users because the two blocks are separate in `base.html`, fixed by rendering the same body into both.
- A small gold banner appears at the top of every page when the browser goes offline (via the `online`/`offline` JS events), and disappears when reconnected.
- **Known limitation**: the offline page itself depends on Tailwind/Google Fonts/htmx from CDN — if someone's very first-ever visit to the app happens while offline, those external resources won't be cached yet and the offline page may render unstyled (still functional, just plain). Not fixed — considered acceptable for this scope; would require self-hosting those assets to fully solve.

## Not started yet
Nothing — all 5 originally-deferred post-v1 items are now built.

## AI Assistant (NEW — added post-v1)
New `assistant` app — an in-app AI chat, available both as a floating widget (every page, bottom-right) and a dedicated page (`/assistant/`, "Ask AI" in the sidebar).
- **Provider: Groq** (not Anthropic — cost reasons), model `llama-3.3-70b-versatile`, called via plain `requests` against Groq's OpenAI-compatible endpoint. Requires `GROQ_API_KEY` set as an environment variable — the app fails gracefully with a clear message if it's missing, it does not crash.
- **Security model**: the assistant is a **data-scoping boundary, not a prompt instruction**. `assistant/context.py` builds a text summary of Tasks/Events/Inventory/SOP (visible to every approved account, matching the app's existing unrestricted read views) and, only if `user.is_admin_role`, also includes recent Audit Log entries and the pending-approvals count. Non-admins are never handed that data in the first place — there's no "don't tell them" instruction to work around, because it's simply not in the context sent to the LLM for their account.
- Chat history is client-side only (not persisted server-side), capped at the last 6 turns per request to bound token usage.
- **Not yet tested live** — Claude's sandbox can't reach `api.groq.com` (network allowlist), so this was verified for correctness (page loads, endpoint reached, context built correctly, Django-side error handling) but the actual Groq response has to be confirmed once running in the real Codespace, which does have internet access.

## The Winepress Redesign (NEW — in progress, based on Stitch mockups)
Full visual redesign was requested. Approach: since almost every template already used `tf-*` Tailwind color classes mapped to CSS variables, most of the visual system could be changed globally via `base.html` rather than editing every template individually.
- **Full rename completed properly this time**, including the internal Django package (`threshing_floor/` → `winepress/`), `manage.py`, `settings.py`, `wsgi.py`, `asgi.py`, and the scheduler env var (`THRESHING_FLOOR_DISABLE_SCHEDULER` → `WINEPRESS_DISABLE_SCHEDULER` — **if you had this set anywhere outside the code, e.g. Codespace secrets, update it there too**).
- **Theme**: went through two iterations — first a sharp-cornered burgundy palette matching Stitch's mockups exactly, then reverted per feedback to **gold accent + soft rounded corners** (current state). Colors and border-radius are both controlled centrally in `base.html`'s Tailwind config + CSS variables.
- **Rebuilt by hand**: sidebar (full real nav incl. Admin section + new Ask AI link), topbar (dropped the old dark/light toggle since the new design is a single light theme), dashboard (was static and stale — now pulls real data: task counts, upcoming events, recent activity from the Audit Log, admin-only pending-approvals count).
- **Not yet redesigned** (still on the older structural markup, though inherits new colors via the variable cascade): Tasks list/Kanban/detail, Calendar, Inventory, all forms, SOP, Reports, Member Directory, Audit Log page itself. These need individual template work, not just a global palette swap, since their internal layout still reflects the old design.

## Notes for future you (or another AI tool)
- Tech stack is locked: Django + Django ORM + HTMX. No React/FastAPI/Java.
- Equipment tracking is QR-based, not RFID — confirmed built this way in Stage 5.
- WhatsApp integration is link/redirect only — no in-app calling.
- Naming is final: **The Winepress**.
- Originally deferred to post-v1, now built (see "Post-v1 Additions" section above): auto-expiring permissions, full audit log on every action, PDF/Excel export, Kanban drag-and-drop. Still deferred: offline-first sync.
- Running in GitHub Codespaces: `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` in `settings.py` already include `.app.github.dev` and `localhost:8000` — if you switch environments (e.g. deploy for real), revisit those two settings.
- Template gotcha (Stage 3): chaining `|default:` filters where the fallback itself does attribute access on a possibly-`None` object throws a hard error instead of failing silently. Use `{% if %}` blocks instead.
- Sidebar active-page highlighting uses `request.resolver_match.app_name` for Tasks/Calendar/Inventory (stays highlighted across all their sub-pages), and exact `request.path` matching for single-page Accounts sections.
- Guest-safety pattern: every `can_create_X` / `can_manage_X` helper on the User model checks `if self.role == self.Role.GUEST: return False` FIRST, before checking Admin status or granted permissions — this guarantees a Guest stays fully read-only even if an Admin accidentally grants them a permission meant for Members. Follow this pattern for any new permission-gated capability.
- New external dependency Stage 5: `qrcode` + `Pillow` (Python, for generating QR images server-side) and `html5-qrcode` (JS, loaded from unpkg CDN in `templates/inventory/scan.html`, for camera-based scanning in the browser).
- New external dependency Stage 7: `APScheduler` (Python, in-process background job scheduler — no separate service/Celery/Redis needed). Runs `events.scheduler.check_event_reminders` every 5 minutes via `events/apps.py`'s `ready()`. If you ever need to disable it (e.g. running many `manage.py` management commands in a loop and don't want threads spinning up), set the env var `WINEPRESS_DISABLE_SCHEDULER=1`.
- APScheduler + Django's dev autoreloader gotcha: `runserver` spawns a watcher process and a real one; only the real one sets `RUN_MAIN=true`. The scheduler startup code in `events/apps.py` accounts for this — but the check is scoped specifically to when `runserver` is the command being run, since a production WSGI server (gunicorn etc.) never sets `RUN_MAIN` and isn't invoked via `manage.py runserver`. Getting this check backwards would silently prevent the scheduler from ever starting in production — worth remembering if this logic ever gets touched again.


