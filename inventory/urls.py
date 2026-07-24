from django.urls import path

from . import views

app_name = 'inventory'

urlpatterns = [
    path('', views.inventory_list_view, name='inventory_list'),
    path('new/', views.inventory_create_view, name='inventory_create'),
    path('<int:item_id>/', views.inventory_detail_view, name='inventory_detail'),
    path('<int:item_id>/edit/', views.inventory_edit_view, name='inventory_edit'),
    path('<int:item_id>/delete/', views.inventory_delete_view, name='inventory_delete'),
    path('<int:item_id>/qr.png', views.inventory_qr_image_view, name='inventory_qr_image'),
    path('<int:item_id>/checkout/', views.inventory_checkout_view, name='inventory_checkout'),
    path('<int:item_id>/checkin/', views.inventory_checkin_view, name='inventory_checkin'),

    path('scan/', views.inventory_scan_view, name='scan'),
    path('scan/result/', views.inventory_scan_result_view, name='scan_result'),

    path('history/', views.inventory_history_view, name='history'),

    path('event/<int:event_id>/', views.event_inventory_view, name='event_inventory'),
    path('event/<int:event_id>/add/', views.event_inventory_add_view, name='event_inventory_add'),
    path('event/<int:event_id>/item/<int:eei_id>/mark/', views.event_inventory_mark_view, name='event_inventory_mark'),
    path('event/<int:event_id>/item/<int:eei_id>/remove/', views.event_inventory_remove_view, name='event_inventory_remove'),

    path('categories/', views.category_list_view, name='category_list'),
    path('categories/<int:category_id>/delete/', views.category_delete_view, name='category_delete'),

    path('audits/', views.audit_list_view, name='audit_list'),
    path('audits/new/', views.audit_create_view, name='audit_create'),
    path('audits/<int:audit_id>/', views.audit_detail_view, name='audit_detail'),
    path('audits/<int:audit_id>/add-row/', views.audit_add_row_view, name='audit_add_row'),
    path('audits/<int:audit_id>/scan/', views.audit_scan_view, name='audit_scan'),
    path('audits/<int:audit_id>/scan/result/', views.audit_scan_result_view, name='audit_scan_result'),
    path('audits/<int:audit_id>/download/', views.audit_download_csv_view, name='audit_download'),

    path('damage-reports/', views.damage_report_list_view, name='damage_report_list'),
    path('damage-reports/new/', views.damage_report_create_view, name='damage_report_create'),
]
