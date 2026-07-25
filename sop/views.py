from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import SOPCategoryForm, SOPPageForm
from .models import SOPCategory, SOPPage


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
            messages.success(request, f'"{page.title}" published.')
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
            messages.success(request, 'Page updated.')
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
            messages.info(request, f'"{category.name}" removed.')
    return redirect('sop:category_list')
