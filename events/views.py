import calendar
import uuid
from datetime import date, datetime, time, timedelta, timezone as dt_timezone

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from accounts.models import AuditLogEntry

from .forms import AssignMemberForm, EventForm, TimelineItemForm
from .models import Event, EventAssignment, EventAttendance, EventTimelineItem


def _notify(recipient, message, link='', category='event'):
    if recipient is None:
        return
    from tasks.models import Notification
    Notification.objects.create(recipient=recipient, message=message, link=link, category=category)


def can_create_events_check(user):
    if not (user.is_authenticated and user.status == user.Status.APPROVED and user.can_create_events):
        raise PermissionDenied("You don't have permission to create events.")
    return True


can_create_events_required = user_passes_test(can_create_events_check)


def _require_edit_access(user, event):
    if not user.can_edit_event(event):
        raise PermissionDenied("You don't have permission to edit this event.")


@login_required
def event_list_view(request):
    events = Event.objects.select_related('created_by', 'coordinator')
    today = timezone.localdate()
    now = timezone.now()

    # ── Status sync ──────────────────────────────────────────────
    # Automatically transition events through their lifecycle:
    #  UPCOMING → ONGOING  when start_time has passed
    #  UPCOMING → ENDED    when event_date passed (no start_time)
    #  ONGOING  → ENDED    when event_date is no longer today
    #                       (nobody ended it manually, but the day
    #                       has fully passed)
    # Manual End / Continue buttons on the detail page handle
    # ONGOING ↔ ENDED regardless of date.
    to_update = []

    for ev in events.filter(status=Event.Status.UPCOMING):
        if ev.start_time is not None:
            start_dt = ev.start_datetime
            if start_dt is not None and now >= start_dt:
                ev.status = Event.Status.ONGOING
                to_update.append(ev)
        else:
            # No start_time → use date only
            if ev.event_date < today:
                ev.status = Event.Status.ENDED
                to_update.append(ev)

    for ev in events.filter(status=Event.Status.ONGOING):
        if ev.event_date < today:
            ev.status = Event.Status.ENDED
            ev.end_time = ev.end_time or now
            to_update.append(ev)

    if to_update:
        Event.objects.bulk_update(to_update, ['status', 'end_time'])

    # ── Query the three sections ─────────────────────────────────
    upcoming = events.filter(
        event_date__gte=today,
        status__in=[Event.Status.UPCOMING, Event.Status.CANCELLED],
    ).order_by('event_date')

    ongoing = events.filter(status=Event.Status.ONGOING).order_by('event_date')

    ended = events.filter(
        status__in=[Event.Status.ENDED, Event.Status.COMPLETED, Event.Status.CANCELLED],
    ).order_by('-event_date')

    return render(request, 'events/event_list.html', {
        'upcoming': upcoming,
        'ongoing': ongoing,
        'ended': ended,
    })


@can_create_events_required
def event_create_view(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.save()
            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.EVENT_CREATED,
                detail=event.title,
            )
            messages.success(request, f'Event "{event.title}" created. Add a timeline and assign members next.')
            return redirect('events:event_detail', event_id=event.id)
    else:
        initial = {}
        prefill_date = request.GET.get('date')
        if prefill_date:
            initial['event_date'] = prefill_date
        form = EventForm(initial=initial)
    return render(request, 'events/event_form.html', {'form': form, 'mode': 'create'})


@login_required
def event_edit_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    _require_edit_access(request.user, event)
    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.EVENT_EDITED,
                detail=event.title,
            )
            messages.success(request, 'Event updated.')
            recipients = {a.user for a in event.assignments.all()}
            if event.coordinator:
                recipients.add(event.coordinator)
            recipients.discard(request.user)
            for person in recipients:
                _notify(person, f'"{event.title}" was updated', link=reverse('events:event_detail', args=[event.id]))
            return redirect('events:event_detail', event_id=event.id)
    else:
        form = EventForm(instance=event)
    return render(request, 'events/event_form.html', {'form': form, 'mode': 'edit', 'event': event})


@login_required
def event_delete_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    _require_edit_access(request.user, event)
    if request.method == 'POST':
        title = event.title
        event.delete()
        AuditLogEntry.log(
            request.user, AuditLogEntry.Action.EVENT_DELETED,
            detail=title,
        )
        messages.info(request, f'Event "{title}" deleted.')
        return redirect('events:event_list')
    return render(request, 'events/event_confirm_delete.html', {'event': event})


@login_required
def event_cancel_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    _require_edit_access(request.user, event)
    if request.method == 'POST':
        event.status = Event.Status.CANCELLED
        event.save()
        AuditLogEntry.log(
            request.user, AuditLogEntry.Action.EVENT_CANCELLED,
            detail=event.title,
        )
        messages.info(request, 'Event cancelled.')
        recipients = {a.user for a in event.assignments.all()}
        if event.coordinator:
            recipients.add(event.coordinator)
        recipients.discard(request.user)
        for person in recipients:
            _notify(person, f'"{event.title}" was cancelled', link=reverse('events:event_detail', args=[event.id]))
    return redirect('events:event_detail', event_id=event.id)


@login_required
def event_detail_view(request, event_id):
    event = get_object_or_404(Event.objects.select_related('created_by', 'coordinator'), id=event_id)
    can_edit = request.user.can_edit_event(event)

    # Auto-sync status so the detail page always reflects reality.
    today = timezone.localdate()
    now = timezone.now()
    new_status = None
    new_end = None
    if event.status == Event.Status.UPCOMING:
        if event.start_time is not None:
            start_dt = event.start_datetime
            if start_dt is not None and now >= start_dt:
                new_status = Event.Status.ONGOING
        elif event.event_date < today:
            new_status = Event.Status.ENDED
    elif event.status == Event.Status.ONGOING and event.event_date < today:
        new_status = Event.Status.ENDED
        new_end = event.end_time or now
    if new_status is not None:
        event.status = new_status
        if new_end is not None:
            event.end_time = new_end
            event.save(update_fields=['status', 'end_time'])
        else:
            event.save(update_fields=['status'])

    timeline_form = TimelineItemForm()
    assign_form = AssignMemberForm(event=event)

    equipment_items = event.equipment_items.all()
    discrepancy_count = sum(
        1 for ei in equipment_items if ei.status in ('missing', 'damaged')
    )

    is_checked_in = event.attendance.filter(user=request.user).exists()
    can_check_in = (
        request.user.status == request.user.Status.APPROVED
        and event.event_date == timezone.localdate()
        and event.status in (Event.Status.UPCOMING, Event.Status.ONGOING)
        and not is_checked_in
    )

    return render(request, 'events/event_detail.html', {
        'event': event,
        'can_edit': can_edit,
        'timeline_items': event.timeline_items.all(),
        'assignments': event.assignments.select_related('user'),
        'timeline_form': timeline_form,
        'assign_form': assign_form,
        'equipment_count': equipment_items.count(),
        'equipment_discrepancy_count': discrepancy_count,
        'attendance': event.attendance.select_related('user'),
        'is_checked_in': is_checked_in,
        'can_check_in': can_check_in,
        'today': timezone.localdate(),
    })


@login_required
def event_end_view(request, event_id):
    """Manually mark an ongoing event as ended and record the actual end time."""
    event = get_object_or_404(Event, id=event_id)
    _require_edit_access(request.user, event)
    if request.method == 'POST':
        event.status = Event.Status.ENDED
        event.end_time = timezone.now()
        event.save(update_fields=['status', 'end_time'])
        AuditLogEntry.log(
            request.user, AuditLogEntry.Action.EVENT_EDITED,
            detail=f'{event.title} — ended',
        )
        messages.info(request, f'"{event.title}" has been ended.')
        recipients = {a.user for a in event.assignments.all()}
        if event.coordinator:
            recipients.add(event.coordinator)
        recipients.discard(request.user)
        for person in recipients:
            _notify(person, f'"{event.title}" has ended', link=reverse('events:event_detail', args=[event.id]))
    return redirect('events:event_detail', event_id=event.id)


@login_required
def event_continue_view(request, event_id):
    """Re-open an ended event back to ongoing status."""
    event = get_object_or_404(Event, id=event_id)
    _require_edit_access(request.user, event)
    if request.method == 'POST':
        event.status = Event.Status.ONGOING
        event.end_time = None
        event.save(update_fields=['status', 'end_time'])
        AuditLogEntry.log(
            request.user, AuditLogEntry.Action.EVENT_EDITED,
            detail=f'{event.title} — continued',
        )
        messages.success(request, f'"{event.title}" is now ongoing again.')
        recipients = {a.user for a in event.assignments.all()}
        if event.coordinator:
            recipients.add(event.coordinator)
        recipients.discard(request.user)
        for person in recipients:
            _notify(person, f'"{event.title}" is ongoing again', link=reverse('events:event_detail', args=[event.id]))
    return redirect('events:event_detail', event_id=event.id)


@login_required
def event_check_in_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if request.method == 'POST':
        if event.event_date != timezone.localdate():
            messages.error(request, "You can only check in on the day of the event.")
        elif event.status not in (Event.Status.UPCOMING, Event.Status.ONGOING):
            messages.error(request, "This event isn't open for check-in.")
        else:
            attendance, created = EventAttendance.objects.get_or_create(event=event, user=request.user)
            if created:
                messages.success(request, "Checked in — thanks for being here!")
            else:
                messages.info(request, "You're already checked in.")
    return redirect('events:event_detail', event_id=event.id)


@login_required
def event_add_timeline_item_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    _require_edit_access(request.user, event)
    if request.method == 'POST':
        form = TimelineItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.event = event
            item.save()
            messages.success(request, f'Added "{item.label}" to the timeline.')
    return redirect('events:event_detail', event_id=event.id)


@login_required
def event_delete_timeline_item_view(request, event_id, item_id):
    event = get_object_or_404(Event, id=event_id)
    _require_edit_access(request.user, event)
    item = get_object_or_404(EventTimelineItem, id=item_id, event=event)
    if request.method == 'POST':
        item.delete()
    return redirect('events:event_detail', event_id=event.id)


@login_required
def event_assign_member_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    _require_edit_access(request.user, event)
    if request.method == 'POST':
        form = AssignMemberForm(request.POST, event=event)
        if form.is_valid():
            EventAssignment.objects.create(
                event=event, user=form.cleaned_data['user'], note=form.cleaned_data['note'],
            )
            messages.success(request, f'{form.cleaned_data["user"].get_full_name() or form.cleaned_data["user"].email} added to the event.')
            assigned_user = form.cleaned_data['user']
            if assigned_user != request.user:
                _notify(
                    assigned_user, f'You were assigned to "{event.title}" on {event.event_date:%b %-d, %Y}',
                    link=reverse('events:event_detail', args=[event.id]),
                )
    return redirect('events:event_detail', event_id=event.id)


@login_required
def event_remove_assignment_view(request, event_id, assignment_id):
    event = get_object_or_404(Event, id=event_id)
    _require_edit_access(request.user, event)
    assignment = get_object_or_404(EventAssignment, id=assignment_id, event=event)
    if request.method == 'POST':
        assignment.delete()
    return redirect('events:event_detail', event_id=event.id)


# ---------------------------------------------------------------------------
# Calendar views
# ---------------------------------------------------------------------------

@login_required
def calendar_month_view(request, year=None, month=None):
    today = timezone.localdate()
    year = year or today.year
    month = month or today.month

    cal = calendar.Calendar(firstweekday=0)  # Monday first
    month_days = cal.monthdatescalendar(year, month)  # list of weeks, each a list of 7 dates

    events = Event.objects.filter(
        event_date__year=year, event_date__month=month,
    ) | Event.objects.filter(
        event_date__gte=month_days[0][0], event_date__lte=month_days[-1][-1],
    )
    events = events.distinct()
    events_by_day = {}
    for e in events:
        events_by_day.setdefault(e.event_date, []).append(e)

    weeks = []
    for week in month_days:
        week_data = []
        for day in week:
            week_data.append({
                'date': day,
                'in_month': day.month == month,
                'is_today': day == today,
                'events': events_by_day.get(day, []),
            })
        weeks.append(week_data)

    prev_month = (date(year, month, 1) - timedelta(days=1)).replace(day=1)
    next_month = (date(year, month, 28) + timedelta(days=7)).replace(day=1)

    return render(request, 'events/calendar_month.html', {
        'weeks': weeks,
        'month_label': date(year, month, 1).strftime('%B %Y'),
        'prev_year': prev_month.year, 'prev_month': prev_month.month,
        'next_year': next_month.year, 'next_month': next_month.month,
        'today': today,
    })


@login_required
def calendar_week_view(request, year=None, week=None):
    today = timezone.localdate()
    if year and week:
        monday = date.fromisocalendar(year, week, 1)
    else:
        iso = today.isocalendar()
        monday = date.fromisocalendar(iso[0], iso[1], 1)

    days = [monday + timedelta(days=i) for i in range(7)]
    events = Event.objects.filter(event_date__gte=days[0], event_date__lte=days[-1])
    events_by_day = {}
    for e in events:
        events_by_day.setdefault(e.event_date, []).append(e)

    day_data = [{'date': d, 'is_today': d == today, 'events': events_by_day.get(d, [])} for d in days]

    prev_monday = monday - timedelta(days=7)
    next_monday = monday + timedelta(days=7)
    prev_iso = prev_monday.isocalendar()
    next_iso = next_monday.isocalendar()

    return render(request, 'events/calendar_week.html', {
        'days': day_data,
        'week_label': f'{days[0].strftime("%b %-d")} – {days[-1].strftime("%b %-d, %Y")}',
        'prev_year': prev_iso[0], 'prev_week': prev_iso[1],
        'next_year': next_iso[0], 'next_week': next_iso[1],
    })


@login_required
def calendar_day_view(request, year=None, month=None, day=None):
    today = timezone.localdate()
    if year and month and day:
        the_day = date(year, month, day)
    else:
        the_day = today

    events = Event.objects.filter(event_date=the_day).prefetch_related('timeline_items')
    prev_day = the_day - timedelta(days=1)
    next_day = the_day + timedelta(days=1)

    return render(request, 'events/calendar_day.html', {
        'the_day': the_day,
        'is_today': the_day == today,
        'events': events,
        'prev_day': prev_day,
        'next_day': next_day,
    })


# ── ICS calendar download ─────────────────────────────────────────

def _fmt_ics_dt(dt):
    """Format a timezone-aware datetime for ICS (DTSTART/DTEND/VALARM trigger)."""
    utc = dt.astimezone(dt_timezone.utc)
    return utc.strftime('%Y%m%dT%H%M%SZ')


@login_required
def event_calendar_download_view(request, event_id):
    """Download an .ics file for the event with 24 h and 1 h reminders.

    Works on Android, iPhone (Apple Calendar), Outlook, and desktop apps.
    """
    event = get_object_or_404(Event, id=event_id)

    now_utc = _fmt_ics_dt(timezone.now())
    uid = f'winepress-event-{event.id}@thewinepress.local'

    # Determine DTSTART / DTEND
    if event.start_time:
        naive_start = datetime.combine(event.event_date, event.start_time)
        aware_start = timezone.make_aware(naive_start) if timezone.is_naive(naive_start) else naive_start
        dtstart = _fmt_ics_dt(aware_start)
        dtend = _fmt_ics_dt(aware_start + timedelta(hours=1))
    else:
        # Date-only: all-day event (DTSTART is DATE, not DATETIME)
        dtstart = event.event_date.strftime('%Y%m%d')
        dtend = (event.event_date + timedelta(days=1)).strftime('%Y%m%d')

    # Escape special characters for iCalendar text values
    def _escape(text):
        return text.replace('\\', '\\\\').replace(';', r'\;').replace(',', r'\,').replace('\n', '\\n')

    summary = _escape(event.title)
    description_parts = []
    if event.description:
        description_parts.append(event.description)
    if event.location:
        description_parts.append(f'Location: {event.location}')
    description = _escape('\n\n'.join(description_parts)) if description_parts else ''
    location = _escape(event.location) if event.location else ''

    # Build VEVENT
    lines = [
        'BEGIN:VCALENDAR',
        'VERSION:2.0',
        'PRODID:-//The Winepress//Events//EN',
        'CALSCALE:GREGORIAN',
        'METHOD:PUBLISH',
        'BEGIN:VEVENT',
        f'UID:{uid}',
        f'DTSTAMP:{now_utc}',
    ]

    # All-day events use DATE; events with start_time use DATETIME
    if event.start_time:
        lines += [f'DTSTART:{dtstart}', f'DTEND:{dtend}']
    else:
        lines += [f'DTSTART;VALUE=DATE:{dtstart}', f'DTEND;VALUE=DATE:{dtend}']

    lines += [
        f'SUMMARY:{summary}',
    ]
    if description:
        lines.append(f'DESCRIPTION:{description}')
    if location:
        lines.append(f'LOCATION:{location}')

    # Alarm 1: 24 hours before
    lines += [
        'BEGIN:VALARM',
        'ACTION:DISPLAY',
        f'DESCRIPTION:{summary} starts in 24 hours',
        'TRIGGER:-PT24H',
        'END:VALARM',
    ]
    # Alarm 2: 1 hour before
    lines += [
        'BEGIN:VALARM',
        'ACTION:DISPLAY',
        f'DESCRIPTION:{summary} starts in 1 hour',
        'TRIGGER:-PT1H',
        'END:VALARM',
    ]

    lines += [
        'END:VEVENT',
        'END:VCALENDAR',
    ]

    ics_content = '\r\n'.join(lines) + '\r\n'
    filename = f'{event.title[:40].strip()}.ics'.replace('/', '-').replace(' ', '_')

    response = HttpResponse(ics_content, content_type='text/calendar; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
