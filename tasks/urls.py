from django.urls import path

from . import push_views, views

app_name = 'tasks'

urlpatterns = [
    path('', views.task_list_view, name='task_list'),
    path('kanban/', views.task_kanban_view, name='task_kanban'),
    path('new/', views.task_create_view, name='task_create'),
    path('<int:task_id>/', views.task_detail_view, name='task_detail'),
    path('<int:task_id>/edit/', views.task_edit_view, name='task_edit'),
    path('<int:task_id>/delete/', views.task_delete_view, name='task_delete'),
    path('<int:task_id>/advance/', views.task_advance_status_view, name='task_advance'),
    path('<int:task_id>/move/', views.task_move_view, name='task_move'),
    path('<int:task_id>/cancel/', views.task_cancel_view, name='task_cancel'),
    path('<int:task_id>/comment/', views.task_add_comment_view, name='task_add_comment'),
    path('<int:task_id>/attach/', views.task_add_attachment_view, name='task_add_attachment'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('push/subscribe/', push_views.subscribe_view, name='push_subscribe'),
    path('push/unsubscribe/', push_views.unsubscribe_view, name='push_unsubscribe'),
    path('push/vapid-key/', push_views.vapid_public_key_view, name='push_vapid_key'),
]
