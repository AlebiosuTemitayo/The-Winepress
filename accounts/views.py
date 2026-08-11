from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import (
    ApprovalForm,
    EmailLoginForm,
    GrantPermissionForm,
    MemberProfileForm,
    RegisterForm,
    RoleChangeForm,
    UserNameForm,
)
from .models import AuditLogEntry, MemberProfile, Permission

User = get_user_model()


def _notify(recipient, message, link='', category='member'):
    if recipient is None:
        return
    from tasks.models import Notification
    Notification.objects.create(recipient=recipient, message=message, link=link, category=category)


def _notify_admins(message, link='', category='member'):
    from tasks.models import Notification
    admins = User.objects.filter(role=User.Role.ADMIN, status=User.Status.APPROVED)
    Notification.objects.bulk_create([
        Notification(recipient=admin, message=message, link=link, category=category) for admin in admins
    ])


def admin_required(view_func):
    """Only Approved Admins may pass; everyone else gets a 403."""
    def check(user):
        if not (user.is_authenticated and user.is_admin_role and user.is_approved):
            raise PermissionDenied('Admin access required.')
        return True
    return user_passes_test(check)(view_func)


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            new_user = form.save()
            _notify_admins(
                f'{new_user.get_full_name() or new_user.email} registered and is awaiting approval',
                link=reverse('accounts:pending_review'),
            )
            messages.success(
                request,
                "Account created. It's now pending Admin approval — "
                "you'll be able to log in once it's approved.",
            )
            return redirect('accounts:login')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = EmailLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password, email=email)

            if user is None:
                form.add_error(None, 'Incorrect email or password.')
            elif user.status == User.Status.PENDING:
                form.add_error(None, 'Your account is still pending Admin approval.')
            elif user.status == User.Status.REJECTED:
                form.add_error(None, 'This account has not been approved. Contact an Admin.')
            else:
                login(request, user)
                next_url = request.GET.get('next') or reverse('dashboard')
                return redirect(next_url)
    else:
        form = EmailLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You've been logged out.")
    return redirect('accounts:login')


def _build_output_chart(weeks=8):
    """Weekly content-output series for the dashboard glow chart.

    Maps what the system actually tracks onto the team's content pipeline:
      edited     = tasks completed that week (media work finished)
      recordings = events held that week (service recordings)
      activity   = audit-log actions that week (team actions)
    """
    from datetime import datetime, timedelta, time as dt_time

    from django.utils import timezone

    from events.models import Event
    from tasks.models import Task

    today = timezone.localdate()
    buckets = []
    for i in range(weeks - 1, -1, -1):
        end = today - timedelta(days=i * 7)              # last day of the bucket (for labels)
        start = timezone.make_aware(datetime.combine(end - timedelta(days=6), dt_time.min))
        stop = timezone.make_aware(datetime.combine(end + timedelta(days=1), dt_time.min))
        buckets.append((start, stop, end))

    def count(qs, field, lo, hi):
        return qs.filter(**{f'{field}__gte': lo, f'{field}__lt': hi}).count()

    completed_tasks = Task.objects.filter(status=Task.Status.COMPLETED)
    held_events = Event.objects.filter(status=Event.Status.COMPLETED)
    audit = AuditLogEntry.objects.all()

    edited = [count(completed_tasks, 'updated_at', lo, hi) for lo, hi, _ in buckets]
    recordings = [count(held_events, 'event_date', lo, hi) for lo, hi, _ in buckets]
    activity = [count(audit, 'created_at', lo, hi) for lo, hi, _ in buckets]

    labels = [end.strftime('%b %d') for _, _, end in buckets]
    return _render_chart(labels, [
        ('edited', 'Videos edited', '#d99a2b', edited),
        ('recordings', 'Service recordings', '#1e7a5f', recordings),
        ('activity', 'Team actions', '#2f7fb8', activity),
    ])


def _render_chart(labels, series):
    W, H, PAD_T, PAD_B, PAD_X = 640.0, 230.0, 20.0, 22.0, 12.0
    n = len(labels)
    all_values = [v for _, _, _, v in series]
    max_v = max([max(values) for values in all_values] + [1])

    def x(i):
        return PAD_X + i * ((W - 2 * PAD_X) / max(n - 1, 1))

    def y(v):
        return H - PAD_B - (v / max_v) * (H - PAD_T - PAD_B)

    out = []
    for key, label, color, values in series:
        pts = [{'x': round(x(i), 1), 'y': round(y(v), 1), 'v': v} for i, v in enumerate(values)]
        line = 'M ' + ' L '.join(f"{p['x']},{p['y']}" for p in pts)
        area = line + f" L {pts[-1]['x']},{H - PAD_B:.1f} L {pts[0]['x']},{H - PAD_B:.1f} Z"
        out.append({
            'key': key, 'label': label, 'color': color, 'values': values,
            'line': line, 'area': area, 'points': pts,
        })
    gridlines = [round(H - PAD_B - (f / 100) * (H - PAD_T - PAD_B), 1) for f in (0, 25, 50, 75, 100)]
    ticks = [{'x': round(x(i), 1), 'label': labels[i]} for i in range(n)]
    return {'labels': labels, 'series': out, 'max': max_v, 'gridlines': gridlines, 'ticks': ticks}


@login_required
def dashboard_view(request):
    from django.utils import timezone

    from events.models import Event
    from tasks.models import Task

    my_tasks = Task.objects.filter(assigned_to=request.user).exclude(status=Task.Status.CANCELLED)
    task_counts = {
        'pending': my_tasks.filter(status=Task.Status.PENDING).count(),
        'accepted': my_tasks.filter(status=Task.Status.ACCEPTED).count(),
        'in_progress': my_tasks.filter(status=Task.Status.IN_PROGRESS).count(),
        'completed': my_tasks.filter(status=Task.Status.COMPLETED).count(),
    }
    open_tasks_count = task_counts['pending'] + task_counts['accepted'] + task_counts['in_progress']

    upcoming_events = Event.objects.filter(
        event_date__gte=timezone.now().date(), status=Event.Status.UPCOMING,
    ).order_by('event_date')[:5]
    upcoming_events_count = Event.objects.filter(
        event_date__gte=timezone.now().date(), status=Event.Status.UPCOMING,
    ).count()

    # Team by media role, derived from MemberProfile skills.
    role_labels = {'camera': 'Camera', 'audio': 'Sound', 'livestream': 'Streaming', 'editing': 'Editing', 'setup': 'Setup'}
    role_icons = {'camera': 'photo_camera', 'audio': 'graphic_eq', 'livestream': 'podcasts', 'editing': 'movie_edit', 'setup': 'handyman'}
    role_order = ['camera', 'audio', 'livestream', 'editing', 'setup']
    by_role = {r: [] for r in role_order}
    done = {Task.Status.COMPLETED, Task.Status.CANCELLED}
    profiles = MemberProfile.objects.select_related('user').filter(user__status=User.Status.APPROVED)
    for profile in profiles:
        for skill in profile.skills:
            if skill not in by_role:
                continue
            open_for = Task.objects.filter(assigned_to=profile.user).exclude(status__in=done).count()
            name = profile.user.get_full_name() or profile.user.email
            by_role[skill].append({
                'name': name,
                'initials': ''.join(p[0] for p in name.split()[:2]).upper() or '?',
                'id': profile.user.id,
                'open_tasks': open_for,
            })
    team_by_role = [
        {'key': r, 'label': role_labels[r], 'icon': role_icons[r],
         'members': by_role[r][:4], 'count': len(by_role[r])}
        for r in role_order
    ]

    # Availability: who's assigned to each upcoming service.
    availability = []
    for ev in upcoming_events[:4]:
        assignments = ev.assignments.select_related('user').all()
        availability.append({
            'event': ev,
            'assignments': [
                {'name': (a.user.get_full_name() or a.user.email) if a.user else 'Removed user',
                 'note': a.note, 'id': a.user_id}
                for a in assignments
            ],
            'count': assignments.count(),
        })

    # Upload / editing pipeline: most recently touched tasks.
    pipeline_tasks = Task.objects.select_related('assigned_to').order_by('-updated_at')[:6]

    recent_activity = AuditLogEntry.objects.select_related('actor', 'target_user')[:6]

    context = {
        'task_counts': task_counts,
        'open_tasks_count': open_tasks_count,
        'upcoming_events': upcoming_events,
        'upcoming_events_count': upcoming_events_count,
        'recent_activity': recent_activity,
        'team_by_role': team_by_role,
        'availability': availability,
        'pipeline_tasks': pipeline_tasks,
        'members_count': User.objects.filter(status=User.Status.APPROVED).count(),
        'chart': _build_output_chart(),
    }
    if request.user.is_admin_role:
        context['pending_approvals_count'] = User.objects.filter(status=User.Status.PENDING).count()

    return render(request, 'accounts/dashboard.html', context)


@login_required
def directory_view(request):
    members = (
        User.objects.filter(status=User.Status.APPROVED)
        .select_related('profile')
        .order_by('first_name', 'last_name')
    )
    return render(request, 'accounts/directory.html', {'members': members})


@login_required
def set_theme_view(request):
    """
    Persists the signed-in user's chosen theme on their account so it
    follows them across devices. This is a one-field, idempotent
    preference write, and the picker JS sends it with the CSRF token
    like every other POST in the app.
    """
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'POST only.'}, status=405)

    theme = request.POST.get('theme', '')
    valid = {value for value, _ in MemberProfile.Theme.choices}
    if theme not in valid:
        return JsonResponse({'ok': False, 'error': 'Unknown theme.'}, status=400)

    profile = request.user.profile
    profile.theme = theme
    profile.save(update_fields=['theme'])
    return JsonResponse({'ok': True})


@login_required
def profile_edit_view(request):
    profile = request.user.profile

    # Real per-member stats for the profile header — computed from the same
    # models the reports use, so the numbers always match the rest of the app.
    from events.models import EventAssignment, EventAttendance
    from tasks.models import Task

    done = {Task.Status.COMPLETED, Task.Status.CANCELLED}
    stats = {
        'tasks_completed': Task.objects.filter(
            assigned_to=request.user, status=Task.Status.COMPLETED,
        ).count(),
        'open_tasks': Task.objects.filter(assigned_to=request.user).exclude(status__in=done).count(),
        'events_attended': EventAttendance.objects.filter(user=request.user).count(),
        'events_assigned': EventAssignment.objects.filter(user=request.user).count(),
        'member_since': request.user.date_joined,
    }

    if request.method == 'POST':
        name_form = UserNameForm(request.POST, instance=request.user)
        form = MemberProfileForm(request.POST, request.FILES, instance=profile)
        if name_form.is_valid() and form.is_valid():
            name_form.save()
            form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:profile_edit')
    else:
        name_form = UserNameForm(instance=request.user)
        form = MemberProfileForm(instance=profile)
    return render(request, 'accounts/profile_edit.html', {
        'form': form, 'name_form': name_form, 'profile': profile, 'stats': stats,
    })


@admin_required
def pending_review_view(request):
    pending_users = User.objects.filter(status=User.Status.PENDING).order_by('created_at')

    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        action = request.POST.get('action')
        target = get_object_or_404(User, id=user_id, status=User.Status.PENDING)
        form = ApprovalForm(request.POST)

        if form.is_valid():
            role = form.cleaned_data['role']
            if action == 'approve':
                target.status = User.Status.APPROVED
                target.role = role
                target.save()
                AuditLogEntry.objects.create(
                    actor=request.user, target_user=target,
                    action=AuditLogEntry.Action.APPROVED,
                    detail=f'Approved as {target.get_role_display()}',
                )
                messages.success(request, f'{target.get_full_name() or target.email} approved as {target.get_role_display()}.')
                _notify(target, f'Your account was approved as {target.get_role_display()}. Welcome!', link=reverse('dashboard'))
            elif action == 'reject':
                target.status = User.Status.REJECTED
                target.save()
                AuditLogEntry.objects.create(
                    actor=request.user, target_user=target,
                    action=AuditLogEntry.Action.REJECTED,
                )
                messages.info(request, f'{target.get_full_name() or target.email} was rejected.')
        return redirect('accounts:pending_review')

    forms_by_user = {u.id: ApprovalForm(initial={'role': User.Role.MEMBER}) for u in pending_users}
    pending_with_forms = [(u, forms_by_user[u.id]) for u in pending_users]
    return render(request, 'accounts/pending_review.html', {
        'pending_users': pending_users,
        'pending_with_forms': pending_with_forms,
    })


@admin_required
def member_management_view(request):
    members = User.objects.filter(status=User.Status.APPROVED).order_by('first_name', 'last_name')

    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        target = get_object_or_404(User, id=user_id, status=User.Status.APPROVED)
        form = RoleChangeForm(request.POST)
        if form.is_valid():
            new_role = form.cleaned_data['role']
            if target == request.user and new_role != User.Role.ADMIN:
                messages.error(
                    request,
                    "You can't remove your own Admin role — ask another Admin to do this, "
                    "or use the Django admin panel directly if you're the only one.",
                )
                return redirect('accounts:member_management')

            old_role = target.get_role_display()
            target.role = new_role
            target.save()
            AuditLogEntry.objects.create(
                actor=request.user, target_user=target,
                action=AuditLogEntry.Action.ROLE_CHANGED,
                detail=f'{old_role} → {target.get_role_display()}',
            )
            messages.success(request, f"{target.get_full_name() or target.email}'s role updated to {target.get_role_display()}.")
            if target != request.user:
                _notify(target, f'Your role was changed to {target.get_role_display()}.', link=reverse('dashboard'))
        return redirect('accounts:member_management')

    role_forms = {u.id: RoleChangeForm(initial={'role': u.role}) for u in members}
    members_with_forms = [(u, role_forms[u.id]) for u in members]
    return render(request, 'accounts/member_management.html', {
        'members': members,
        'members_with_forms': members_with_forms,
    })


@admin_required
def member_delete_view(request, user_id):
    target = get_object_or_404(User, id=user_id)

    if target == request.user:
        messages.error(request, "You can't delete your own account while logged in as it.")
        return redirect('accounts:member_management')

    if target.is_admin_role:
        other_admins = User.objects.filter(role=User.Role.ADMIN, status=User.Status.APPROVED).exclude(id=target.id)
        if not other_admins.exists():
            messages.error(request, "You can't delete the last remaining Admin account.")
            return redirect('accounts:member_management')

    if request.method == 'POST':
        name = target.get_full_name() or target.email
        email = target.email
        target.delete()
        AuditLogEntry.log(
            request.user, AuditLogEntry.Action.ACCOUNT_DELETED,
            detail=f'{name} ({email})',
        )
        messages.info(request, f'"{name}" has been permanently deleted.')
        return redirect('accounts:member_management')

    # Impact preview. As of this update, comments/event assignments/attendance
    # are preserved (shown as "Removed user") rather than deleted along with
    # the account — only their personal in-app notifications go away, since
    # those aren't meaningful to anyone else.
    from tasks.models import Notification

    impact = {
        'notifications': Notification.objects.filter(recipient=target).count(),
    }
    return render(request, 'accounts/member_confirm_delete.html', {'target': target, 'impact': impact})


@admin_required
def member_permissions_view(request, user_id):
    target = get_object_or_404(User, id=user_id, status=User.Status.APPROVED)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'grant':
            form = GrantPermissionForm(request.POST)
            if form.is_valid():
                perm, created = Permission.objects.get_or_create(
                    user=target,
                    kind=form.cleaned_data['kind'],
                    event=form.cleaned_data['event'],
                    event_reference=form.cleaned_data['event_reference'],
                    active=True,
                    defaults={
                        'granted_by': request.user,
                        'expires_at': form.cleaned_data['expires_at'],
                    },
                )
                if created:
                    detail = perm.get_kind_display()
                    if perm.event:
                        detail += f' — {perm.event.title}'
                    if perm.expires_at:
                        detail += f' (expires {perm.expires_at:%b %-d, %Y %-I:%M %p})'
                    AuditLogEntry.objects.create(
                        actor=request.user, target_user=target,
                        action=AuditLogEntry.Action.PERMISSION_GRANTED,
                        detail=detail,
                    )
                    expiry_note = f' (expires {perm.expires_at:%b %-d, %Y %-I:%M %p})' if perm.expires_at else ''
                    messages.success(request, f'Granted {perm.get_kind_display()} to {target.get_full_name() or target.email}.{expiry_note}')
                else:
                    messages.info(request, 'That permission is already active for this user.')
        elif action == 'revoke':
            perm_id = request.POST.get('permission_id')
            perm = get_object_or_404(Permission, id=perm_id, user=target, active=True)
            perm.active = False
            perm.save()
            AuditLogEntry.objects.create(
                actor=request.user, target_user=target,
                action=AuditLogEntry.Action.PERMISSION_REVOKED,
                detail=perm.get_kind_display(),
            )
            messages.info(request, f'Revoked {perm.get_kind_display()} from {target.get_full_name() or target.email}.')
        return redirect('accounts:member_permissions', user_id=target.id)

    active_permissions = target.permissions.filter(active=True).unexpired().order_by('-granted_at')
    grant_form = GrantPermissionForm()
    return render(request, 'accounts/member_permissions.html', {
        'target': target,
        'active_permissions': active_permissions,
        'grant_form': grant_form,
    })


@admin_required
def audit_log_view(request):
    from django.core.paginator import Paginator

    entries = AuditLogEntry.objects.select_related('actor', 'target_user')

    category = request.GET.get('category', '')
    actor_id = request.GET.get('actor', '')
    date_from = request.GET.get('from', '')
    date_to = request.GET.get('to', '')

    if category:
        matching_actions = [
            action for action, cat in AuditLogEntry.ACTION_CATEGORY.items()
            if cat == category
        ]
        entries = entries.filter(action__in=matching_actions)
    if actor_id:
        entries = entries.filter(actor_id=actor_id)
    if date_from:
        entries = entries.filter(created_at__date__gte=date_from)
    if date_to:
        entries = entries.filter(created_at__date__lte=date_to)

    paginator = Paginator(entries, 50)
    page_obj = paginator.get_page(request.GET.get('page'))

    # Actors dropdown: anyone who has ever performed a logged action.
    actors = User.objects.filter(audit_actions__isnull=False).distinct().order_by('first_name', 'last_name')

    return render(request, 'accounts/audit_log.html', {
        'page_obj': page_obj,
        'entries': page_obj.object_list,
        'categories': AuditLogEntry.Category.choices,
        'actors': actors,
        'selected_category': category,
        'selected_actor': actor_id,
        'date_from': date_from,
        'date_to': date_to,
    })
