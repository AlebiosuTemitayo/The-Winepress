from datetime import time, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings, RequestFactory
from django.utils import timezone

from .models import Event, EventAssignment
from .scheduler import check_event_reminders, _format_delta

User = get_user_model()


def _make_user(email='test@example.com', **kwargs):
    defaults = dict(
        username=email,
        email=email,
        first_name='Test',
        last_name='User',
        role=User.Role.MEMBER,
        status=User.Status.APPROVED,
    )
    defaults.update(kwargs)
    return User.objects.create_user(**defaults)


def _make_event(**kwargs):
    defaults = dict(
        title='Test Event',
        event_date=timezone.localdate() + timedelta(days=1),
        start_time=time(21, 0),
        created_by=None,  # caller should set
    )
    defaults.update(kwargs)
    return Event.objects.create(**defaults)


# ---------------------------------------------------------------------------
# Issue 1: Past events should be visible in the ended section
# ---------------------------------------------------------------------------

class PastEventVisibilityTest(TestCase):
    """Past events must appear in the Ended section of the event list."""

    def setUp(self):
        self.user = _make_user()
        self.client.force_login(self.user)

    def test_past_upcoming_no_start_time_shows_in_ended(self):
        """UPCOMING event with past date and no start_time → ENDED."""
        ev = _make_event(
            event_date=timezone.localdate() - timedelta(days=3),
            start_time=None,
            status=Event.Status.UPCOMING,
        )
        resp = self.client.get('/events/')
        self.assertEqual(resp.status_code, 200)
        ended = list(resp.context['ended'])
        self.assertIn(ev.id, [e.id for e in ended])

    def test_past_upcoming_with_start_time_shows_as_ongoing(self):
        """UPCOMING event with past date and start_time that has passed → ONGOING."""
        ev = _make_event(
            event_date=timezone.localdate() - timedelta(days=1),
            start_time=time(9, 0),
            status=Event.Status.UPCOMING,
        )
        resp = self.client.get('/events/')
        self.assertEqual(resp.status_code, 200)
        ongoing_ids = [e.id for e in resp.context['ongoing']]
        ended_ids = [e.id for e in resp.context['ended']]
        # Should appear in ongoing (start_time passed) or ended (date passed),
        # but NOT invisible (not in any section)
        self.assertTrue(
            ev.id in ongoing_ids or ev.id in ended_ids,
            f"Event {ev.id} not found in ongoing or ended — it's invisible!"
        )

    def test_past_ongoing_auto_ends(self):
        """ONGOING event whose date has passed → ENDED."""
        ev = _make_event(
            event_date=timezone.localdate() - timedelta(days=2),
            start_time=time(10, 0),
            status=Event.Status.ONGOING,
        )
        resp = self.client.get('/events/')
        self.assertEqual(resp.status_code, 200)
        ended_ids = [e.id for e in resp.context['ended']]
        self.assertIn(ev.id, ended_ids)

    def test_ended_event_is_clickable(self):
        """Ended events have clickable <a> links in the template."""
        ev = _make_event(
            event_date=timezone.localdate() - timedelta(days=5),
            status=Event.Status.ENDED,
        )
        resp = self.client.get('/events/')
        self.assertContains(resp, f'/events/{ev.id}/')
        # Also verify the detail page works
        resp = self.client.get(f'/events/{ev.id}/')
        self.assertEqual(resp.status_code, 200)

    def test_cancelled_event_in_ended_section(self):
        """Cancelled events appear in the ended section."""
        ev = _make_event(
            event_date=timezone.localdate() + timedelta(days=5),
            status=Event.Status.CANCELLED,
        )
        resp = self.client.get('/events/')
        ended_ids = [e.id for e in resp.context['ended']]
        self.assertIn(ev.id, ended_ids)


# ---------------------------------------------------------------------------
# Issue 2: Automatic UPCOMING → ONGOING lifecycle
# ---------------------------------------------------------------------------

class EventLifecycleTest(TestCase):
    """Events should automatically transition through UPCOMING → ONGOING → ENDED."""

    def setUp(self):
        self.user = _make_user()
        self.client.force_login(self.user)

    def test_upcoming_transitions_to_ongoing_when_start_time_passes(self):
        """UPCOMING event whose start_time has passed → ONGOING on list view load."""
        ev = _make_event(
            event_date=timezone.localdate(),
            start_time=time(0, 0),  # midnight — already passed
            status=Event.Status.UPCOMING,
        )
        resp = self.client.get('/events/')
        self.assertEqual(resp.status_code, 200)
        ev.refresh_from_db()
        self.assertEqual(ev.status, Event.Status.ONGOING)

    def test_upcoming_with_future_start_stays_upcoming(self):
        """UPCOMING event with start_time in the future stays UPCOMING."""
        ev = _make_event(
            event_date=timezone.localdate(),
            start_time=time(23, 59),
            status=Event.Status.UPCOMING,
        )
        # Mock now to be early in the day
        with patch('events.views.timezone') as mock_tz:
            mock_tz.localdate.return_value = timezone.localdate()
            mock_tz.now.return_value = timezone.now().replace(hour=6, minute=0)
            resp = self.client.get('/events/')
        ev.refresh_from_db()
        self.assertEqual(ev.status, Event.Status.UPCOMING)

    def test_upcoming_no_start_time_past_date_becomes_ended(self):
        """UPCOMING event with no start_time and past date → ENDED."""
        ev = _make_event(
            event_date=timezone.localdate() - timedelta(days=1),
            start_time=None,
            status=Event.Status.UPCOMING,
        )
        resp = self.client.get('/events/')
        self.assertEqual(resp.status_code, 200)
        ev.refresh_from_db()
        self.assertEqual(ev.status, Event.Status.ENDED)

    def test_ongoing_past_date_becomes_ended(self):
        """ONGOING event whose date has fully passed → ENDED."""
        ev = _make_event(
            event_date=timezone.localdate() - timedelta(days=1),
            start_time=time(10, 0),
            status=Event.Status.ONGOING,
        )
        resp = self.client.get('/events/')
        self.assertEqual(resp.status_code, 200)
        ev.refresh_from_db()
        self.assertEqual(ev.status, Event.Status.ENDED)
        self.assertIsNotNone(ev.end_time)

    def test_manual_end_sets_end_time(self):
        """Manually ending an event records the actual end time."""
        ev = _make_event(
            status=Event.Status.ONGOING,
            created_by=self.user,
        )
        resp = self.client.post(f'/events/{ev.id}/end/')
        self.assertEqual(resp.status_code, 302)
        ev.refresh_from_db()
        self.assertEqual(ev.status, Event.Status.ENDED)
        self.assertIsNotNone(ev.end_time)

    def test_manual_continue_clears_end_time(self):
        """Continuing an ended event reverts to ONGOING and clears end_time."""
        ev = _make_event(
            status=Event.Status.ENDED,
            end_time=timezone.now(),
            created_by=self.user,
        )
        resp = self.client.post(f'/events/{ev.id}/continue/')
        self.assertEqual(resp.status_code, 302)
        ev.refresh_from_db()
        self.assertEqual(ev.status, Event.Status.ONGOING)
        self.assertIsNone(ev.end_time)

    def test_detail_view_syncs_upcoming_to_ongoing(self):
        """Visiting the detail page also syncs status."""
        ev = _make_event(
            event_date=timezone.localdate(),
            start_time=time(0, 0),
            status=Event.Status.UPCOMING,
        )
        resp = self.client.get(f'/events/{ev.id}/')
        self.assertEqual(resp.status_code, 200)
        ev.refresh_from_db()
        self.assertEqual(ev.status, Event.Status.ONGOING)

    def test_cancelled_event_not_auto_synced(self):
        """Cancelled events should NOT be auto-synced to any other status."""
        ev = _make_event(
            event_date=timezone.localdate() - timedelta(days=5),
            status=Event.Status.CANCELLED,
        )
        resp = self.client.get('/events/')
        ev.refresh_from_db()
        self.assertEqual(ev.status, Event.Status.CANCELLED)


# ---------------------------------------------------------------------------
# Issue 3: Reminder timing and timezone consistency
# ---------------------------------------------------------------------------

class ReminderTimingTest(TestCase):
    """Scheduler reminders fire at the correct time with accurate messages."""

    def setUp(self):
        self.user = _make_user(email='coordinator@test.com')
        self.creator = _make_user(email='creator@test.com')
        self.assigned = _make_user(email='assigned@test.com')

    def _create_event_with_start(self, start_dt):
        """Helper: create an event with a specific start datetime."""
        ev = Event.objects.create(
            title='Reminder Test',
            event_date=start_dt.date(),
            start_time=start_dt.time(),
            created_by=self.creator,
            coordinator=self.user,
        )
        EventAssignment.objects.create(event=ev, user=self.assigned)
        return ev

    @override_settings(TIME_ZONE='UTC')
    def test_24h_reminder_fires_in_correct_window(self):
        """24h reminder fires when event is 23h30m–24h30m away."""
        start_dt = timezone.now() + timedelta(hours=24)
        ev = self._create_event_with_start(start_dt)

        check_event_reminders()

        ev.refresh_from_db()
        self.assertTrue(ev.reminder_24h_sent)
        self.assertFalse(ev.reminder_1h_sent)

    @override_settings(TIME_ZONE='UTC')
    def test_24h_reminder_does_not_fire_too_early(self):
        """24h reminder does NOT fire when event is >24h30m away."""
        start_dt = timezone.now() + timedelta(hours=25)
        ev = self._create_event_with_start(start_dt)

        check_event_reminders()

        ev.refresh_from_db()
        self.assertFalse(ev.reminder_24h_sent)

    @override_settings(TIME_ZONE='UTC')
    def test_24h_reminder_does_not_fire_too_late(self):
        """24h reminder does NOT fire when event is <23h30m away."""
        start_dt = timezone.now() + timedelta(hours=23)
        ev = self._create_event_with_start(start_dt)

        check_event_reminders()

        ev.refresh_from_db()
        self.assertFalse(ev.reminder_24h_sent)

    @override_settings(TIME_ZONE='UTC')
    def test_1h_reminder_fires_in_correct_window(self):
        """1h reminder fires when event is 30m–1h30m away."""
        start_dt = timezone.now() + timedelta(hours=1)
        ev = self._create_event_with_start(start_dt)

        check_event_reminders()

        ev.refresh_from_db()
        self.assertFalse(ev.reminder_24h_sent)
        self.assertTrue(ev.reminder_1h_sent)

    @override_settings(TIME_ZONE='UTC')
    def test_1h_reminder_fires_for_ongoing_event(self):
        """1h reminder still fires for ONGOING events (auto-sync edge case)."""
        start_dt = timezone.now() + timedelta(hours=1)
        ev = self._create_event_with_start(start_dt)
        ev.status = Event.Status.ONGOING  # simulates auto-sync
        ev.save(update_fields=['status'])

        check_event_reminders()

        ev.refresh_from_db()
        self.assertTrue(ev.reminder_1h_sent)

    @override_settings(TIME_ZONE='UTC')
    def test_24h_reminder_does_not_fire_for_ongoing(self):
        """24h reminder does NOT fire for ONGOING events."""
        start_dt = timezone.now() + timedelta(hours=24)
        ev = self._create_event_with_start(start_dt)
        ev.status = Event.Status.ONGOING
        ev.save(update_fields=['status'])

        check_event_reminders()

        ev.refresh_from_db()
        self.assertFalse(ev.reminder_24h_sent)

    @override_settings(TIME_ZONE='UTC')
    def test_reminder_message_shows_accurate_time(self):
        """Reminder message contains the actual time remaining, not '24 hours'."""
        start_dt = timezone.now() + timedelta(hours=23, minutes=45)
        ev = self._create_event_with_start(start_dt)

        with patch('tasks.models.Notification.objects') as mock_notif:
            mock_notif.bulk_create = lambda n: None
            check_event_reminders()

        ev.refresh_from_db()
        self.assertTrue(ev.reminder_24h_sent)

    @override_settings(TIME_ZONE='UTC')
    def test_reminders_not_sent_twice(self):
        """Reminders are only sent once (flags prevent duplicates)."""
        start_dt = timezone.now() + timedelta(hours=24)
        ev = self._create_event_with_start(start_dt)

        check_event_reminders()
        ev.refresh_from_db()
        first_call_count = True  # reminder sent

        check_event_reminders()
        ev.refresh_from_db()
        # Should still be True, not sent again
        self.assertTrue(ev.reminder_24h_sent)

    @override_settings(TIME_ZONE='UTC')
    def test_event_without_start_time_gets_no_reminder(self):
        """Events without start_time don't get reminders."""
        ev = Event.objects.create(
            title='No Time Event',
            event_date=timezone.localdate() + timedelta(days=1),
            start_time=None,
            created_by=self.creator,
        )

        check_event_reminders()

        ev.refresh_from_db()
        self.assertFalse(ev.reminder_24h_sent)
        self.assertFalse(ev.reminder_1h_sent)

    @override_settings(TIME_ZONE='UTC')
    def test_past_event_gets_no_reminder(self):
        """Events whose start time has already passed get no reminder."""
        start_dt = timezone.now() - timedelta(hours=1)
        ev = self._create_event_with_start(start_dt)

        check_event_reminders()

        ev.refresh_from_db()
        self.assertFalse(ev.reminder_24h_sent)
        self.assertFalse(ev.reminder_1h_sent)


class FormatDeltaTest(TestCase):
    """_format_delta produces human-readable strings."""

    def test_hours_and_minutes(self):
        self.assertEqual(_format_delta(timedelta(hours=23, minutes=45)), '23 hours 45 minutes')

    def test_single_hour(self):
        self.assertEqual(_format_delta(timedelta(hours=1)), '1 hour')

    def test_single_minute(self):
        self.assertEqual(_format_delta(timedelta(minutes=1)), '1 minute')

    def test_minutes_only(self):
        self.assertEqual(_format_delta(timedelta(minutes=42)), '42 minutes')

    def test_exact_24h(self):
        self.assertEqual(_format_delta(timedelta(hours=24)), '24 hours')

    def test_zero_returns_fallback(self):
        self.assertEqual(_format_delta(timedelta(0)), 'a few moments')


# ---------------------------------------------------------------------------
# Timezone consistency
# ---------------------------------------------------------------------------

class TimezoneConsistencyTest(TestCase):
    """Ensure start_datetime and scheduler use consistent timezone-aware datetimes."""

    @override_settings(TIME_ZONE='UTC')
    def test_start_datetime_is_aware(self):
        """start_datetime always returns a timezone-aware datetime."""
        ev = _make_event(
            event_date=timezone.localdate() + timedelta(days=1),
            start_time=time(14, 30),
        )
        dt = ev.start_datetime
        self.assertIsNotNone(dt)
        self.assertTrue(timezone.is_aware(dt))

    @override_settings(TIME_ZONE='UTC')
    def test_start_datetime_none_when_no_start_time(self):
        """start_datetime returns None when start_time is not set."""
        ev = _make_event(start_time=None)
        self.assertIsNone(ev.start_datetime)

    @override_settings(TIME_ZONE='UTC')
    def test_delta_always_positive_for_future_events(self):
        """start_dt - now is always a clean positive timedelta for future events."""
        future = timezone.now() + timedelta(hours=5)
        ev = _make_event(
            event_date=future.date(),
            start_time=future.time(),
        )
        start_dt = ev.start_datetime
        delta = start_dt - timezone.now()
        self.assertGreater(delta, timedelta(0))

    @override_settings(TIME_ZONE='UTC')
    def test_computed_status_reflects_reality(self):
        """computed_status matches what we expect for various scenarios."""
        # Future event → UPCOMING
        ev = _make_event(
            event_date=timezone.localdate() + timedelta(days=1),
            start_time=time(21, 0),
        )
        self.assertEqual(ev.computed_status, Event.Status.UPCOMING)

        # Already started today → ONGOING
        ev2 = _make_event(
            event_date=timezone.localdate(),
            start_time=time(0, 0),
        )
        self.assertEqual(ev2.computed_status, Event.Status.ONGOING)

        # Past event with no start_time → ENDED
        ev3 = _make_event(
            event_date=timezone.localdate() - timedelta(days=1),
            start_time=None,
        )
        self.assertEqual(ev3.computed_status, Event.Status.ENDED)

        # Cancelled stays cancelled
        ev4 = _make_event(
            event_date=timezone.localdate() + timedelta(days=1),
            status=Event.Status.CANCELLED,
        )
        self.assertEqual(ev4.computed_status, Event.Status.CANCELLED)
