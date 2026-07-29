from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.models import AuditLogEntry

from .forms import SOPCategoryForm, SOPPageForm
from .models import SOPCategory, SOPPage

User = get_user_model()


def _notify_everyone(message, link='', exclude=None):
    from tasks.models import Notification
    recipients = User.objects.filter(status=User.Status.APPROVED)
    if exclude:
        recipients = recipients.exclude(id=exclude.id)
    Notification.objects.bulk_create([
        Notification(recipient=user, message=message, link=link, category='sop') for user in recipients
    ])


def admin_required(view_func):
    def check(user):
        if not (user.is_authenticated and user.is_admin_role and user.is_approved):
            raise PermissionDenied('Admin access required to edit SOPs.')
        return True
    return user_passes_test(check)(view_func)


@login_required
def sop_home_view(request):
    categories = SOPCategory.objects.prefetch_related('pages')
    return render(request, 'sop/sop_home.html', {'categories': categories})


@login_required
def sop_page_detail_view(request, page_id):
    page = get_object_or_404(SOPPage.objects.select_related('category'), id=page_id)
    return render(request, 'sop/sop_page_detail.html', {'page': page})


@admin_required
def sop_page_create_view(request):
    if request.method == 'POST':
        form = SOPPageForm(request.POST)
        if form.is_valid():
            page = form.save(commit=False)
            page.created_by = request.user
            page.save()
            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.SOP_PAGE_CREATED,
                detail=page.title,
            )
            messages.success(request, f'"{page.title}" published.')
            _notify_everyone(
                f'New SOP page published: "{page.title}" ({page.category.name})',
                link=reverse('sop:page_detail', args=[page.id]), exclude=request.user,
            )
            return redirect('sop:page_detail', page_id=page.id)
    else:
        form = SOPPageForm()
    return render(request, 'sop/sop_page_form.html', {'form': form, 'mode': 'create'})


@admin_required
def sop_page_edit_view(request, page_id):
    page = get_object_or_404(SOPPage, id=page_id)
    if request.method == 'POST':
        form = SOPPageForm(request.POST, instance=page)
        if form.is_valid():
            updated = form.save(commit=False)
            updated.updated_by = request.user
            updated.save()
            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.SOP_PAGE_EDITED,
                detail=updated.title,
            )
            messages.success(request, 'Page updated.')
            _notify_everyone(
                f'SOP page updated: "{updated.title}" ({updated.category.name})',
                link=reverse('sop:page_detail', args=[updated.id]), exclude=request.user,
            )
            return redirect('sop:page_detail', page_id=page.id)
    else:
        form = SOPPageForm(instance=page)
    return render(request, 'sop/sop_page_form.html', {'form': form, 'mode': 'edit', 'page': page})


@admin_required
def sop_page_delete_view(request, page_id):
    page = get_object_or_404(SOPPage, id=page_id)
    if request.method == 'POST':
        title = page.title
        page.delete()
        AuditLogEntry.log(
            request.user, AuditLogEntry.Action.SOP_PAGE_DELETED,
            detail=title,
        )
        messages.info(request, f'"{title}" deleted.')
        return redirect('sop:home')
    return render(request, 'sop/sop_page_confirm_delete.html', {'page': page})


@admin_required
def sop_category_list_view(request):
    if request.method == 'POST':
        form = SOPCategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.created_by = request.user
            try:
                category.save()
                AuditLogEntry.log(
                    request.user, AuditLogEntry.Action.SOP_CATEGORY_CREATED,
                    detail=category.name,
                )
                messages.success(request, f'Category "{category.name}" added.')
            except Exception:
                messages.error(request, f'"{category.name}" already exists.')
        return redirect('sop:category_list')
    categories = SOPCategory.objects.prefetch_related('pages')
    form = SOPCategoryForm()
    return render(request, 'sop/sop_category_list.html', {'categories': categories, 'form': form})


@admin_required
def sop_category_delete_view(request, category_id):
    category = get_object_or_404(SOPCategory, id=category_id)
    if request.method == 'POST':
        if category.pages.exists():
            messages.error(request, f'"{category.name}" still has pages in it — move or delete those first.')
        else:
            category.delete()
            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.SOP_CATEGORY_DELETED,
                detail=category.name,
            )
            messages.info(request, f'"{category.name}" removed.')
    return redirect('sop:category_list')
