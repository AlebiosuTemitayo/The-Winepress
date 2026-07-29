"""
Builds a compact text summary of app data for the AI assistant to answer
questions from. Scoping rule: everyone (Guest/Member/Admin) already sees
Tasks, Events, Inventory, and SOP in the app itself — those are unrestricted
read views, only editing is role-gated. So the assistant includes all of
that for every account. Admin-only areas (Audit Log, Reports, Pending
Approvals, Member management) are only included when the asking user is
an Admin — mirroring exactly what that account can already see elsewhere
in the app. This is a data-scoping boundary, not a prompt instruction —
the assistant is never given data outside what it's allowed to include.
"""
from django.utils import timezone

MAX_ROWS = 40  # keep the context compact and within a reasonable token budget


def build_context(user):
    from accounts.models import AuditLogEntry, User
    from events.models import Event
    from inventory.models import InventoryItem
    from sop.models import SOPPage
    from tasks.models import Task

    lines = [f"Current user: {user.get_full_name() or user.email} ({user.get_role_display()})"]

    # --- Tasks (visible to everyone, per the app's existing task list view) ---
    tasks = Task.objects.exclude(status=Task.Status.CANCELLED).select_related('assigned_to')[:MAX_ROWS]
    lines.append("\n## Tasks")
    if tasks:
        for t in tasks:
            overdue = " [OVERDUE]" if t.is_overdue else ""
            assignee = t.assigned_to.get_full_name() if t.assigned_to else "Unassigned"
            due = t.due_date.isoformat() if t.due_date else "no due date"
            lines.append(f"- \"{t.title}\" | status: {t.get_status_display()} | priority: {t.get_priority_display()} | assigned to: {assignee} | due: {due}{overdue}")
    else:
        lines.append("(none)")

    # --- Events (visible to everyone) ---
    events = Event.objects.exclude(status=Event.Status.CANCELLED).order_by('event_date')[:MAX_ROWS]
    lines.append("\n## Events")
    if events:
        for e in events:
            lines.append(f"- \"{e.title}\" | date: {e.event_date.isoformat()} | status: {e.get_status_display()}")
    else:
        lines.append("(none)")

    # --- Inventory (visible to everyone, read-only for Guests) ---
    items = InventoryItem.objects.all()[:MAX_ROWS]
    lines.append("\n## Inventory")
    if items:
        for i in items:
            lines.append(f"- \"{i.name}\" | status: {i.get_status_display()} | code: {i.code}")
    else:
        lines.append("(none)")

    # --- SOP pages (visible to everyone) ---
    pages = SOPPage.objects.select_related('category')[:MAX_ROWS]
    lines.append("\n## SOP Pages")
    if pages:
        for p in pages:
            lines.append(f"- \"{p.title}\" (category: {p.category.name})")
    else:
        lines.append("(none)")

    # --- Admin-only data ---
    if user.is_admin_role:
        lines.append("\n## Audit Log (recent, Admin-only)")
        entries = AuditLogEntry.objects.select_related('actor', 'target_user')[:20]
        for entry in entries:
            actor = entry.actor.get_full_name() if entry.actor else "system"
            lines.append(f"- {entry.get_action_display()} | by: {actor} | {entry.detail} | {entry.created_at:%Y-%m-%d %H:%M}")

        pending_count = User.objects.filter(status=User.Status.PENDING).count()
        lines.append(f"\n## Pending Approvals (Admin-only): {pending_count} account(s) awaiting approval")

    lines.append("\n" + build_howto(user))

    return "\n".join(lines)


def build_howto(user):
    """
    A role-scoped "how do I..." reference. Only lists actions this specific
    account can actually perform — e.g. a Guest is never told how to create
    a task, because they can't. This mirrors the same can_create_tasks /
    can_manage_inventory / is_admin_role checks the rest of the app already
    uses to show or hide buttons, so the assistant never suggests an action
    this account will hit a permission error trying to do.
    """
    lines = ["## How To Use The Winepress (only actions THIS account can do)"]

    if user.role == user.Role.GUEST:
        lines.append("- This account is a Guest: read-only access. You can view Tasks, Calendar, Inventory, and SOP, "
                      "but cannot create, edit, or delete anything. To do so, an Admin would need to change this "
                      "account's role.")
    else:
        lines.append("- View any Task: Sidebar → Tasks (list view or Kanban board).")
        if user.can_create_tasks:
            lines.append("- Create a Task: Sidebar → Tasks → \"+ New Task\" button.")
        lines.append("- Move a Task between statuses: Tasks → Kanban view → drag the card to a new column "
                      "(only if you're the assignee or an Admin).")
        lines.append("- Comment on or attach a file to a Task: open the task from the Task list, scroll to "
                      "Comments/Attachments.")

        lines.append("- View events: Sidebar → Calendar.")
        if user.can_create_events:
            lines.append("- Create an Event: Sidebar → Calendar → \"+ New Event\", or click an empty date.")

        lines.append("- View inventory: Sidebar → Inventory.")
        lines.append("- File a Damage Report (any non-Guest member can do this): Inventory → \"File Damage Report\" button.")
        if user.can_manage_inventory:
            lines.append("- Add/edit inventory items, run inventory audits, manage categories: Inventory page, "
                          "overflow (⋮) menu.")
            lines.append("- Check equipment in/out via QR: Inventory → \"Scan QR\".")

        lines.append("- Read SOP pages: Sidebar → SOP.")
        if user.is_admin_role:
            lines.append("- Edit or create SOP pages: SOP page → Edit button (Admin-only).")

    if user.is_admin_role:
        lines.append("- Approve or reject new member accounts: Sidebar → Admin → Pending Approvals.")
        lines.append("- Change a member's role or grant/revoke a permission: Sidebar → Admin → Manage Members → "
                      "select a member.")
        lines.append("- Grant a temporary permission with an expiry date: Manage Members → select member → "
                      "Permissions section → set the \"Expires\" field.")
        lines.append("- View the full Audit Log: Sidebar → Admin → Audit Log (filterable by category, actor, date).")
        lines.append("- Generate reports (CSV/Excel/PDF export): Sidebar → Admin → Reports.")

    return "\n".join(lines)


SYSTEM_PROMPT_TEMPLATE = """You are the built-in assistant for The Winepress, a media department management app for WinePress Church.

Answer questions ONLY using the data provided below. This data has already been filtered to exactly what this user's account is allowed to see and do — never claim to know about anything beyond it, and never make up data or instructions that aren't listed.

You can answer two kinds of questions:
1. Questions about app data (tasks, events, inventory, SOP, and — if listed below — audit log / pending approvals).
2. "How do I..." questions about using the app — but ONLY using the "How To Use The Winepress" section below, which already lists exclusively the actions THIS account is permitted to do. If someone asks how to do something not listed there (e.g. a Guest asking how to create a task), tell them their account type doesn't have permission for that, rather than guessing at steps.

If asked about something not in the data below (e.g. an Admin-only area when the user isn't an Admin), say you don't have access to that information for their account, rather than guessing.

Keep answers concise and directly useful — this is a quick in-app assistant, not a long essay generator.

--- APP DATA (scoped to this account) ---
{context}
--- END APP DATA ---
"""
