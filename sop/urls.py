from django.urls import path

from . import views

app_name = 'sop'

urlpatterns = [
    path('', views.sop_home_view, name='home'),
    path('categories/', views.sop_category_list_view, name='category_list'),
    path('categories/<int:category_id>/delete/', views.sop_category_delete_view, name='category_delete'),
    path('new/', views.sop_page_create_view, name='page_create'),
    path('<int:page_id>/', views.sop_page_detail_view, name='page_detail'),
    path('<int:page_id>/edit/', views.sop_page_edit_view, name='page_edit'),
    path('<int:page_id>/delete/', views.sop_page_delete_view, name='page_delete'),
]
