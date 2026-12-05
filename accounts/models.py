from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """
    Custom user for The Winepress.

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
        return self.permissions.filter(kind=Permission.Kind.TASK_CREATE, active=True).unexpired().exists()

    @property
    def can_create_events(self):
        if self.role == self.Role.GUEST:
            return False
        if self.is_admin_role:
            return True
        return self.permissions.filter(kind=Permission.Kind.EVENT_CREATE, active=True).unexpired().exists()

    def can_edit_event(self, event):
        if self.role == self.Role.GUEST:
            return False
        if self.is_admin_role:
            return True
        if event.created_by_id == self.id or event.coordinator_id == self.id:
            return True
        return self.permissions.filter(
            kind=Permission.Kind.EVENT_EDIT, event=event, active=True,
        ).unexpired().exists()

    @property
    def can_manage_inventory(self):
        if self.role == self.Role.GUEST:
            return False
        if self.is_admin_role:
            return True
        return self.permissions.filter(kind=Permission.Kind.INVENTORY_UPLOAD, active=True).unexpired().exists()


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

    class Theme(models.TextChoices):
        GOLDEN = 'golden', 'Golden Hour'
        MIDNIGHT = 'midnight', 'Midnight'
        EMERALD = 'emerald', 'Emerald'
        ROYAL = 'royal', 'Royal'
        DAWN = 'dawn', 'Dawn'
        SUNSET = 'sunset', 'Sunset'
        PAPER = 'paper', 'Paper'

    class Gender(models.TextChoices):
        MALE = 'male', 'Male'
        FEMALE = 'female', 'Female'
        UNDISCLOSED = 'undisclosed', 'Prefer not to say'

    class MaritalStatus(models.TextChoices):
        SINGLE = 'single', 'Single'
        MARRIED = 'married', 'Married'
        ENGAGED = 'engaged', 'Engaged'
        UNDISCLOSED = 'undisclosed', 'Prefer not to say'

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='profile',
    )
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    theme = models.CharField(
        max_length=12, choices=Theme.choices, default=Theme.MIDNIGHT,
        help_text='App appearance — follows the account across devices.',
    )
    skills = models.JSONField(default=list, blank=True)
    bio = models.TextField(
        blank=True,
        help_text='A short "about you" for the team directory.',
    )
    location = models.CharField(
        max_length=120, blank=True,
        help_text='City / area, e.g. Ibadan',
    )
    experience_years = models.PositiveIntegerField(
        null=True, blank=True,
        help_text='Years of experience in media production.',
    )
    gear = models.CharField(
        max_length=255, blank=True,
        help_text='Gear you personally own / can bring to services, e.g. Sony A7III, Rode Wireless Go.',
    )
    date_of_birth = models.DateField(
        null=True, blank=True,
        help_text='Used for Admin records; never shown publicly.',
    )
    gender = models.CharField(
        max_length=12, choices=Gender.choices, blank=True, default='',
    )
    marital_status = models.CharField(
        max_length=12, choices=MaritalStatus.choices, blank=True, default='',
    )
    nationality = models.CharField(
        max_length=80, blank=True,
        help_text='e.g. Nigerian',
    )
    emergency_contact_name = models.CharField(max_length=120, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    notes = models.TextField(
        blank=True,
        help_text='Anything not covered by the skill checkboxes.',
    )

    def __str__(self):
        return f'Profile: {self.user}'

    def skill_labels(self):
        labels = dict(self.Skill.choices)
        return [labels.get(s, s) for s in self.skills]


class PermissionQuerySet(models.QuerySet):
    def unexpired(self):
        return self.filter(
            models.Q(expires_at__isnull=True) | models.Q(expires_at__gt=timezone.now())
        )


class Permission(models.Model):
    """
    A permission grant to a Member, beyond their base role.
    v1 supports two kinds:
      - inventory_upload: lets a Member manage inventory (normally Admin-only)
      - event_edit: lets a Member edit a *specific* event they wouldn't
        otherwise have access to (event FK added in Stage 4; for now we
        just store a free-text event reference/note)

    Auto-expiry (added later): a Permission can optionally carry an
    `expires_at`. Expired-but-still-`active=True` grants are treated as
    inactive everywhere a permission is checked (see `is_currently_active`
    and the `User.can_*` properties below), and a scheduled job
    (`accounts/scheduler.py`) periodically flips `active=False` on expired
    grants so the Audit Log and the member's permission list reflect reality
    without needing a manual revoke. Grants with no `expires_at` never expire,
    same as before.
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
    expires_at = models.DateTimeField(
        null=True, blank=True,
        help_text='Optional. If set, this permission is treated as inactive after this time, '
                   'and a background job will auto-revoke it. Leave blank for a permission that never expires.',
    )
    active = models.BooleanField(default=True)

    objects = PermissionQuerySet.as_manager()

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

    @property
    def is_expired(self):
        return bool(self.expires_at) and self.expires_at <= timezone.now()

    @property
    def is_currently_active(self):
        return self.active and not self.is_expired


class AuditLogEntry(models.Model):
    """
    Stage 8: expanded from the Stage 2 foundation (which only covered
    approvals/rejections/role changes/permission grants) to cover
    create/delete/cancel-level actions across every app. Still
    deliberately scoped to high-stakes actions, not *every* action
    (e.g. editing a task's description isn't logged) — per the v1
    "high-stakes actions only" decision.
    """

    class Category(models.TextChoices):
        MEMBER = 'member', 'Member'
        TASK = 'task', 'Task'
        EVENT = 'event', 'Event'
        INVENTORY = 'inventory', 'Inventory'
        SOP = 'sop', 'SOP'

    class Action(models.TextChoices):
        # Member / accounts (Stage 2)
        APPROVED = 'approved', 'Account Approved'
        REJECTED = 'rejected', 'Account Rejected'
        ROLE_CHANGED = 'role_changed', 'Role Changed'
        PERMISSION_GRANTED = 'permission_granted', 'Permission Granted'
        PERMISSION_REVOKED = 'permission_revoked', 'Permission Revoked'
        PERMISSION_EXPIRED = 'permission_expired', 'Permission Auto-Expired'
        ACCOUNT_DELETED = 'account_deleted', 'Account Deleted'
        # Tasks (Stage 8 addition)
        TASK_CREATED = 'task_created', 'Task Created'
        TASK_EDITED = 'task_edited', 'Task Edited'
        TASK_DELETED = 'task_deleted', 'Task Deleted'
        TASK_CANCELLED = 'task_cancelled', 'Task Cancelled'
        # Events (Stage 8 addition)
        EVENT_CREATED = 'event_created', 'Event Created'
        EVENT_EDITED = 'event_edited', 'Event Edited'
        EVENT_CANCELLED = 'event_cancelled', 'Event Cancelled'
        EVENT_DELETED = 'event_deleted', 'Event Deleted'
        # Inventory (Stage 8 addition)
        INVENTORY_ITEM_CREATED = 'inventory_item_created', 'Inventory Item Added'
        INVENTORY_ITEM_EDITED = 'inventory_item_edited', 'Inventory Item Edited'
        INVENTORY_ITEM_DELETED = 'inventory_item_deleted', 'Inventory Item Deleted'
        INVENTORY_CHECKED_OUT = 'inventory_checked_out', 'Item Checked Out'
        INVENTORY_CHECKED_IN = 'inventory_checked_in', 'Item Checked In'
        INVENTORY_STATUS_CHANGED = 'inventory_status_changed', 'Inventory Status Changed'
        DAMAGE_REPORT_FILED = 'damage_report_filed', 'Damage Report Filed'
        # SOP (Stage 8 addition)
        SOP_PAGE_CREATED = 'sop_page_created', 'SOP Page Created'
        SOP_PAGE_EDITED = 'sop_page_edited', 'SOP Page Edited'
        SOP_PAGE_DELETED = 'sop_page_deleted', 'SOP Page Deleted'
        SOP_CATEGORY_CREATED = 'sop_category_created', 'SOP Category Created'
        SOP_CATEGORY_DELETED = 'sop_category_deleted', 'SOP Category Deleted'

    # Which Category each Action belongs to, used for filtering in the UI.
    ACTION_CATEGORY = {
        Action.APPROVED: Category.MEMBER,
        Action.REJECTED: Category.MEMBER,
        Action.ROLE_CHANGED: Category.MEMBER,
        Action.PERMISSION_GRANTED: Category.MEMBER,
        Action.PERMISSION_REVOKED: Category.MEMBER,
        Action.PERMISSION_EXPIRED: Category.MEMBER,
        Action.ACCOUNT_DELETED: Category.MEMBER,
        Action.TASK_CREATED: Category.TASK,
        Action.TASK_EDITED: Category.TASK,
        Action.TASK_DELETED: Category.TASK,
        Action.TASK_CANCELLED: Category.TASK,
        Action.EVENT_CREATED: Category.EVENT,
        Action.EVENT_EDITED: Category.EVENT,
        Action.EVENT_CANCELLED: Category.EVENT,
        Action.EVENT_DELETED: Category.EVENT,
        Action.INVENTORY_ITEM_CREATED: Category.INVENTORY,
        Action.INVENTORY_ITEM_EDITED: Category.INVENTORY,
        Action.INVENTORY_ITEM_DELETED: Category.INVENTORY,
        Action.INVENTORY_CHECKED_OUT: Category.INVENTORY,
        Action.INVENTORY_CHECKED_IN: Category.INVENTORY,
        Action.INVENTORY_STATUS_CHANGED: Category.INVENTORY,
        Action.DAMAGE_REPORT_FILED: Category.INVENTORY,
        Action.SOP_PAGE_CREATED: Category.SOP,
        Action.SOP_PAGE_EDITED: Category.SOP,
        Action.SOP_PAGE_DELETED: Category.SOP,
        Action.SOP_CATEGORY_CREATED: Category.SOP,
        Action.SOP_CATEGORY_DELETED: Category.SOP,
    }

    actor = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='audit_actions',
        help_text='The user who performed this action.',
    )
    target_user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='audit_entries',
        help_text='The user this action was performed on, if applicable.',
    )
    action = models.CharField(max_length=30, choices=Action.choices)
    detail = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Audit log entries'

    def __str__(self):
        return f'{self.created_at:%Y-%m-%d %H:%M} — {self.get_action_display()} — {self.target_user}'

    @property
    def category(self):
        return self.ACTION_CATEGORY.get(self.action, self.Category.MEMBER)

    def get_category_display(self):
        return self.Category(self.category).label

    @classmethod
    def log(cls, actor, action, target_user=None, detail=''):
        """
        Convenience shortcut used by other apps (tasks/events/inventory/sop)
        so they don't need to import AuditLogEntry's full field set — just
        `AuditLogEntry.log(request.user, AuditLogEntry.Action.EVENT_CREATED, detail=event.title)`.
        """
        return cls.objects.create(actor=actor, action=action, target_user=target_user, detail=detail)
