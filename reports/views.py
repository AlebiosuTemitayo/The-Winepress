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


def _xlsx_response(filename, header, rows, sheet_title='Report'):
    import openpyxl
    from openpyxl.styles import Font
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_title[:31] or 'Report'

    ws.append(list(header))
    for cell in ws[1]:
        cell.font = Font(bold=True)

    for row in rows:
        ws.append([str(v) if v is not None else '' for v in row])

    for i, col_name in enumerate(header, start=1):
        max_len = max(
            [len(str(col_name))] + [len(str(row[i - 1])) for row in rows if i - 1 < len(row)]
        )
        ws.column_dimensions[get_column_letter(i)].width = min(max_len + 2, 50)

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    wb.save(response)
    return response


def _pdf_response(filename, title, header, rows):
    import io

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter), title=title)
    styles = getSampleStyleSheet()
    elements = [Paragraph(f'The Winepress — {title}', styles['Title']), Spacer(1, 12)]

    data = [list(header)] + [[str(v) if v is not None else '' for v in row] for row in rows]
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#c9a15a')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f4f2')]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(table)
    doc.build(elements)

    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@admin_required
def report_dashboard_view(request):
    return render(request, 'reports/dashboard.html')


@admin_required
def tasks_report_view(request):
    tasks = Task.objects.select_related('assigned_to', 'created_by')
    status_counts = tasks.values('status').annotate(count=Count('id')).order_by('status')

    export = request.GET.get('export')
    if export in ('csv', 'xlsx', 'pdf'):
        header = ['Title', 'Status', 'Priority', 'Assigned To', 'Due Date', 'Created']
        rows = [
            [t.title, t.get_status_display(), t.get_priority_display(),
             t.assigned_to.get_full_name() if t.assigned_to else '', t.due_date or '', t.created_at.date()]
            for t in tasks
        ]
        if export == 'csv':
            return _csv_response('tasks_report.csv', header, rows)
        if export == 'xlsx':
            return _xlsx_response('tasks_report.xlsx', header, rows, 'Tasks')
        return _pdf_response('tasks_report.pdf', 'Tasks Report', header, rows)

    return render(request, 'reports/tasks_report.html', {
        'status_counts': status_counts, 'tasks': tasks[:100], 'total': tasks.count(),
    })


@admin_required
def attendance_report_view(request):
    events = Event.objects.annotate(attendee_count=Count('attendance')).order_by('-event_date')

    export = request.GET.get('export')
    if export in ('csv', 'xlsx', 'pdf'):
        header = ['Event', 'Date', 'Attendees']
        rows = [[e.title, e.event_date, e.attendee_count] for e in events]
        if export == 'csv':
            return _csv_response('attendance_report.csv', header, rows)
        if export == 'xlsx':
            return _xlsx_response('attendance_report.xlsx', header, rows, 'Attendance')
        return _pdf_response('attendance_report.pdf', 'Attendance Report', header, rows)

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

    export = request.GET.get('export')
    if export in ('csv', 'xlsx', 'pdf'):
        header = ['Item', 'Categories', 'Times Checked Out', 'Current Status']
        rows = [[i.name, i.category_names(), i.checkout_count, i.get_status_display()] for i in items]
        if export == 'csv':
            return _csv_response('equipment_usage_report.csv', header, rows)
        if export == 'xlsx':
            return _xlsx_response('equipment_usage_report.xlsx', header, rows, 'Equipment Usage')
        return _pdf_response('equipment_usage_report.pdf', 'Equipment Usage Report', header, rows)

    return render(request, 'reports/equipment_usage_report.html', {'items': items})


@admin_required
def missing_equipment_report_view(request):
    lost_items = InventoryItem.objects.filter(status=InventoryItem.Status.LOST)
    missing_event_items = EventEquipmentItem.objects.filter(
        status=EventEquipmentItem.Status.MISSING,
    ).select_related('item', 'event')

    export = request.GET.get('export')
    if export in ('csv', 'xlsx', 'pdf'):
        header = ['Item', 'Code', 'Context', 'Event Date']
        rows = [[i.name, i.code, 'Lost (catalog status)', ''] for i in lost_items]
        rows += [[ei.item.name, ei.item.code, f'Missing after "{ei.event.title}"', ei.event.event_date] for ei in missing_event_items]
        if export == 'csv':
            return _csv_response('missing_equipment_report.csv', header, rows)
        if export == 'xlsx':
            return _xlsx_response('missing_equipment_report.xlsx', header, rows, 'Missing Equipment')
        return _pdf_response('missing_equipment_report.pdf', 'Missing Equipment Report', header, rows)

    return render(request, 'reports/missing_equipment_report.html', {
        'lost_items': lost_items, 'missing_event_items': missing_event_items,
    })


@admin_required
def inventory_history_report_view(request):
    entries = InventoryHistory.objects.select_related('item', 'by_user', 'event')[:500]

    export = request.GET.get('export')
    if export in ('csv', 'xlsx', 'pdf'):
        header = ['Item', 'Action', 'By', 'Event', 'Notes', 'When']
        rows = [
            [h.item_name_snapshot, h.get_action_display(),
             h.by_user.get_full_name() if h.by_user else '', h.event.title if h.event else '',
             h.notes, h.created_at]
            for h in entries
        ]
        if export == 'csv':
            return _csv_response('inventory_history_report.csv', header, rows)
        if export == 'xlsx':
            return _xlsx_response('inventory_history_report.xlsx', header, rows, 'Inventory History')
        return _pdf_response('inventory_history_report.pdf', 'Inventory History Report', header, rows)

    return render(request, 'reports/inventory_history_report.html', {'entries': entries})


@admin_required
def member_performance_report_view(request):
    members = User.objects.filter(status=User.Status.APPROVED).annotate(
        tasks_completed=Count('tasks_assigned', filter=Q(tasks_assigned__status='completed'), distinct=True),
        events_assigned=Count('event_assignments', distinct=True),
        events_attended=Count('event_attendance', distinct=True),
    ).order_by('-tasks_completed')

    export = request.GET.get('export')
    if export in ('csv', 'xlsx', 'pdf'):
        header = ['Member', 'Role', 'Tasks Completed', 'Events Assigned', 'Events Attended']
        rows = [
            [m.get_full_name() or m.email, m.get_role_display(), m.tasks_completed, m.events_assigned, m.events_attended]
            for m in members
        ]
        if export == 'csv':
            return _csv_response('member_performance_report.csv', header, rows)
        if export == 'xlsx':
            return _xlsx_response('member_performance_report.xlsx', header, rows, 'Member Performance')
        return _pdf_response('member_performance_report.pdf', 'Member Performance Report', header, rows)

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

    export = request.GET.get('export')
    if export in ('csv', 'xlsx', 'pdf'):
        header = ['Month', 'Tasks Completed', 'Events Held', 'Damage Reports Filed']
        rows = [[m, d['tasks_completed'], d['events_held'], d['damage_reports']] for m, d in sorted_months]
        if export == 'csv':
            return _csv_response('monthly_activity_report.csv', header, rows)
        if export == 'xlsx':
            return _xlsx_response('monthly_activity_report.xlsx', header, rows, 'Monthly Activity')
        return _pdf_response('monthly_activity_report.pdf', 'Monthly Activity Report', header, rows)

    return render(request, 'reports/monthly_activity_report.html', {'months': sorted_months})
