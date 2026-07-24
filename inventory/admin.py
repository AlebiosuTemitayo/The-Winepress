from django.contrib import admin

from .models import (
    DamageReport,
    EquipmentCategory,
    EventEquipmentItem,
    InventoryAudit,
    InventoryAuditRow,
    InventoryHistory,
    InventoryItem,
)


@admin.register(EquipmentCategory)
class EquipmentCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_by', 'created_at')


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'status', 'added_by')
    list_filter = ('categories', 'status')
    search_fields = ('name', 'code', 'description')
    readonly_fields = ('code',)


@admin.register(InventoryHistory)
class InventoryHistoryAdmin(admin.ModelAdmin):
    list_display = ('item_name_snapshot', 'action', 'by_user', 'event', 'created_at')
    list_filter = ('action',)
    search_fields = ('item_name_snapshot', 'notes')
    ordering = ('-created_at',)

    def has_change_permission(self, request, obj=None):
        return False  # immutable log — visible in admin, not editable

    def has_delete_permission(self, request, obj=None):
        return False  # immutable log — not even a superuser should be able to erase history


@admin.register(EventEquipmentItem)
class EventEquipmentItemAdmin(admin.ModelAdmin):
    list_display = ('item', 'event', 'status', 'assigned_by', 'assigned_at')
    list_filter = ('status',)


class InventoryAuditRowInline(admin.TabularInline):
    model = InventoryAuditRow
    extra = 0


@admin.register(InventoryAudit)
class InventoryAuditAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'location', 'taken_by_name', 'created_by')
    inlines = [InventoryAuditRowInline]


@admin.register(DamageReport)
class DamageReportAdmin(admin.ModelAdmin):
    list_display = ('equipment_name', 'unit', 'date_occurred', 'reporter', 'filed_at')
    list_filter = ('unit',)
