"""
Scheduled job that auto-revokes expired Permission grants. Mirrors the
pattern used in events/scheduler.py for event reminders — a real periodic
trigger via APScheduler, not a lazy on-request check, so a permission is
revoked close to its expiry time even if nobody happens to load a page
that would have noticed.
"""
from django.utils import timezone


def expire_permissions():
    from .models import AuditLogEntry, Permission

    now = timezone.now()
    expired = Permission.objects.filter(
        active=True,
        expires_at__isnull=False,
        expires_at__lte=now,
    ).select_related('user')

    for perm in expired:
        perm.active = False
        perm.save(update_fields=['active'])
        AuditLogEntry.log(
            actor=None,  # system action, not performed by a person
            action=AuditLogEntry.Action.PERMISSION_EXPIRED,
            target_user=perm.user,
            detail=perm.get_kind_display(),
        )
