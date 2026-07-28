"""
Scheduled reminder job for events. Runs periodically via APScheduler
(set up in apps.py) rather than relying on someone loading a page —
gives a real, precise trigger instead of a lazy on-request check.
"""
from datetime import timedelta

from django.db.models import Q
from django.utils import timezone


def check_event_reminders():
    from .models import Event

    now = timezone.now()

    candidates = Event.objects.filter(
        status=Event.Status.UPCOMING,
        start_time__isnull=False,
    ).filter(
        Q(reminder_24h_sent=False) | Q(reminder_1h_sent=False)
    )

    for event in candidates:
        start_dt = event.start_datetime
        if start_dt is None:
            continue
        delta = start_dt - now

        if not event.reminder_24h_sent and timedelta(0) < delta <= timedelta(hours=24):
            _send_reminder(event, '24 hours')
            event.reminder_24h_sent = True
            event.save(update_fields=['reminder_24h_sent'])

        if not event.reminder_1h_sent and timedelta(0) < delta <= timedelta(hours=1):
            _send_reminder(event, '1 hour')
            event.reminder_1h_sent = True
            event.save(update_fields=['reminder_1h_sent'])


def _send_reminder(event, when_label):
    from django.urls import reverse

    from tasks.models import Notification

    recipients = {a.user for a in event.assignments.all()}
    if event.coordinator:
        recipients.add(event.coordinator)
    if event.created_by:
        recipients.add(event.created_by)

    if not recipients:
        return

    message = f'Reminder: "{event.title}" starts in {when_label}'
    link = reverse('events:event_detail', args=[event.id])
    Notification.objects.bulk_create([
        Notification(recipient=user, message=message, link=link, category='event')
        for user in recipients
    ])
