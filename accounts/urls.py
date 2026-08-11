from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import ThemedPasswordResetForm, ThemedSetPasswordForm

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Stage 2 — Member Directory & Permissions
    path('directory/', views.directory_view, name='directory'),
    path('profile/', views.profile_edit_view, name='profile_edit'),
    path('theme/', views.set_theme_view, name='set_theme'),
    path('pending/', views.pending_review_view, name='pending_review'),
    path('members/', views.member_management_view, name='member_management'),
    path('members/<int:user_id>/permissions/', views.member_permissions_view, name='member_permissions'),
    path('members/<int:user_id>/delete/', views.member_delete_view, name='member_delete'),
    path('audit-log/', views.audit_log_view, name='audit_log'),

    # Forgot / reset password (Django's built-in flow, themed templates)
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='accounts/password_reset.html',
            email_template_name='accounts/password_reset_email.txt',
            subject_template_name='accounts/password_reset_subject.txt',
            form_class=ThemedPasswordResetForm,
            success_url='/accounts/password-reset/done/',
        ),
        name='password_reset',
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='accounts/password_reset_done.html',
        ),
        name='password_reset_done',
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='accounts/password_reset_confirm.html',
            form_class=ThemedSetPasswordForm,
            success_url='/accounts/reset/done/',
        ),
        name='password_reset_confirm',
    ),
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='accounts/password_reset_complete.html',
        ),
        name='password_reset_complete',
    ),
]
