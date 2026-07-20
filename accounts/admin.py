from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import AuditLogEntry, MemberProfile, Permission, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Admin config for the custom User model. A dedicated in-app
    approve/reject UI lands in Stage 2 (Member Directory & Permissions) —
    this is the fallback so Admins can approve/reject/assign roles from
    day one via /admin/.
    """

    list_display = (
        'email', 'username', 'first_name', 'last_name',
        'role', 'status', 'is_staff', 'created_at',
    )
    list_filter = ('role', 'status', 'is_staff', 'is_active')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    ordering = ('-created_at',)

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Threshing Floor', {'fields': ('role', 'status', 'phone_number')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Threshing Floor', {'fields': ('email', 'role', 'status', 'phone_number')}),
    )


@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'skill_labels')
    search_fields = ('user__email', 'user__first_name', 'user__last_name')


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ('user', 'kind', 'event_reference', 'active', 'granted_by', 'granted_at')
    list_filter = ('kind', 'active')
    search_fields = ('user__email',)


@admin.register(AuditLogEntry)
class AuditLogEntryAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'action', 'actor', 'target_user', 'detail')
    list_filter = ('action',)
    search_fields = ('actor__email', 'target_user__email', 'detail')
    ordering = ('-created_at',)
