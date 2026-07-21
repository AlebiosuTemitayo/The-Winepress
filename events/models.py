from django.conf import settings
from django.db import models


class Event(models.Model):
    class Status(models.TextChoices):
        UPCOMING = 'upcoming', 'Upcoming'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    event_date = models.DateField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.UPCOMING)

    coordinator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='events_coordinating',
        help_text='Automatically gets edit rights to this event.',
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name='events_created',
    )

    # Equipment tracking doesn't exist yet (Stage 5) — free-text placeholder for now.
    equipment_notes = models.TextField(
        blank=True,
        help_text='Free-text for now; will connect to real Inventory items in Stage 5.',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['event_date', 'created_at']

    def __str__(self):
        return f'{self.title} — {self.event_date}'

    @property
    def is_past(self):
        from django.utils import timezone
        return self.event_date < timezone.localdate()


class EventTimelineItem(models.Model):
    """
    Flexible timeline: the creator adds their own labeled items with a
    time each (e.g. "Arrival" 8:00am, "Sound Check" 8:30am, "Service
    Start" 10:00am, "Pack-up" 12:30pm) rather than a fixed set of stages.
    """
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='timeline_items')
    label = models.CharField(max_length=100)
    time = models.TimeField()
    notes = models.CharField(max_length=255, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['time', 'order']

    def __str__(self):
        return f'{self.label} @ {self.time} ({self.event})'


class EventAssignment(models.Model):
    """A member assigned to help with an event."""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='assignments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='event_assignments')
    note = models.CharField(max_length=255, blank=True, help_text='Their role for this event, e.g. "Camera 2"')
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['event', 'user'], name='unique_event_assignment'),
        ]
        ordering = ['assigned_at']

    def __str__(self):
        return f'{self.user} on {self.event}'
