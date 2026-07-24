from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user for Threshing Floor.

    Adds a role (Admin / Member / Guest) and an approval status so new
    registrations sit as "Pending" until an Admin approves them, per the
    v1 spec. Login is blocked for anyone who isn't Approved.
    """

    class Role(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        MEMBER = 'member', 'Member'
        GUEST = 'guest', 'Guest'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.GUEST,
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    phone_number = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Log in with email instead of username, but keep `username` around
    # since AbstractUser/Django admin expect it internally.
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_role_display()})'

    @property
    def is_pending(self):
        return self.status == self.Status.PENDING

    @property
    def is_approved(self):
        return self.status == self.Status.APPROVED

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    @property
    def can_create_tasks(self):
        if self.role == self.Role.GUEST:
            return False
        if self.is_admin_role:
            return True
        return self.permissions.filter(kind=Permission.Kind.TASK_CREATE, active=True).exists()

    @property
    def can_create_events(self):
        if self.role == self.Role.GUEST:
            return False
        if self.is_admin_role:
            return True
        return self.permissions.filter(kind=Permission.Kind.EVENT_CREATE, active=True).exists()

    def can_edit_event(self, event):
        if self.role == self.Role.GUEST:
            return False
        if self.is_admin_role:
            return True
        if event.created_by_id == self.id or event.coordinator_id == self.id:
            return True
        return self.permissions.filter(
            kind=Permission.Kind.EVENT_EDIT, event=event, active=True,
        ).exists()

    @property
    def can_manage_inventory(self):
        if self.role == self.Role.GUEST:
            return False
        if self.is_admin_role:
            return True
        return self.permissions.filter(kind=Permission.Kind.INVENTORY_UPLOAD, active=True).exists()


class MemberProfile(models.Model):
    """
    Extra profile info for a member, separate from the core User/auth
    fields. Created automatically (via signal) whenever a User is created.
    """

    class Skill(models.TextChoices):
        CAMERA = 'camera', 'Camera'
        AUDIO = 'audio', 'Audio'
        LIVESTREAM = 'livestream', 'Livestream'
        EDITING = 'editing', 'Editing'
        SETUP = 'setup', 'Setup'

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='profile',
    )
    skills = models.JSONField(default=list, blank=True)
    notes = models.TextField(
        blank=True,
        help_text='Anything not covered by the skill checkboxes.',
    )

    def __str__(self):
        return f'Profile: {self.user}'

    def skill_labels(self):
        labels = dict(self.Skill.choices)
        return [labels.get(s, s) for s in self.skills]


class Permission(models.Model):
    """
    A permission grant to a Member, beyond their base role.
    v1 supports two kinds:
      - inventory_upload: lets a Member manage inventory (normally Admin-only)
      - event_edit: lets a Member edit a *specific* event they wouldn't
        otherwise have access to (event FK added in Stage 4; for now we
        just store a free-text event reference/note)

    Auto-expiry is deferred to a later stage per the v1 plan — these are
    manually revoked for now.
    """

    class Kind(models.TextChoices):
        INVENTORY_UPLOAD = 'inventory_upload', 'Inventory Upload'
        EVENT_EDIT = 'event_edit', 'Temporary Event Edit'
        TASK_CREATE = 'task_create', 'Task Creation'
        EVENT_CREATE = 'event_create', 'Event Creation'

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='permissions',
    )
    kind = models.CharField(max_length=20, choices=Kind.choices)
    event = models.ForeignKey(
        'events.Event', on_delete=models.CASCADE, null=True, blank=True,
        related_name='edit_permissions',
        help_text='For Temporary Event Edit grants: which event this applies to.',
    )
    event_reference = models.CharField(
        max_length=255, blank=True,
        help_text='Fallback free-text label if no event was linked (legacy).',
    )
    granted_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='permissions_granted',
    )
    granted_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'kind', 'event', 'event_reference'],
                condition=models.Q(active=True),
                name='unique_active_permission_per_user_kind_event',
            ),
        ]

    def __str__(self):
        base = f'{self.user} — {self.get_kind_display()}'
        if self.event_reference:
            base += f' ({self.event_reference})'
        return base


class AuditLogEntry(models.Model):
    """
    Foundation for the full audit log (Stage 8 expands this to cover
    more actions). v1 only logs high-stakes actions: approvals,
    rejections, role changes, and permission grants/revokes.
    """

    class Action(models.TextChoices):
        APPROVED = 'approved', 'Account Approved'
        REJECTED = 'rejected', 'Account Rejected'
        ROLE_CHANGED = 'role_changed', 'Role Changed'
        PERMISSION_GRANTED = 'permission_granted', 'Permission Granted'
        PERMISSION_REVOKED = 'permission_revoked', 'Permission Revoked'

    actor = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='audit_actions',
        help_text='The Admin who performed this action.',
    )
    target_user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='audit_entries',
        help_text='The user this action was performed on.',
    )
    action = models.CharField(max_length=30, choices=Action.choices)
    detail = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Audit log entries'

    def __str__(self):
        return f'{self.created_at:%Y-%m-%d %H:%M} — {self.get_action_display()} — {self.target_user}'
