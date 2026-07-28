from django.urls import path

from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.report_dashboard_view, name='dashboard'),
    path('tasks/', views.tasks_report_view, name='tasks'),
    path('attendance/', views.attendance_report_view, name='attendance'),
    path('equipment-usage/', views.equipment_usage_report_view, name='equipment_usage'),
    path('missing-equipment/', views.missing_equipment_report_view, name='missing_equipment'),
    path('inventory-history/', views.inventory_history_report_view, name='inventory_history'),
    path('member-performance/', views.member_performance_report_view, name='member_performance'),
    path('monthly-activity/', views.monthly_activity_report_view, name='monthly_activity'),
]
