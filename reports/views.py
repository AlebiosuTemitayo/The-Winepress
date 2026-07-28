import csv
from collections import defaultdict

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from events.models import Event, EventAttendance
from inventory.models import DamageReport, EventEquipmentItem, InventoryHistory, InventoryItem
from tasks.models import Task

User = get_user_model()


def admin_required(view_func):
    def check(user):
        if not (user.is_authenticated and user.is_admin_role and user.is_approved):
            raise PermissionDenied('Reports are Admin-only.')
        return True
    return user_passes_test(check)(view_func)


def _csv_response(filename, header, rows):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    writer = csv.writer(response)
    writer.writerow(header)
    for row in rows:
        writer.writerow(row)
    return response


@admin_required
def report_dashboard_view(request):
    return render(request, 'reports/dashboard.html')


@admin_required
def tasks_report_view(request):
    tasks = Task.objects.select_related('assigned_to', 'created_by')
    status_counts = tasks.values('status').annotate(count=Count('id')).order_by('status')

    if request.GET.get('export') == 'csv':
        rows = [
            [t.title, t.get_status_display(), t.get_priority_display(),
             t.assigned_to.get_full_name() if t.assigned_to else '', t.due_date or '', t.created_at.date()]
            for t in tasks
        ]
        return _csv_response('tasks_report.csv', ['Title', 'Status', 'Priority', 'Assigned To', 'Due Date', 'Created'], rows)

    return render(request, 'reports/tasks_report.html', {
        'status_counts': status_counts, 'tasks': tasks[:100], 'total': tasks.count(),
    })


@admin_required
def attendance_report_view(request):
    events = Event.objects.annotate(attendee_count=Count('attendance')).order_by('-event_date')

    if request.GET.get('export') == 'csv':
        rows = [[e.title, e.event_date, e.attendee_count] for e in events]
        return _csv_response('attendance_report.csv', ['Event', 'Date', 'Attendees'], rows)

    member_counts = (
        EventAttendance.objects.values('user__first_name', 'user__last_name', 'user__email')
        .annotate(count=Count('id')).order_by('-count')
    )

    return render(request, 'reports/attendance_report.html', {
        'events': events[:100], 'member_counts': member_counts,
    })


@admin_required
def equipment_usage_report_view(request):
    items = InventoryItem.objects.annotate(
        checkout_count=Count('history', filter=Q(history__action='checked_out')),
    ).order_by('-checkout_count')

    if request.GET.get('export') == 'csv':
        rows = [[i.name, i.category_names(), i.checkout_count, i.get_status_display()] for i in items]
        return _csv_response('equipment_usage_report.csv', ['Item', 'Categories', 'Times Checked Out', 'Current Status'], rows)

    return render(request, 'reports/equipment_usage_report.html', {'items': items})


@admin_required
def missing_equipment_report_view(request):
    lost_items = InventoryItem.objects.filter(status=InventoryItem.Status.LOST)
    missing_event_items = EventEquipmentItem.objects.filter(
        status=EventEquipmentItem.Status.MISSING,
    ).select_related('item', 'event')

    if request.GET.get('export') == 'csv':
        rows = [[i.name, i.code, 'Lost (catalog status)', ''] for i in lost_items]
        rows += [[ei.item.name, ei.item.code, f'Missing after "{ei.event.title}"', ei.event.event_date] for ei in missing_event_items]
        return _csv_response('missing_equipment_report.csv', ['Item', 'Code', 'Context', 'Event Date'], rows)

    return render(request, 'reports/missing_equipment_report.html', {
        'lost_items': lost_items, 'missing_event_items': missing_event_items,
    })


@admin_required
def inventory_history_report_view(request):
    entries = InventoryHistory.objects.select_related('item', 'by_user', 'event')[:500]

    if request.GET.get('export') == 'csv':
        rows = [
            [h.item_name_snapshot, h.get_action_display(),
             h.by_user.get_full_name() if h.by_user else '', h.event.title if h.event else '',
             h.notes, h.created_at]
            for h in entries
        ]
        return _csv_response('inventory_history_report.csv', ['Item', 'Action', 'By', 'Event', 'Notes', 'When'], rows)

    return render(request, 'reports/inventory_history_report.html', {'entries': entries})


@admin_required
def member_performance_report_view(request):
    members = User.objects.filter(status=User.Status.APPROVED).annotate(
        tasks_completed=Count('tasks_assigned', filter=Q(tasks_assigned__status='completed'), distinct=True),
        events_assigned=Count('event_assignments', distinct=True),
        events_attended=Count('event_attendance', distinct=True),
    ).order_by('-tasks_completed')

    if request.GET.get('export') == 'csv':
        rows = [
            [m.get_full_name() or m.email, m.get_role_display(), m.tasks_completed, m.events_assigned, m.events_attended]
            for m in members
        ]
        return _csv_response('member_performance_report.csv', ['Member', 'Role', 'Tasks Completed', 'Events Assigned', 'Events Attended'], rows)

    return render(request, 'reports/member_performance_report.html', {'members': members})


@admin_required
def monthly_activity_report_view(request):
    months = defaultdict(lambda: {'tasks_completed': 0, 'events_held': 0, 'damage_reports': 0})

    for t in Task.objects.filter(status='completed'):
        key = t.updated_at.strftime('%Y-%m')
        months[key]['tasks_completed'] += 1

    for e in Event.objects.filter(status='completed'):
        key = e.event_date.strftime('%Y-%m')
        months[key]['events_held'] += 1

    for d in DamageReport.objects.all():
        key = d.filed_at.strftime('%Y-%m')
        months[key]['damage_reports'] += 1

    sorted_months = sorted(months.items(), reverse=True)

    if request.GET.get('export') == 'csv':
        rows = [[m, d['tasks_completed'], d['events_held'], d['damage_reports']] for m, d in sorted_months]
        return _csv_response('monthly_activity_report.csv', ['Month', 'Tasks Completed', 'Events Held', 'Damage Reports Filed'], rows)

    return render(request, 'reports/monthly_activity_report.html', {'months': sorted_months})
