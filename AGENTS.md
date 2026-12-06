# AGENTS.md

Working notes for anyone (human or agent) continuing this redesign on another
machine, with no chat history. Read this file first, then
[`static/css/winepress.css`](static/css/winepress.css) — that file is the design
system, and this file is the record of how we got to it.

---

## 1. What this project is

**The Winepress** is a Django app for the media/production team of a church. One
place for call times, crew, gear, procedures and the paperwork around a Sunday
service. It ships as a PWA and is also wrapped with Capacitor for Android.

Python and templates only — no SPA, no build step. Tailwind arrives from the CDN
(`cdn.tailwindcss.com`) and htmx from unpkg.

```
winepress/      settings, urls, middleware
accounts/       users, profiles, roles, permissions, audit log, dashboard view
events/         services, assignments, calendar
tasks/          task board, comments, notifications, web push
inventory/      gear register, scans, audits, damage reports
sop/            procedures
reports/        read-only reports
sitesearch/     search
assistant/      in-app assistant panel
templates/      65 templates
static/         css/winepress.css, js/tf-ui.js, img/press/*.jpg
```

## 2. Running it

Windows. **`python` is not on PATH** — always use the venv binary.
PowerShell does not accept `&&`; use `;`.

```powershell
# one-time
winget install Python.Python.3.12      # if Python is missing entirely
python -m venv .venv                   # or the full path to python.exe
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate

# every session
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py runserver      # http://127.0.0.1:8000
```

Node lives at `C:\Program Files\nodejs\node.exe` if a script needs it.

A `.env` at the repo root drives email and push (see `winepress/settings.py`).
Without it, mail falls back to the console backend — password-reset mails are
printed to the runserver console instead of sent.

**The app scrolls inside `<main>`, not the document.** Any scroll-linked
behaviour must listen on `<main>` (or in the capture phase), never on `window`
alone. This bit us once already.

## 3. The design brief currently in force

The user asked for a complete redesign — *"names, words, weird wordings and
infact everything"* — using the [unslop](https://github.com/heydamir/unslop)
rules for removing AI slop, with real photography and images that move as you
scroll. Reference points they named: linear.app, raycast.com, dub.co,
react-demo.tailadmin.com.

### The five lines we settled on

- **Product** — the operations app for a church media team: services, crew, gear,
  procedures.
- **Character** — rehearsed, exact, faintly technical.
- **World** — the production booth and the loading bay: a dark room, lit screens,
  faders, gaffer tape, stencilled cases, a rundown with a timecode column.
- **Moments** — the event page (photo + rundown); the gear register reading like
  the tag on a case.
- **Signature** — mono timecode and `T−` countdowns; hairline-framed photographic
  plates with a mono slug.

Type: **IBM Plex Sans** (UI) + **IBM Plex Mono** (timecode, slugs, figures).
Accent: **tally red `#f2554a`**, meaning only *live / now*. Primary button is
**bone `#e9e5dd`** on ink with dark text.

### The unslop rules we are held to

Non-negotiable and easy to violate:

- **One bright element per screen**; everything else is quiet chrome.
- **No hue gradients, no gradient text, no glows, no coloured shadows, no radial
  washes, no neon borders.** A gradient is allowed only as a small tone shift
  inside *one* neutral.
- **Borders are hairlines at 6–10% opacity.** On dark, depth comes from surface
  steps and hairlines — not shadows.
- **One accent, used rarely.**
- 4px spacing grid. Nav rows 32–36px tall with 2–4px gaps.
- **Sentence case everywhere.** No uppercase tracked labels, no 10px bold
  eyebrows with `letter-spacing: .18em`.
- **Weights 400–600 only.** No 700–900 headings.
- No negative letter-spacing on small text. No italic for emphasis.
  `tabular-nums` wherever figures line up.
- Nested radii add up: controls 8–10, cards 12–16, panels 14–20. **Not everything
  is a pill.**
- No emoji in the interface. One icon set, one size (16–18px), 1.5 stroke.
- No exclamation marks, no greeting headlines, no trailing full stops on short
  strings.
- Motion: no looping decoration, no parallax for its own sake, no
  `transition-all`, no bouncy springs, no `hover:scale`. Keep motion that
  *explains* something. One easing curve (`--ease`).
- **Do not rename the product.**
- **Do not replace removed decoration with new decoration, and do not swap one
  trend for another** — no glass, grain, noise, neon or bento grids.
- Template check: *if you swapped "Winepress" for another product's name, would
  this screen still fit?*

### Copy voice

Write like a call sheet, not like a SaaS landing page. Nouns over adjectives.
`Rundown`, `Pipeline`, `Coverage`, `Crew`, `Output`, `Gear`, `Procedures`.
Say *"Nothing scheduled"*, not *"You're all caught up!"*. No *"Live studio
overview"* badges unless something is genuinely live right now.

## 4. Design system

Everything reusable lives in **`static/css/winepress.css`** (10 numbered
sections: tokens → base → surfaces → controls → data → photography → chrome →
auth → motion/a11y → layout). Templates should never carry a `<style>` block for
shared furniture.

### Tokens — read this before touching colour

```css
--tf-gold        /* NOT gold. The bone/paper PRIMARY tone (#e9e5dd on Ink). */
--tf-gold-light  /* its hover/brighter step */
--tf-tally       /* the actual accent. Red. Live only. */
--tf-white       /* primary text */   --tf-muted /* secondary text */
--tf-border      /* hairline, 8.5% white */  --tf-line /* stronger hairline, 16% */
--tf-charcoal    /* card fill */     --tf-elevated /* raised fill */
--tf-surface     /* faint wash, 3.8% white */
--tf-btn-text    /* text colour that sits ON --tf-gold */
--font-ui --font-mono --ease --t-fast --t-mid --t-slow
--r-control 8px  --r-card 12px  --r-panel 16px  --r-sheet 20px  --measure 78rem
```

`--tf-gold` is used ~285 times across the old templates. Rather than rename every
class, it was **repurposed as the primary bone tone**. So `bg-tf-gold` +
`text-[var(--tf-btn-text)]` is the correct off-white-on-ink button. Any new
colour work must go through `--tf-tally`, `--tf-green`, `--tf-amber`, `--tf-red`
or the `--ink-*` ramp.

`--tf-line` existed as a reference in old markup but was never defined anywhere;
it is defined now. Do not remove it.

### The seven themes

Keys are validated server-side against `MemberProfile.Theme.choices`, so **the
keys must not change**. Only the labels are new.

| key | label | feel |
|---|---|---|
| `midnight` | Ink | default, cool near-black |
| `golden` | Bone | warm light |
| `paper` | Paper | flat light |
| `dawn` | Overcast | soft light |
| `emerald` | Field | deep green-black |
| `royal` | Dusk | indigo-black |
| `sunset` | Ember | warm dark |

Each theme is one token block in section 1 of the stylesheet. Theme is applied
as `data-theme` on `<html>`, set pre-paint from `localStorage['tf-theme']` and
persisted by POSTing to `accounts:set_theme`.

`golden` was the field default long before the redesign, when it meant a
gold-on-black palette. Once the key was re-pointed at Bone (a light theme) that
default became a trap: every account opened the app light. `base.html` hid it by
rendering `golden` as `midnight`, which in turn made Bone unreachable on a first
visit — the profile said one thing and the page drew another. Migration
`accounts/0013` fixes the cause: it rewrites `golden` rows to `midnight` and
moves the field default to `midnight`. The override is deleted, so **the stored
theme is now the rendered theme** and all seven keys genuinely render. Verified
by rendering `/` with each value: the `<html>` tag echoed back `midnight`,
`golden`, `paper` and `dawn` respectively.

### Class inventory

Use these instead of inventing new ones.

| class | what it is |
|---|---|
| `.tf-content` | the page measure. **Already applied by base.html** — do not wrap again. |
| `.tf-page-head` / `.tf-page-actions` | title row + the one action |
| `.tf-slab` + `.tf-slab-body` | full-bleed photograph with the page title on its calm part |
| `.tf-plate` | a frame whose `<img>` slides ~9% as you scroll (needs `--plate-y`, set by `tf-ui.js`) |
| `.tf-plate-band` | 240px-wide photographic band with a `.tf-frame-caption` slug |
| `.tf-statrow` + `.tf-stat` (`.label` `.figure` `.change`) | a row of figures separated by hairlines. No cards, no icons. |
| `.tf-sheet` | a page section: 13px muted `<h2>` then body. No nested cards. |
| `.tf-rundown` | call-sheet list rows: `.when` (mono), `.what` (`<strong>` + `<span>`), optional third column |
| `.tf-kv` | label/value rows |
| `.tf-tabs` | quiet tabs |
| `.tf-badge-live` / `.tf-state` (`-live -ok -warn -idle`) | the only places colour carries meaning |
| `.tf-btn-primary` `.tf-btn-ghost` | 34px, radius 8 |
| `.tf-card` `.tf-pill*` `.tf-chip` `.tf-table` `.tf-prose` | carried over, restyled flat |
| `.tf-reveal` | 40ms staggered fade-up on scroll (IntersectionObserver) |
| `.tf-seq` + `.tf-seq-stage/-frame/-tick` | pinned scroll stage; frames hand over via `.is-on` |

Dead decoration from the previous layer is disabled rather than deleted, so
leftover markup cannot reintroduce glow or grain:
`.tf-aurora, .tf-noise, .tf-watermark, #tf-fluid, #tf-cursor-glow { display:none }`.

### Photography

Real photographs, downloaded through Unsplash's public `napi` endpoint and stored
locally in `static/img/press/`. **Do not use generated images** — the user
rejected them ("the generated ones feel weird").

| file | subject | source |
|---|---|---|
| `room-console.jpg` | console at the back of a theatre, musicians lit on stage | Kwami Fattah Al Sissi, Unsplash |
| `camera-crew.jpg` | camera monitor showing a running timecode | Jesus Loves Austin, Unsplash |
| `faders.jpg` | hand on console faders | Manuel Luikenga, Unsplash |
| `lighting.jpg` | lighting desk with named fixtures | Jametlene Reskp, Unsplash |
| `screens.jpg` | service from the camera operator's POV | Brad (@minimdesignco), Unsplash |
| `operator.jpg` | operator on a tripod in stage light | Jakob Owens, Unsplash |
| `sanctuary.jpg` | modern church interior | Els Lavina, Unsplash |

To add more, fetch metadata from `https://unsplash.com/napi/photos/{id}`, then
download `urls.raw` with `?w=2000&q=82&fm=jpg&fit=max`. Keep files under ~600KB
and credit the photographer in this table.

Photographs are pulled toward the room's palette with
`filter: saturate(.82) contrast(1.02)` on `.tf-slab > img` and
`.tf-plate-band > img`, so a vivid blue console shot cannot introduce a hue the
interface does not use. Keep that rule when adding photographs anywhere else.

`templates/base.html` uses `screens.jpg` for the signed-out split screen via
`--auth-photo`.

## 5. Status

### Done and verified in a browser

| file | state |
|---|---|
| `static/css/winepress.css` | new, ~1,330 lines. The whole system. |
| `static/js/tf-ui.js` | new, ~160 lines. reveals, plates, sequences, `/` search. |
| `templates/base.html` | rewritten 1,698 → 559 lines. All blocks, includes, ids, forms, csrf and JS functions preserved. |
| `templates/partials/sidebar.html` | rewritten. 264px, 32px rows, production vocabulary. |
| `templates/partials/topbar.html` | rewritten. 56px, mono date, quiet icon buttons. |
| `templates/partials/theme_picker.html` | rewritten. 7 renamed themes, unchanged keys. |
| `templates/partials/messages.html` | rewritten. Hairline notice with a 2px semantic left edge. |
| `templates/accounts/login.html` | rewritten. |
| `templates/accounts/dashboard.html` | rewritten. Photo slab, figures strip, rundown, crew, output chart, photo band, coverage, activity. |
| `templates/events/event_detail.html` | rewritten. Photo slab, 3-up figures, cue sheet + crew on the left, details/gear/attendance/manage on the right. |
| `templates/events/event_list.html` | rewritten. Three sections — On now / Ahead / Past — all `.tf-rundown`. No photo: the detail page carries it. |
| `templates/tasks/task_list.html` | rewritten. Quiet `.tf-tabs` filters, one rundown, priority only when high or urgent. |
| `templates/tasks/task_detail.html` | rewritten as a work order: typographic header, lead paragraph, attachments + thread on the left, details/manage on the right. |
| `templates/tasks/task_kanban.html` | rewritten. Four equal columns on `.tf-board`, cards as surface steps. The drag-and-drop `<script>` is byte-identical. |
| `templates/inventory/inventory_list.html` | rewritten. Ledger rundown with a Code / Item / Status head row, statuses as `.tf-tabs`, categories as a quiet `·` line. |
| `templates/inventory/inventory_detail.html` | rewritten. Header owns the primary action, history ledger left, QR tag + details right, manage only when the item is out. |
| `templates/accounts/directory.html` | rewritten as the crew register: page head, one photo band, Access / Person / Joined ledger. |
| `templates/accounts/profile_edit.html` | rewritten as a personnel file: avatar + name in the page head, four-figure strip, narrative on the left, `.tf-kv` record and emergency contact on the right. Edit mode is five `.tf-sheet` sections in one form. `wpToggleProfileEdit`, the three ids and the error-reopen script are unchanged. |
| `templates/sop/sop_home.html` | rewritten as a document index: page head, one lead paragraph, then one `.tf-sheet` per category with a two-column `.tf-rundown.is-index` (title leads, date trails, right-aligned). |
| `templates/reports/dashboard.html` | rewritten as a filing index: three groups (Work / Gear / People) of `.tf-rundown.is-stack` rows, each a report name over one line of what it holds. |

Rules the list pages settled:

- **One list shape, everywhere.** `.tf-rundown` is the only list on the site.
  Date column is `6.6rem`. The sub-line is targeted with a **child** selector
  (`.tf-rundown .what > span`) so a row can put its own inline spans inside it.
- **Never repeat a status word.** The section heading already says "Ahead" or
  "Past"; the row only names a state when it is surprising (Cancelled, Overdue).
- **Tally red means live, and nothing else.** In progress is `tf-state-now`
  (off-white) — it is not a hue, it is a switch being on. Green / amber stay
  functional (completed / waiting); nothing else gets a colour of its own.
- **Photography is a hierarchy signal.** The dashboard, the schedule and a
  service detail carry a photo slab. A task, a form and a list do not — that is
  what stops every page looking like the same poster.
- **`.tf-kv` closes on both ends.** Top and bottom hairlines, so a definition
  block sits on the page like a table instead of trailing off.
- **Destructive actions are text links, not peer buttons.** A full-width ghost
  "Delete" beside a full-width "Cancel" reads as two placeholders.
- **A drop zone that stops under the last card is a lie.** `.tf-board-col` is a
  flex column and `.tf-column-dropzone` is `flex: 1 1 auto`, so the empty half
  of a sparse column still accepts a drop.
- **Nothing is printed over a photograph.** No caption chips, no mono slugs, no
  labels on the image. The `alt` attribute describes it for screen readers; the
  picture is allowed to be just a picture. (`.tf-frame-caption` is deleted.)
- **A row that does not go anywhere does not lift.** Only `.tf-rundown > a`
  takes a hover surface; a `div` row is a record of something that happened,
  not a control, so it stays flat under the pointer.
- **Widgets are normalised from the stylesheet, never from Python.** The
  `TEXT_INPUT_CLASSES` string in each `forms.py` carries `rounded-xl` (a card
  radius) and `py-2`, which made selects 3px taller than the input beside them.
  A `.tf-content input[type="…"], .tf-content select, .tf-content textarea`
  block in section 4 uses attribute selectors to out-specify those utilities, so
  every field on every form is an 8px / 36px / 13px control.
- **A group heading is the name and nothing else.** `.tf-sheet > h2` spreads
  its children to opposite ends, which on an 1,100px sheet left a section name
  and its "3 pages" a thousand pixels apart. `.is-group` sets
  `justify-content: flex-start` and lifts the name to `--tf-white`. The tally was
  then dropped entirely: repeating "N pages" down a long index is furniture, and
  glued to the name it made the heading look like a row.
- **`.tf-rundown.is-index` is the two-column shape** for a list whose first
  column is the title rather than a date: `minmax(0,1fr) 11rem`, and the
  trailing cell is `justify-self: end` so every date closes on the same edge.
- **`.tf-rundown.is-stack` is the one-column shape** for a list of destinations
  with no code and no date (the reports index): title over one line of
  description, `minmax(0,1fr)`.

Verified: HTTP 200, `manage.py check` clean, both IBM Plex faces load, hero
photo visible under its scrim, four figures in one row on hairlines, theme
switching works, no horizontal overflow at 1151×949, and the plate parallax
reacts to scrolling (`--plate-y` on the two `.tf-plate` elements went
`-10.5/21.6` → `-21.8/14.5` → `-28.8/7.0` as `main.scrollTop` went 0 → 250 →
456).

### The three light themes, measured

The redesign leaned on 8% hairlines, which is a dark-room assumption, so the
light palettes were the likeliest thing to be quietly wrong — and none of them
had ever been rendered. The audit renders a page once and rewrites
data-theme in the HTML, then reads computed styles inside a same-origin iframe.
Do it that way rather than by editing a profile: no database write, no cleanup.

| theme | canvas | muted text on it | worst ratio |
|---|---|---|---|
| Bone (`golden`) | `rgb(247,245,240)` | `rgb(111,107,98)` | 4.87:1 |
| Paper (`paper`) | `rgb(255,255,255)` | `rgb(99,102,107)` | 5.76:1 |
| Overcast (`dawn`) | `rgb(242,244,246)` | `rgb(106,114,122)` | 4.43:1 |

Nothing falls under 3:1 and the 11px mono figures clear AA. Hairlines keep 13%
alpha on light and composite to about 1.3:1, which is the normal weight for a
light surface (Tailwind's `gray-200` is the same); they read as borders without
turning the page into a wireframe. **Do not darken them further** — a light
theme still gets its depth from surface steps, not from heavier lines.

Two things that look like bugs and are not. `hover:text-tf-white` is safe:
`--tf-white` is the *primary text* token, so on light themes it is `#171613`,
not white. And an inventory row with no category shows a lone em dash, which is
`InventoryItem.category_names` returning its own empty marker (`or '—'`), not a
stray placeholder.

A third that was a real bug: seeding the audit with status `in_use` printed it
raw, because `InventoryItem.Status` has no such member — the real value is
`checked_out`. When a status renders as an underscore instead of a label, the
seed data is wrong, not `get_status_display`.

### The unmeasured pages, at 390px

Twenty-four pages that had only ever been proven to *load* — all of sop, all
seven reports, all three calendars, every admin page, search, the assistant —
were then measured inside 390x844 iframes. Three needed work, and they share one
lesson: **truncation is invisible to an overflow check.** Nothing overflowed, so
nothing was reported, while the text quietly lost its middle.

- **Report tables.** A five-column table grew to 428px inside a 358px sheet and
  put the last column off the screen, reachable only by scrolling `<main>`. Its
  headers were also clipped mid-word, because `.tf-table .num` (two classes) sets
  `white-space: nowrap` and out-specifies a bare `thead th`. Fixed in section 4:
  at <=767px the labels wrap and the padding comes in, so a table meets its sheet
  edge. Scrolling a table sideways is the fallback, never the plan.
- **Ledgers.** `.is-ledger` is `6.6rem | 1fr | 7.5rem`; inside 358px that leaves
  the middle column **104px**, narrower than one audit description, so every
  entry truncated with no overflow to catch it. At <=767px the code column now
  spans both lines and the title takes the rest (238px), with the status beneath:
  code down the left, contents on the right, like a case tag. Title and sub-line
  both wrap rather than ellipsise, and the column-label row is hidden because it
  no longer sits over its columns.
- **Calendar.** A month cell has ~33px of usable width, so time-plus-title came
  out as `__SW…`. At <=767px each event becomes a 6px tally mark in `--tf-muted`
  (4.6:1, and 6px because it is also the tap target — a 3px target is not one).
  The name survives as a `title` attribute and the text stays in the DOM clipped,
  so a screen reader still hears it; the day view carries the names.

Two harness notes, each of which cost a wasted round. **Give every run a new
output directory** — an iframe `src` is cached like any other URL, and replaying
the same path served the *previous* run's HTML; the reviewer ended up quoting a
CSS rule that had already been deleted. And **measure after
`document.fonts.ready`** — the first pass called the five-column report a pass
because it measured before IBM Plex replaced the fallback and widened the nowrap
headers.

That last one generalises: a harness that reports `ok` is evidence about the
harness until you have watched it fail.

### The rest of the sweep — 65 of 65 templates

The first block above is the pages worth describing one by one. Everything
else has also been rewritten, and is listed here by group rather than by file:

| group | what changed |
|---|---|
| Calendars — month, week, day | `.tf-cal` grid, mono date rail, `.tf-sheet` day lists. No gradients, no glow. |
| Forms — every `*_form.html`, `register.html`, `pending_review.html`, all five `password_reset_*.html` | one `.tf-form` / `.tf-field` / `.tf-form-row` / `.tf-checkgroup` / `.tf-form-actions` shape. Widget classes still come from Python, normalised by the element-selector block in section 4. |
| Inventory — scan, audit scan, audit list, audit detail, damage report form + list, categories, history | ledger rows and `.tf-kv` records. The QR scan screen keeps its camera ids and JS verbatim. |
| SOP — home, category list, page detail, form | document index; the body is `.tf-prose` and the old 22-line `<style>` block is gone. |
| Reports — dashboard + all 8 report pages | filing index, then one `.tf-table` per report with a `.tf-statrow` summary strip. Exports untouched. |
| Tasks — list, detail, kanban, notifications | see the table above. `notifications.html` is a two-column log, not an inbox. |
| Accounts — directory, profile, member management, permissions, audit log, confirm delete | registers and ledgers; audit log is `.is-ledger` with a fixed actor column. |
| Assistant, site search, offline body, four `*_confirm_delete.html` | panel, results list, offline card, three-line confirm pages. |

A grep for every old-layer marker (`bg-gradient-to`, `bg-clip-text`,
`shadow-[`, `tracking-widest`, `uppercase`, `tf3d-wrap`, `font-bold`,
`tf-pill-*`, `hover:text-tf-gold`) now returns **one** hit, and it is
`font-display: block` inside a `@font-face` in `base.html`. There is no
`<style>` block left in any page template.

### What to do if you add or rewrite a template

1. Read it whole. Inventory every `{% url %}`, `{% csrf_token %}`, `<form>`,
   `name=` attribute and context variable. **They must all survive verbatim.**
2. Delete: `.tf3d-wrap` parallax icons, `bg-gradient-to-*`, `bg-clip-text`,
   `text-[10px] uppercase tracking-[0.18em] font-bold` labels, `shadow-[...]`,
   `hover:border-tf-gold/50`, `filter="url(#glow-*)"`, amber/sky/violet/emerald
   icon tiles, gradient avatars, `tf-pill-amber` "Live" badges.
3. Rebuild with `.tf-page-head` → `.tf-sheet` → `.tf-rundown` / `.tf-kv` /
   `.tf-stat`. One photograph where the page benefits from one.
4. Rewrite the copy in the call-sheet voice.
5. Verify: render it (see §7), screenshot it, check console.

## 6. Known issues / open items

- The only console message on a page is `An unknown error occurred when fetching
  the script` — that is the service worker failing to register on a `file://`
  snapshot. It does not happen over http. Ignore it in snapshot runs.
- Plate parallax is verified. Remember `paintPlates()` sets `--plate-y` on the
  `.tf-plate` **parent**, never on the `<img>`. Two early browser checks reported
  it "static" because they read the variable off the `<img>` and because Chrome
  served a cached `file://` document holding `tf-ui.js?v=1`.
- Bump the `?v=` cache-buster in `base.html` after editing
  `winepress.css` or `tf-ui.js`. It is at **29**.
- **Tailwind's CDN stylesheet loads after `winepress.css`, so Preflight wins
  every element-selector tie.** Any bare `input` / `select` / `textarea` rule in
  winepress.css must be written one specificity level up (`body select`, 0,0,2)
  or it loses to `select { padding: 0 }`. Where a component rule with class
  specificity also sets padding (`.tf-content select`, 0,1,1), restate the
  **whole** shorthand there — zeroing one axis leaves the control with the
  Preflight value on the other.
- **Django's `{# … #}` is single-line only.** A `{#` that is not closed on its
  own line renders literally on the page. This has shipped **twice**: once in
  `notifications.html`, and once as a seven-line note above `<!DOCTYPE html>` in
  `base.html` — which put developer prose on top of all 22 pages in production.
  Use `{% comment %}…{% endcomment %}` for anything longer than one line, keep
  even a block comment out of the space above the doctype, and grep for it
  (`\{#` on a line without `#}`) rather than trusting yourself to remember.
- **Never put a `{% if %}` inside a `style` attribute.** The editor's CSS parser
  reports `property value expected` / `} expected` all down the line. Put the
  decision in a class name and the colour in the stylesheet — that is what
  `.tf-notice.is-success / .is-warning / .is-error` is for.
- No demo data exists in the dev database (0 services, 0 tasks, 1 member), so
  most dashboard sections show their empty states. Do not seed fake rows into
  the user's database without asking.
- Only one member exists and they have no media skills set, so the Crew section
  reads "0 on / Nobody listed" five times. That is data, not a layout bug.
- Form widgets get their classes from Python (`TEXT_INPUT_CLASSES` in
  `tasks/`, `sop/`, `inventory/`, `events/`, `accounts/forms.py`). A CSS
  element-selector base in section 4 of the stylesheet normalises raw
  `input`/`select`/`textarea` so those widgets look right **without editing any
  `.py`**. Tailwind utilities still win where they are set.
- **Mobile is checked, and this is how.** The browser subagent cannot resize
  its viewport, but an iframe's media queries evaluate against the *iframe's*
  own width, not the window's. So: render each page with the test client into
  `static/_mobile_audit/`, serve it from runserver (same origin, so the parent
  page can read `frame.contentDocument`), and wrap the pages in 390x844
  iframes. The harness measures `documentElement.scrollWidth`,
  `main.scrollWidth - main.clientWidth` and every element whose `rect.right`
  exceeds the viewport, then purges the seed rows it created. Delete the
  folder when done — it is not gitignored.
  Last run: 13 frames, **zero horizontal overflow**, and four real defects
  found and fixed (slab eyebrow at 2:1 on the photograph, eyebrow flush on the
  h1, a transparent ghost button invisible on a photo, the docked assistant
  button sitting on the last rundown row). The nav toggle was 20x23px and is
  now 36x36.
- **Two things at 390px are deliberate, not bugs.** The kanban board and the
  task-status tab strip scroll horizontally inside their own container, so
  `main` reports no overflow while the rightmost column or tab is off-screen.
  That is the intended behaviour for four columns on a phone; only the
  *scroll affordance* is weak.

## 7. Rendering a logged-in page without credentials

Every page needs a login, which blocks automated screenshots. Use:

```powershell
.\.venv\Scripts\python.exe scripts\snapshot_page.py / .tmp_preview_d2.html
# then open file:///.../.tmp_preview_d2.html (runserver must be up)
```

It force-logs-in the first approved user, renders the page and rewrites
`/static/` to `http://127.0.0.1:8000/static/` so the snapshot works from
`file://`. **Use a new filename every time** — the browser caches `file://`
documents and will happily screenshot a stale page (this caused a false
"parallax is broken" result). Snapshots contain a real member's name; never
commit them.

Pages that need data (an event, a task) can be rendered the same way: create one
throwaway row, snapshot, then delete it in a `finally:` block. That exercises the
real view, its forms and its context, and leaves the database untouched.

## 8. Hard constraints

- **Python is fair game now, but only where the page needs it.** The original
  brief forbade touching views, models, forms, urls and settings. That gate was
  lifted by the user; `accounts/0013` is the only thing that has used it. Keep
  every `{% url %}`, form field name and permission rule intact, and remember
  `build.sh` runs `manage.py migrate` on every deploy, so a migration ships
  itself.
- **Keep every `{% url %}`, `{% csrf_token %}`, `{% form %}` and `name=`
  attribute.** They are load-bearing.
- **Do not change the seven theme keys.**
- **Do not rename the product.** "Winepress" / "Winepress Media" stays.
- Keep `data-theme` on `<html>`, `localStorage['tf-theme']`, and the POST to
  `accounts:set_theme` working.
- Vanilla ES5-flavoured JS, one IIFE per file. No frameworks, no build step.
- Respect `prefers-reduced-motion` — the stylesheet already disables plates,
  sequences and reveals under it.

## 9. Where the old conversation went

The full transcript of the session that produced this file is a local cache, not
part of the repo:

```
C:\Users\DELL\.qoder\cache\projects\The-Winepress-d6d19765\conversation-history\461389d4\461389d4.jsonl
```

Copy it across if you want the reasoning behind a specific decision. Everything
needed to *continue* the work is in this file and in the stylesheet.
