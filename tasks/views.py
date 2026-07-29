from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.models import AuditLogEntry

from .forms import TaskAttachmentForm, TaskCommentForm, TaskForm
from .models import Notification, Task


def can_create_tasks_check(user):
    if not (user.is_authenticated and user.status == user.Status.APPROVED and user.can_create_tasks):
        raise PermissionDenied("You don't have permission to create tasks.")
    return True


can_create_tasks_required = user_passes_test(can_create_tasks_check)


def notify(recipient, message, task=None):
    if recipient is None:
        return
    Notification.objects.create(recipient=recipient, message=message, task=task)


@login_required
def task_list_view(request):
    tasks = Task.objects.select_related('created_by', 'assigned_to')

    status = request.GET.get('status')
    if status:
        tasks = tasks.filter(status=status)

    mine = request.GET.get('mine')
    if mine:
        tasks = tasks.filter(assigned_to=request.user)

    return render(request, 'tasks/task_list.html', {
        'tasks': tasks,
        'status_choices': Task.Status.choices,
        'current_status': status or '',
        'mine': mine,
    })


@login_required
def task_move_view(request, task_id):
    """
    Backs the Kanban board's drag-and-drop: sets a task's status directly to
    whichever column it was dropped on (unlike task_advance_status_view,
    which only steps to the *next* status). Same permission rule as
    advancing — assignee or Admin only. Cancelled isn't a droppable column
    (it's excluded from the board), so this never sets Cancelled.
    """
    from django.http import JsonResponse

    task = get_object_or_404(Task, id=task_id)
    is_assignee = task.assigned_to_id == request.user.id
    if not (is_assignee or request.user.is_admin_role):
        return JsonResponse({'ok': False, 'error': "You can't move this task."}, status=403)

    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'POST required.'}, status=405)

    new_status = request.POST.get('status')
    valid_statuses = {v for v, _ in Task.Status.choices if v != Task.Status.CANCELLED}
    if new_status not in valid_statuses:
        return JsonResponse({'ok': False, 'error': 'Invalid status.'}, status=400)

    if new_status != task.status:
        task.status = new_status
        task.save(update_fields=['status'])
        if task.created_by and task.created_by_id != request.user.id:
            notify(task.created_by, f'"{task.title}" is now {task.get_status_display()}', task)

    return JsonResponse({'ok': True, 'status': task.status, 'status_label': task.get_status_display()})


@login_required
def task_kanban_view(request):
    columns = []
    all_tasks = Task.objects.select_related('created_by', 'assigned_to')
    for task in all_tasks:
        task.can_move = task.assigned_to_id == request.user.id or request.user.is_admin_role
    for value, label in Task.Status.choices:
        if value == Task.Status.CANCELLED:
            continue  # cancelled tasks stay out of the board, visible in list view
        columns.append({
            'value': value,
            'label': label,
            'tasks': [t for t in all_tasks if t.status == value],
        })
    return render(request, 'tasks/task_kanban.html', {'columns': columns})


@can_create_tasks_required
def task_create_view(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            task.save()
            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.TASK_CREATED,
                detail=task.title,
            )
            if task.assigned_to:
                notify(task.assigned_to, f'You were assigned a new task: "{task.title}"', task)
            messages.success(request, f'Task "{task.title}" created.')
            return redirect('tasks:task_detail', task_id=task.id)
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'mode': 'create'})


def _can_edit_task(user, task):
    return user.is_admin_role or task.created_by_id == user.id


@login_required
def task_edit_view(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if not _can_edit_task(request.user, task):
        raise PermissionDenied("Only the task creator or an Admin can edit this task.")

    old_assignee = task.assigned_to

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            task = form.save()
            AuditLogEntry.log(
                request.user, AuditLogEntry.Action.TASK_EDITED,
                detail=task.title,
            )
            if task.assigned_to and task.assigned_to != old_assignee:
                notify(task.assigned_to, f'You were assigned a task: "{task.title}"', task)
            messages.success(request, 'Task updated.')
            return redirect('tasks:task_detail', task_id=task.id)
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'mode': 'edit', 'task': task})


@login_required
def task_delete_view(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if not _can_edit_task(request.user, task):
        raise PermissionDenied("Only the task creator or an Admin can delete this task.")
    if request.method == 'POST':
        title = task.title
        task.delete()
        AuditLogEntry.log(
            request.user, AuditLogEntry.Action.TASK_DELETED,
            detail=title,
        )
        messages.info(request, f'Task "{title}" deleted.')
        return redirect('tasks:task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


@login_required
def task_detail_view(request, task_id):
    task = get_object_or_404(Task.objects.select_related('created_by', 'assigned_to'), id=task_id)
    comment_form = TaskCommentForm()
    attachment_form = TaskAttachmentForm()

    can_comment = request.user.status == request.user.Status.APPROVED and request.user.role != request.user.Role.GUEST
    can_manage = _can_edit_task(request.user, task)
    is_assignee = task.assigned_to_id == request.user.id
    can_advance_status = is_assignee or request.user.is_admin_role
    can_cancel = can_manage and task.status not in (Task.Status.COMPLETED, Task.Status.CANCELLED)

    next_status = Task.NEXT_STATUS.get(task.status)
    next_label = Task.NEXT_ACTION_LABEL.get(task.status)

    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'comment_form': comment_form,
        'attachment_form': attachment_form,
        'can_comment': can_comment,
        'can_manage': can_manage,
        'can_advance_status': can_advance_status,
        'can_cancel': can_cancel,
        'next_status': next_status,
        'next_label': next_label,
    })


@login_required
def task_advance_status_view(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    is_assignee = task.assigned_to_id == request.user.id
    if not (is_assignee or request.user.is_admin_role):
        raise PermissionDenied('Only the assignee or an Admin can update this task\'s status.')

    if request.method == 'POST':
        next_status = Task.NEXT_STATUS.get(task.status)
        if next_status:
            task.status = next_status
            task.save()
            if task.created_by and task.created_by_id != request.user.id:
                notify(task.created_by, f'"{task.title}" is now {task.get_status_display()}', task)
            messages.success(request, f'Task marked {task.get_status_display()}.')
    return redirect('tasks:task_detail', task_id=task.id)


@login_required
def task_cancel_view(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if not _can_edit_task(request.user, task):
        raise PermissionDenied('Only the task creator or an Admin can cancel this task.')
    if request.method == 'POST':
        task.status = Task.Status.CANCELLED
        task.save()
        AuditLogEntry.log(
            request.user, AuditLogEntry.Action.TASK_CANCELLED,
            detail=task.title,
        )
        if task.assigned_to and task.assigned_to_id != request.user.id:
            notify(task.assigned_to, f'"{task.title}" was cancelled', task)
        messages.info(request, 'Task cancelled.')
    return redirect('tasks:task_detail', task_id=task.id)


@login_required
def task_add_comment_view(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.user.role == request.user.Role.GUEST:
        raise PermissionDenied('Guests cannot comment on tasks.')
    if request.method == 'POST':
        form = TaskCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()
            for person in {task.created_by, task.assigned_to}:
                if person and person.id != request.user.id:
                    notify(person, f'{request.user.get_full_name() or request.user.email} commented on "{task.title}"', task)
    return redirect('tasks:task_detail', task_id=task.id)


@login_required
def task_add_attachment_view(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.user.role == request.user.Role.GUEST:
        raise PermissionDenied('Guests cannot upload attachments.')
    if request.method == 'POST':
        form = TaskAttachmentForm(request.POST, request.FILES)
        if form.is_valid():
            attachment = form.save(commit=False)
            attachment.task = task
            attachment.uploaded_by = request.user
            attachment.original_name = request.FILES['file'].name
            attachment.save()
            messages.success(request, 'Attachment uploaded.')
    return redirect('tasks:task_detail', task_id=task.id)


@login_required
def notifications_view(request):
    notifications = request.user.notifications.select_related('task')[:50]
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, 'tasks/notifications.html', {'notifications': notifications})
