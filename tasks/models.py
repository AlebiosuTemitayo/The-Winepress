from django.conf import settings
from django.db import models
from django.utils import timezone


class Task(models.Model):
    class Priority(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        URGENT = 'urgent', 'Urgent'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        ACCEPTED = 'accepted', 'Accepted'
        IN_PROGRESS = 'in_progress', 'In Progress'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)
    due_date = models.DateField(null=True, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name='tasks_created',
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='tasks_assigned',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def is_overdue(self):
        from django.utils import timezone
        return (
            self.due_date is not None
            and self.due_date < timezone.localdate()
            and self.status not in (self.Status.COMPLETED, self.Status.CANCELLED)
        )

    # Valid manual transitions a person can trigger from the UI.
    # (Admins/creator can also Cancel from most states — handled in the view.)
    NEXT_STATUS = {
        Status.PENDING: Status.ACCEPTED,
        Status.ACCEPTED: Status.IN_PROGRESS,
        Status.IN_PROGRESS: Status.COMPLETED,
    }

    NEXT_ACTION_LABEL = {
        Status.PENDING: 'Accept',
        Status.ACCEPTED: 'Start',
        Status.IN_PROGRESS: 'Complete',
    }


class TaskComment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'Comment by {self.author} on {self.task}'


class TaskAttachment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='attachments')
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    file = models.FileField(upload_to='task_attachments/%Y/%m/')
    original_name = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.original_name or self.file.name


class Notification(models.Model):
    """
    In-app notification, shared across every app (Stage 7 generalized this
    from a task-only notification into a full cross-app center).

    `link` is a generic fallback URL for notifications that aren't about a
    Task — used when `task` is blank, so other apps don't need a FK here
    to notify someone.
    """
    class Category(models.TextChoices):
        TASK = 'task', 'Task'
        EVENT = 'event', 'Event'
        INVENTORY = 'inventory', 'Inventory'
        DAMAGE_REPORT = 'damage_report', 'Damage Report'
        MEMBER = 'member', 'Member'
        SOP = 'sop', 'SOP'

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications',
    )
    message = models.CharField(max_length=255)
    category = models.CharField(max_length=15, choices=Category.choices, default=Category.TASK)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.recipient} — {self.message}'


class PushSubscription(models.Model):
    """
    Web Push subscription for a user's browser/device.
    Used to send real-time push notifications (event reminders,
    task alerts) that ring on the user's phone even when the
    app isn't open.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='push_subscriptions',
    )
    endpoint = models.URLField(max_length=500)
    p256dh = models.CharField(max_length=255, help_text='Subscription p256dh key')
    auth = models.CharField(max_length=255, help_text='Subscription auth secret')
    created_at = models.DateTimeField(auto_now_add=True)
    last_used = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['user', 'endpoint']

    def __str__(self):
        return f'Push sub for {self.user} ({self.endpoint[:50]}…)'

    def mark_used(self):
        self.last_used = timezone.now()
        self.save(update_fields=['last_used'])
