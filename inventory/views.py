import csv
import io

import qrcode
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from accounts.models import AuditLogEntry
from events.models import Event
from tasks.models import Notification

from .forms import (
    AddEventEquipmentForm,
    AuditRowForm,
    CategoryForm,
    CheckInForm,
    DamageReportForm,
    EventEquipmentMarkForm,
    InventoryAuditForm,
    InventoryItemForm,
    ManualCodeEntryForm,
)
from .models import (
    DamageReport,
    EquipmentCategory,
    EventEquipmentItem,
    InventoryAudit,
    InventoryAuditRow,
    InventoryHistory,
    InventoryItem,
)


def can_manage_inventory_check(user):
    if not (user.is_authenticated and user.status == user.Status.APPROVED and user.can_manage_inventory):
        raise PermissionDenied("You don't have permission to manage inventory.")
    return True


can_manage_inventory_required = user_passes_test(can_manage_inventory_check)


def can_file_damage_report_check(user):
    if not (user.is_authenticated and user.status == user.Status.APPROVED and user.role != user.Role.GUEST):
        raise PermissionDenied("You don't have permission to file a damage report.")
    return True


can_file_damage_report_required = user_passes_test(can_file_damage_report_check)


def _log(item, action, by_user=None, event=None, notes=''):
    InventoryHistory.objects.create(
        item=item, item_name_snapshot=item.name, action=action,
        by_user=by_user, event=event, notes=notes,
    )


@login_required
def inventory_list_view(request):
    items = InventoryItem.objects.all()
    category = request.GET.get('category')
    status = request.GET.get('status')
    if category:
        items = items.filter(categories__id=category).distinct()
    if status:
        items = items.filter(status=status)
    return render(request, 'inventory/inventory_list.html', {
        'items': items,
        'categories': EquipmentCategory.objects.all(),
        'status_choices': InventoryItem.Status.choices,
        'current_category': category or '',
        'current_status': status or '',
    })


@can_manage_inventory_required
def inventory_create_view(request):
    if request.method == 'POST':
        form = InventoryItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.added_by = request.user
            item.save()
            form.save_m2m()
            _log(item, InventoryHistory.Action.ADDED, by_user=request.user)
            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.INVENTORY_ITEM_CREATED,
                detail=item.name,
            )
            messages.success(request, f'"{item.name}" added to inventory. Its QR code is ready below.')
            return redirect('inventory:inventory_detail', item_id=item.id)
    else:
        form = InventoryItemForm()
    return render(request, 'inventory/inventory_form.html', {'form': form, 'mode': 'create'})


@can_manage_inventory_required
def inventory_edit_view(request, item_id):
    item = get_object_or_404(InventoryItem, id=item_id)
    if request.method == 'POST':
        old_status = item.status
        form = InventoryItemForm(request.POST, instance=item)
        if form.is_valid():
            updated_item = form.save()
            if updated_item.status != old_status:
                _log(
                    updated_item, InventoryHistory.Action.STATUS_CHANGED, by_user=request.user,
                    notes=f'{dict(InventoryItem.Status.choices).get(old_status, old_status)} → {updated_item.get_status_display()}',
                )
                AuditLogEntry.log(
                    request.user, AuditLogEntry.Action.INVENTORY_STATUS_CHANGED,
                    detail=f'{updated_item.name}: {dict(InventoryItem.Status.choices).get(old_status, old_status)} → {updated_item.get_status_display()}',
                )
            else:
                AuditLogEntry.log(
                    request.user, AuditLogEntry.Action.INVENTORY_ITEM_EDITED,
                    detail=updated_item.name,
                )
            messages.success(request, 'Item updated.')
            return redirect('inventory:inventory_detail', item_id=item.id)
    else:
        form = InventoryItemForm(instance=item)
    return render(request, 'inventory/inventory_form.html', {'form': form, 'mode': 'edit', 'item': item})


@can_manage_inventory_required
def inventory_delete_view(request, item_id):
    item = get_object_or_404(InventoryItem, id=item_id)
    has_history = item.history.exclude(action=InventoryHistory.Action.ADDED).exists()
    if request.method == 'POST':
        if has_history:
            messages.error(request, "This item has activity history and can't be deleted — mark it Lost instead if it's no longer usable.")
            return redirect('inventory:inventory_detail', item_id=item.id)
        name = item.name
        InventoryHistory.objects.filter(item=item).delete()  # only the "Added" entry, safe to clear
        item.delete()
        AuditLogEntry.log(
            request.user, AuditLogEntry.Action.INVENTORY_ITEM_DELETED,
            detail=name,
        )
        messages.info(request, f'"{name}" removed from inventory.')
        return redirect('inventory:inventory_list')
    return render(request, 'inventory/inventory_confirm_delete.html', {'item': item, 'has_history': has_history})


@login_required
def inventory_detail_view(request, item_id):
    item = get_object_or_404(InventoryItem, id=item_id)
    return render(request, 'inventory/inventory_detail.html', {
        'item': item,
        'history': item.history.select_related('by_user', 'event')[:50],
        'can_manage': request.user.can_manage_inventory,
    })


@login_required
def inventory_qr_image_view(request, item_id):
    item = get_object_or_404(InventoryItem, id=item_id)
    img = qrcode.make(item.code)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return HttpResponse(buf.getvalue(), content_type='image/png')


@can_manage_inventory_required
def inventory_scan_view(request):
    """Camera-based scan page, with a manual code-entry fallback."""
    manual_form = ManualCodeEntryForm()
    event_id = request.GET.get('event')
    event = get_object_or_404(Event, id=event_id) if event_id else None
    return render(request, 'inventory/scan.html', {'manual_form': manual_form, 'event': event})


@can_manage_inventory_required
def inventory_scan_result_view(request):
    """
    Reached either after a camera scan (JS redirects here with ?code=)
    or from the manual entry form (GET). Resolves the code and shows the
    right action (check out / check in), scoped to an event if provided.
    """
    code = (request.GET.get('code') or '').strip().upper()
    event_id = request.GET.get('event')
    event = get_object_or_404(Event, id=event_id) if event_id else None

    if request.method == 'POST':
        # manual entry form re-post
        form = ManualCodeEntryForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code'].strip().upper()
        else:
            return render(request, 'inventory/scan.html', {'manual_form': form, 'event': event})

    item = InventoryItem.objects.filter(code=code).first()
    if not item:
        messages.error(request, f'No item found with code "{code}". Check the code and try again.')
        redirect_url = reverse('inventory:scan')
        if event:
            redirect_url += f'?event={event.id}'
        return redirect(redirect_url)

    event_item = None
    if event:
        event_item = EventEquipmentItem.objects.filter(event=event, item=item).first()

    checkin_form = CheckInForm()
    return render(request, 'inventory/scan_result.html', {
        'item': item, 'event': event, 'event_item': event_item, 'checkin_form': checkin_form,
    })


@can_manage_inventory_required
def inventory_checkout_view(request, item_id):
    item = get_object_or_404(InventoryItem, id=item_id)
    if request.method == 'POST':
        if item.status != InventoryItem.Status.AVAILABLE:
            messages.error(request, f'"{item.name}" is not available to check out (currently {item.get_status_display()}).')
        else:
            item.status = InventoryItem.Status.CHECKED_OUT
            item.save()
            _log(item, InventoryHistory.Action.CHECKED_OUT, by_user=request.user)
            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.INVENTORY_CHECKED_OUT,
                detail=item.name,
            )
            messages.success(request, f'"{item.name}" checked out.')
    return redirect('inventory:inventory_detail', item_id=item.id)


@can_manage_inventory_required
def inventory_checkin_view(request, item_id):
    item = get_object_or_404(InventoryItem, id=item_id)
    if request.method == 'POST':
        form = CheckInForm(request.POST)
        if form.is_valid():
            condition = form.cleaned_data['condition']
            notes = form.cleaned_data['notes']
            if condition == 'good':
                item.status = InventoryItem.Status.AVAILABLE
            elif condition == 'damaged':
                item.status = InventoryItem.Status.DAMAGED
            else:
                item.status = InventoryItem.Status.LOST
            item.save()
            _log(item, InventoryHistory.Action.CHECKED_IN, by_user=request.user, notes=notes)
            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.INVENTORY_CHECKED_IN,
                detail=f'{item.name} ({item.get_status_display()})',
            )
            messages.success(request, f'"{item.name}" checked in as {item.get_status_display()}.')
    return redirect('inventory:inventory_detail', item_id=item.id)


@login_required
def inventory_history_view(request):
    entries = InventoryHistory.objects.select_related('item', 'by_user', 'event')[:200]
    return render(request, 'inventory/history.html', {'entries': entries})


# ---------------------------------------------------------------------------
# Event equipment sheet
# ---------------------------------------------------------------------------

def _can_manage_event_equipment(user, event):
    return user.can_edit_event(event) or user.can_manage_inventory


@login_required
def event_inventory_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    can_manage = _can_manage_event_equipment(request.user, event)
    equipment_items = event.equipment_items.select_related('item').all()

    discrepancies = [ei for ei in equipment_items if ei.status in (
        EventEquipmentItem.Status.MISSING, EventEquipmentItem.Status.DAMAGED,
    )]

    add_form = AddEventEquipmentForm(event=event) if can_manage else None
    mark_form = EventEquipmentMarkForm() if can_manage else None

    return render(request, 'inventory/event_inventory.html', {
        'event': event,
        'equipment_items': equipment_items,
        'discrepancies': discrepancies,
        'can_manage': can_manage,
        'add_form': add_form,
        'mark_form': mark_form,
    })


@login_required
def event_inventory_add_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if not _can_manage_event_equipment(request.user, event):
        raise PermissionDenied("You don't have permission to manage this event's equipment.")
    if request.method == 'POST':
        form = AddEventEquipmentForm(request.POST, event=event)
        if form.is_valid():
            item = form.cleaned_data['item']
            EventEquipmentItem.objects.create(event=event, item=item, assigned_by=request.user)
            _log(item, InventoryHistory.Action.EVENT_ASSIGNED, by_user=request.user, event=event)
            messages.success(request, f'"{item.name}" added to the equipment sheet.')
    return redirect('inventory:event_inventory', event_id=event.id)


@login_required
def event_inventory_mark_view(request, event_id, eei_id):
    event = get_object_or_404(Event, id=event_id)
    if not _can_manage_event_equipment(request.user, event):
        raise PermissionDenied("You don't have permission to manage this event's equipment.")
    eei = get_object_or_404(EventEquipmentItem, id=eei_id, event=event)
    if request.method == 'POST':
        form = EventEquipmentMarkForm(request.POST)
        if form.is_valid():
            new_status = form.cleaned_data['status']
            notes = form.cleaned_data['notes']
            eei.status = new_status
            if new_status == EventEquipmentItem.Status.TAKEN and not eei.taken_at:
                eei.taken_at = timezone.now()
            if new_status in (EventEquipmentItem.Status.RETURNED, EventEquipmentItem.Status.MISSING, EventEquipmentItem.Status.DAMAGED) and not eei.returned_at:
                eei.returned_at = timezone.now()
            eei.notes = notes
            eei.save()

            action_map = {
                EventEquipmentItem.Status.TAKEN: InventoryHistory.Action.EVENT_TAKEN,
                EventEquipmentItem.Status.RETURNED: InventoryHistory.Action.EVENT_RETURNED,
                EventEquipmentItem.Status.MISSING: InventoryHistory.Action.EVENT_MISSING,
                EventEquipmentItem.Status.DAMAGED: InventoryHistory.Action.EVENT_DAMAGED,
            }
            if new_status in action_map:
                _log(eei.item, action_map[new_status], by_user=request.user, event=event, notes=notes)

            # Keep the item's overall inventory status in sync with what happened at the event
            if new_status == EventEquipmentItem.Status.TAKEN:
                eei.item.status = InventoryItem.Status.CHECKED_OUT
                eei.item.save()
            elif new_status == EventEquipmentItem.Status.RETURNED:
                eei.item.status = InventoryItem.Status.AVAILABLE
                eei.item.save()
            elif new_status == EventEquipmentItem.Status.DAMAGED:
                eei.item.status = InventoryItem.Status.DAMAGED
                eei.item.save()
            elif new_status == EventEquipmentItem.Status.MISSING:
                eei.item.status = InventoryItem.Status.LOST
                eei.item.save()

            messages.success(request, f'"{eei.item.name}" marked {eei.get_status_display()}.')
    return redirect('inventory:event_inventory', event_id=event.id)


@login_required
def event_inventory_remove_view(request, event_id, eei_id):
    event = get_object_or_404(Event, id=event_id)
    if not _can_manage_event_equipment(request.user, event):
        raise PermissionDenied("You don't have permission to manage this event's equipment.")
    eei = get_object_or_404(EventEquipmentItem, id=eei_id, event=event)
    if request.method == 'POST':
        if eei.status != EventEquipmentItem.Status.ASSIGNED:
            messages.error(request, "Can't remove an item that's already been taken/returned — its history stays on record.")
        else:
            eei.delete()
            messages.info(request, 'Item removed from the equipment sheet.')
    return redirect('inventory:event_inventory', event_id=event.id)


def _notify_admins(message, link='', category='inventory'):
    from accounts.models import User
    admins = User.objects.filter(role=User.Role.ADMIN, status=User.Status.APPROVED)
    Notification.objects.bulk_create([
        Notification(recipient=admin, message=message, link=link, category=category) for admin in admins
    ])


# ---------------------------------------------------------------------------
# Categories (admin-editable)
# ---------------------------------------------------------------------------

@can_manage_inventory_required
def category_list_view(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.created_by = request.user
            try:
                category.save()
                messages.success(request, f'"{category.name}" added as a category.')
            except Exception:
                messages.error(request, f'"{form.cleaned_data["name"]}" already exists.')
            return redirect('inventory:category_list')
    else:
        form = CategoryForm()
    return render(request, 'inventory/category_list.html', {
        'categories': EquipmentCategory.objects.all(),
        'form': form,
    })


@can_manage_inventory_required
def category_delete_view(request, category_id):
    category = get_object_or_404(EquipmentCategory, id=category_id)
    if request.method == 'POST':
        name = category.name
        category.delete()
        messages.info(request, f'"{name}" category removed.')
    return redirect('inventory:category_list')


# ---------------------------------------------------------------------------
# Inventory audits ("Inventory Sheet")
# ---------------------------------------------------------------------------

@can_manage_inventory_required
def audit_list_view(request):
    audits = InventoryAudit.objects.select_related('created_by')
    return render(request, 'inventory/audit_list.html', {'audits': audits})


@can_manage_inventory_required
def audit_create_view(request):
    if request.method == 'POST':
        form = InventoryAuditForm(request.POST, initial={'taken_by_name': request.user.get_full_name() or request.user.email})
        if form.is_valid():
            audit = form.save(commit=False)
            audit.created_by = request.user
            audit.save()
            messages.success(request, f'"{audit.title}" started — fill in the sheet below.')
            return redirect('inventory:audit_detail', audit_id=audit.id)
    else:
        form = InventoryAuditForm(initial={'taken_by_name': request.user.get_full_name() or request.user.email, 'date': timezone.localdate()})
    return render(request, 'inventory/audit_form.html', {'form': form})


@can_manage_inventory_required
def audit_detail_view(request, audit_id):
    audit = get_object_or_404(InventoryAudit, id=audit_id)
    row_form = AuditRowForm()
    return render(request, 'inventory/audit_detail.html', {
        'audit': audit,
        'rows': audit.rows.all(),  # Meta.ordering = alphabetical by equipment_name
        'row_form': row_form,
    })


def _apply_audit_row(row, by_user):
    """Sync the linked item's live status to what the audit found (Q5 decision: audits update live status)."""
    if not row.item:
        return
    status_map = {
        InventoryAuditRow.State.GOOD: InventoryItem.Status.AVAILABLE,
        InventoryAuditRow.State.DAMAGED_WORKING: InventoryItem.Status.DAMAGED,
        InventoryAuditRow.State.DAMAGED_NOT_WORKING: InventoryItem.Status.DAMAGED,
        InventoryAuditRow.State.MISSING: InventoryItem.Status.LOST,
        InventoryAuditRow.State.LOST: InventoryItem.Status.LOST,
    }
    row.item.status = status_map.get(row.state, row.item.status)
    row.item.save()
    _log(row.item, InventoryHistory.Action.AUDITED, by_user=by_user, notes=f'{row.get_state_display()} ({row.audit.title})')


@can_manage_inventory_required
def audit_add_row_view(request, audit_id):
    audit = get_object_or_404(InventoryAudit, id=audit_id)
    if request.method == 'POST':
        form = AuditRowForm(request.POST)
        if form.is_valid():
            row = form.save(commit=False)
            row.audit = audit
            row.save()
            _apply_audit_row(row, request.user)
            messages.success(request, f'"{row.equipment_name}" added to the sheet.')
        else:
            messages.error(request, 'Please fix the errors below.')
    return redirect('inventory:audit_detail', audit_id=audit.id)


@can_manage_inventory_required
def audit_scan_view(request, audit_id):
    audit = get_object_or_404(InventoryAudit, id=audit_id)
    manual_form = ManualCodeEntryForm()
    return render(request, 'inventory/audit_scan.html', {'audit': audit, 'manual_form': manual_form})


@can_manage_inventory_required
def audit_scan_result_view(request, audit_id):
    audit = get_object_or_404(InventoryAudit, id=audit_id)
    code = (request.GET.get('code') or '').strip().upper()

    if request.method == 'POST':
        # Two-step: first the code is resolved (GET), then this POST carries state+description
        item_id = request.POST.get('item_id')
        item = get_object_or_404(InventoryItem, id=item_id)
        post_data = request.POST.copy()
        post_data['item'] = item.id
        post_data['equipment_name'] = item.name
        form = AuditRowForm(post_data)
        if form.is_valid():
            row, created = InventoryAuditRow.objects.get_or_create(
                audit=audit, item=item,
                defaults={'equipment_name': item.name, 'state': form.cleaned_data['state'], 'description': form.cleaned_data['description']},
            )
            if not created:
                row.state = form.cleaned_data['state']
                row.description = form.cleaned_data['description']
                row.save()
            _apply_audit_row(row, request.user)
            messages.success(request, f'"{item.name}" recorded on the sheet.')
            return redirect('inventory:audit_scan', audit_id=audit.id)
        return render(request, 'inventory/audit_scan_result.html', {'audit': audit, 'item': item, 'row_form': form})

    item = InventoryItem.objects.filter(code=code).first()
    if not item:
        messages.error(request, f'No item found with code "{code}".')
        return redirect('inventory:audit_scan', audit_id=audit.id)

    existing_row = audit.rows.filter(item=item).first()
    row_form = AuditRowForm(instance=existing_row) if existing_row else AuditRowForm(initial={'state': 'good'})
    return render(request, 'inventory/audit_scan_result.html', {'audit': audit, 'item': item, 'row_form': row_form})


@can_manage_inventory_required
def audit_download_csv_view(request, audit_id):
    audit = get_object_or_404(InventoryAudit, id=audit_id)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{audit.title.replace(" ", "_")}_{audit.date}.csv"'
    writer = csv.writer(response)
    writer.writerow(['Inventory Sheet:', audit.title])
    writer.writerow(['Date:', audit.date])
    writer.writerow(['Location:', audit.location])
    writer.writerow(['Taken by:', audit.taken_by_name])
    writer.writerow(['Description:', audit.description])
    writer.writerow([])
    writer.writerow(['S/N', 'Equipment', 'State', 'Description'])
    for i, row in enumerate(audit.rows.all(), start=1):
        writer.writerow([i, row.equipment_name, row.get_state_display(), row.description])
    return response


# ---------------------------------------------------------------------------
# Damage reports
# ---------------------------------------------------------------------------

@can_manage_inventory_required
def damage_report_list_view(request):
    reports = DamageReport.objects.select_related('reporter', 'item')
    return render(request, 'inventory/damage_report_list.html', {'reports': reports})


@can_file_damage_report_required
def damage_report_create_view(request):
    if request.method == 'POST':
        form = DamageReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter = request.user
            report.save()

            if report.item:
                report.item.status = InventoryItem.Status.DAMAGED
                report.item.save()
                _log(
                    report.item, InventoryHistory.Action.DAMAGE_REPORTED, by_user=request.user,
                    notes=report.description[:200],
                )

            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.DAMAGE_REPORT_FILED,
                detail=report.equipment_name,
            )

            link = reverse('inventory:damage_report_list')
            _notify_admins(
                f'Damage reported: {report.equipment_name} by {request.user.get_full_name() or request.user.email}',
                link=link, category='damage_report',
            )
            messages.success(request, 'Damage report filed. Thanks for letting us know.')
            if request.user.can_manage_inventory:
                return redirect('inventory:damage_report_list')
            elif report.item:
                return redirect('inventory:inventory_detail', item_id=report.item.id)
            else:
                return redirect('inventory:inventory_list')
    else:
        form = DamageReportForm(initial={'date_occurred': timezone.localdate()})
    return render(request, 'inventory/damage_report_form.html', {'form': form})
