from django.urls import path

from . import views

app_name = 'events'

urlpatterns = [
    path('', views.event_list_view, name='event_list'),
    path('new/', views.event_create_view, name='event_create'),
    path('<int:event_id>/', views.event_detail_view, name='event_detail'),
    path('<int:event_id>/calendar/', views.event_calendar_download_view, name='event_calendar'),
    path('<int:event_id>/check-in/', views.event_check_in_view, name='event_check_in'),
    path('<int:event_id>/edit/', views.event_edit_view, name='event_edit'),
    path('<int:event_id>/delete/', views.event_delete_view, name='event_delete'),
    path('<int:event_id>/cancel/', views.event_cancel_view, name='event_cancel'),
    path('<int:event_id>/end/', views.event_end_view, name='event_end'),
    path('<int:event_id>/continue/', views.event_continue_view, name='event_continue'),
    path('<int:event_id>/timeline/add/', views.event_add_timeline_item_view, name='event_add_timeline_item'),
    path('<int:event_id>/timeline/<int:item_id>/delete/', views.event_delete_timeline_item_view, name='event_delete_timeline_item'),
    path('<int:event_id>/assign/', views.event_assign_member_view, name='event_assign_member'),
    path('<int:event_id>/assign/<int:assignment_id>/remove/', views.event_remove_assignment_view, name='event_remove_assignment'),

    path('calendar/month/', views.calendar_month_view, name='calendar_month'),
    path('calendar/month/<int:year>/<int:month>/', views.calendar_month_view, name='calendar_month'),
    path('calendar/week/', views.calendar_week_view, name='calendar_week'),
    path('calendar/week/<int:year>/<int:week>/', views.calendar_week_view, name='calendar_week'),
    path('calendar/day/', views.calendar_day_view, name='calendar_day'),
    path('calendar/day/<int:year>/<int:month>/<int:day>/', views.calendar_day_view, name='calendar_day'),
]
