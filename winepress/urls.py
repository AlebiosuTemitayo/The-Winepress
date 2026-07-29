"""
URL configuration for winepress project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from accounts.views import dashboard_view

from .views import offline_view, service_worker_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('sw.js', service_worker_view, name='service_worker'),
    path('offline/', offline_view, name='offline'),
    path('accounts/', include('accounts.urls')),
    path('tasks/', include('tasks.urls')),
    path('events/', include('events.urls')),
    path('inventory/', include('inventory.urls')),
    path('sop/', include('sop.urls')),
    path('search/', include('sitesearch.urls')),
    path('reports/', include('reports.urls')),
    path('assistant/', include('assistant.urls')),
    path('', dashboard_view, name='dashboard'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
