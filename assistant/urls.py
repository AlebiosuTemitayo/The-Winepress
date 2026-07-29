from django.urls import path

from . import views

app_name = 'assistant'

urlpatterns = [
    path('', views.assistant_page_view, name='page'),
    path('ask/', views.assistant_ask_view, name='ask'),
]
