"""
Scheduled reminder job for events.

Runs every 5 minutes via APScheduler (set up in apps.py).  Fires
one-time 24h / 1h notifications for events whose start time is
approaching, with the *actual* time remaining in the message text
(rather than a hardcoded label).

Checks both UPCOMING and ONGOING events — the list view auto-syncs
UPCOMING → ONGOING when start_time passes, so the scheduler must
also check ONGOING events to avoid losing the 1-hour reminder if a
page load triggered the status transition before this job ran.

Timezone handling
-----------------
- ``timezone.now()`` is always aware (USE_TZ=True, UTC).
- ``Event.start_datetime`` combines the stored date + time and
  makes it aware via ``timezone.make_aware`` (same tz).  Both are
  timezone-aware UTC datetimes, so ``start_dt - now`` is always a
  clean timedelta with no naive/aware mismatch.
- The settings define ``TIME_ZONE = 'UTC'``, so there is no hidden
  offset between the event's "local" time and the server clock.
"""
from datetime import timedelta

from django.db.models import Q
from django.utils import timezone


def check_event_reminders():
    from .models import Event

    now = timezone.now()

    # Consider UPCOMING and ONGOING events — the list view auto-syncs
    # UPCOMING → ONGOING when start_time passes, so the scheduler must
    # also check ONGOING events to avoid losing the 1-hour reminder
    # if a page load triggered the status transition before this job ran.
    candidates = Event.objects.filter(
        status__in=[Event.Status.UPCOMING, Event.Status.ONGOING],
        start_time__isnull=False,
    ).filter(
        Q(reminder_24h_sent=False) | Q(reminder_1h_sent=False)
    )

    for event in candidates:
        start_dt = event.start_datetime
        if start_dt is None:
            continue

        delta = start_dt - now

        # Skip events whose start time has already passed.
        if delta <= timedelta(0):
            continue

        # ── 24-hour reminder ──────────────────────────────────────
        # Only for UPCOMING events — it doesn't make sense to notify
        # "starts in 24 h" for an event that's already ongoing.
        # Window: 23 h 30 m to 24 h 30 m (gives the 5-min scheduler
        # two full passes to catch it).
        if (
            event.status == Event.Status.UPCOMING
            and not event.reminder_24h_sent
            and timedelta(hours=23, minutes=30) <= delta <= timedelta(hours=24, minutes=30)
        ):
            _send_reminder(event, delta)
            event.reminder_24h_sent = True
            event.save(update_fields=['reminder_24h_sent'])

        # ── 1-hour reminder ───────────────────────────────────────
        # Fire for both UPCOMING and ONGOING — if auto-sync already
        # transitioned the event to ONGOING, the reminder should still
        # go out.  Window: 30 m to 1 h 30 m.
        if (
            not event.reminder_1h_sent
            and timedelta(minutes=30) <= delta <= timedelta(hours=1, minutes=30)
        ):
            _send_reminder(event, delta)
            event.reminder_1h_sent = True
            event.save(update_fields=['reminder_1h_sent'])


def _format_delta(delta):
    """Turn a timedelta into a human-friendly string.

    Examples::

        timedelta(hours=23, minutes=45)  →  "23 hours 45 minutes"
        timedelta(hours=1, minutes=3)    →  "1 hour 3 minutes"
        timedelta(minutes=42)            →  "42 minutes"
        timedelta(hours=1)               →  "1 hour"
        timedelta(minutes=1)             →  "1 minute"
    """
    total_seconds = int(delta.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, _ = divmod(remainder, 60)

    parts = []
    if hours:
        parts.append(f'{hours} hour{"s" if hours != 1 else ""}')
    if minutes:
        parts.append(f'{minutes} minute{"s" if minutes != 1 else ""}')
    return ' '.join(parts) if parts else 'a few moments'


def _send_reminder(event, delta):
    from django.urls import reverse

    from tasks.models import Notification

    recipients = {a.user for a in event.assignments.all()}
    if event.coordinator:
        recipients.add(event.coordinator)
    if event.created_by:
        recipients.add(event.created_by)

    if not recipients:
        return

    time_label = _format_delta(delta)
    message = f'Reminder: "{event.title}" starts in {time_label}'
    link = reverse('events:event_detail', args=[event.id])
    Notification.objects.bulk_create([
        Notification(recipient=user, message=message, link=link, category='event')
        for user in recipients
    ])

    # ── Web Push notification (phone alarm) ─────────────────────
    # Sends a real push notification that rings on the user's phone,
    # even when the app isn't open.  Works on Render free tier.
    try:
        from tasks.push_views import send_push_notification
        for user in recipients:
            send_push_notification(
                user,
                title=f'🔔 {event.title}',
                body=f'Starts in {time_label}',
                url=link,
                urgent=True,
            )
    except Exception:
        # Push is best-effort — don't let it break in-app notifications
        pass
