from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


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
