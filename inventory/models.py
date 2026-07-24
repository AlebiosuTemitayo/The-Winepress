import secrets

from django.conf import settings
from django.db import models


def generate_item_code():
    """Short, human-typeable code as a fallback for when scanning isn't possible."""
    return secrets.token_hex(4).upper()  # e.g. "A1B2C3D4"


class EquipmentCategory(models.Model):
    """
    Admin-editable category list (starts seeded with Camera/Audio/Livestream/
    Editing/Setup/Other, but Admins can add their own). An item can belong
    to more than one category.
    """
    name = models.CharField(max_length=50, unique=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Equipment categories'

    def __str__(self):
        return self.name


class InventoryItem(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        CHECKED_OUT = 'checked_out', 'Checked Out'
        MAINTENANCE = 'maintenance', 'Maintenance'
        DAMAGED = 'damaged', 'Damaged'
        LOST = 'lost', 'Lost'

    name = models.CharField(max_length=255)
    categories = models.ManyToManyField(EquipmentCategory, related_name='items', blank=True)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.AVAILABLE)
    code = models.CharField(max_length=20, unique=True, default=generate_item_code, editable=False)
    description = models.TextField(blank=True)

    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name='inventory_items_added',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.code})'

    def category_names(self):
        return ', '.join(self.categories.values_list('name', flat=True)) or '—'


class InventoryHistory(models.Model):
    """
    Immutable log — entries are only ever created, never edited or deleted,
    even if the item itself is later removed (hence SET_NULL + a name
    snapshot so the log entry still makes sense on its own).
    """
    class Action(models.TextChoices):
        ADDED = 'added', 'Added to inventory'
        CHECKED_OUT = 'checked_out', 'Checked out'
        CHECKED_IN = 'checked_in', 'Checked in'
        STATUS_CHANGED = 'status_changed', 'Status changed'
        EVENT_ASSIGNED = 'event_assigned', 'Assigned to event'
        EVENT_TAKEN = 'event_taken', 'Taken for event'
        EVENT_RETURNED = 'event_returned', 'Returned from event'
        EVENT_MISSING = 'event_missing', 'Reported missing after event'
        EVENT_DAMAGED = 'event_damaged', 'Reported damaged after event'
        REMOVED = 'removed', 'Removed from inventory'
        AUDITED = 'audited', 'Recorded in inventory audit'
        DAMAGE_REPORTED = 'damage_reported', 'Damage report filed'

    item = models.ForeignKey(
        InventoryItem, on_delete=models.SET_NULL, null=True,
        related_name='history',
    )
    item_name_snapshot = models.CharField(max_length=255)
    action = models.CharField(max_length=20, choices=Action.choices)
    by_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    event = models.ForeignKey('events.Event', on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Inventory history'

    def __str__(self):
        return f'{self.item_name_snapshot} — {self.get_action_display()}'

    def save(self, *args, **kwargs):
        if not self.item_name_snapshot and self.item_id:
            self.item_name_snapshot = self.item.name
        super().save(*args, **kwargs)


class EventEquipmentItem(models.Model):
    """
    One row on an event's inventory sheet: a piece of equipment assigned
    to that event, tracked through taken -> returned (or missing/damaged).
    """
    class Status(models.TextChoices):
        ASSIGNED = 'assigned', 'Assigned'
        TAKEN = 'taken', 'Taken'
        RETURNED = 'returned', 'Returned (Good)'
        MISSING = 'missing', 'Missing'
        DAMAGED = 'damaged', 'Damaged'

    event = models.ForeignKey('events.Event', on_delete=models.CASCADE, related_name='equipment_items')
    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name='event_assignments')
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ASSIGNED)
    notes = models.CharField(max_length=255, blank=True)

    assigned_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    assigned_at = models.DateTimeField(auto_now_add=True)
    taken_at = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['event', 'item'], name='unique_event_equipment_item'),
        ]
        ordering = ['item__name']

    def __str__(self):
        return f'{self.item} on {self.event} ({self.get_status_display()})'


class InventoryAudit(models.Model):
    """
    A full physical inventory count/audit session ('Inventory Sheet').
    Rows get filled in over time (via scan or manual entry) as the count
    happens; the whole thing is downloadable as a CSV.
    """
    title = models.CharField(max_length=255)
    date = models.DateField()
    description = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    taken_by_name = models.CharField(max_length=255, help_text="Name of the person taking this inventory.")

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f'{self.title} — {self.date}'


class InventoryAuditRow(models.Model):
    class State(models.TextChoices):
        GOOD = 'good', 'Good'
        DAMAGED_WORKING = 'damaged_working', 'Damaged (working)'
        DAMAGED_NOT_WORKING = 'damaged_not_working', 'Damaged (not working)'
        MISSING = 'missing', 'Missing'
        LOST = 'lost', 'Lost'

    audit = models.ForeignKey(InventoryAudit, on_delete=models.CASCADE, related_name='rows')
    item = models.ForeignKey(
        InventoryItem, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='audit_rows',
        help_text='Linked automatically when scanned or selected; blank if manually typed and not matched.',
    )
    equipment_name = models.CharField(max_length=255)
    state = models.CharField(max_length=25, choices=State.choices, default=State.GOOD)
    description = models.CharField(
        max_length=255, blank=True,
        help_text='Required unless state is Good.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['equipment_name']

    def __str__(self):
        return f'{self.equipment_name} — {self.get_state_display()} ({self.audit})'


class DamageReport(models.Model):
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    unit = models.CharField(max_length=100, blank=True, help_text='e.g. Camera Unit, Audio Unit')
    item = models.ForeignKey(
        InventoryItem, on_delete=models.SET_NULL, null=True, blank=True, related_name='damage_reports',
    )
    equipment_text = models.CharField(
        max_length=255, blank=True,
        help_text="Free-text equipment name if it isn't in the catalog.",
    )
    date_occurred = models.DateField()
    time_occurred = models.TimeField(null=True, blank=True)
    description = models.TextField()
    filed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-filed_at']

    def __str__(self):
        name = self.item.name if self.item else self.equipment_text
        return f'Damage: {name} — {self.date_occurred}'

    @property
    def equipment_name(self):
        return self.item.name if self.item else self.equipment_text
