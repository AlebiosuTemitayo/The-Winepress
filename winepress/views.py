from pathlib import Path

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render


def service_worker_view(request):
    """
    Serves static/sw.js at /sw.js (root path) instead of /static/sw.js.
    A service worker's scope defaults to the folder it's served from — serving
    it from the site root gives it control over the whole app, not just
    /static/, which is required for it to intercept page navigations.
    """
    sw_path = Path(settings.BASE_DIR) / 'static' / 'sw.js'
    content = sw_path.read_text()
    return HttpResponse(content, content_type='application/javascript')


def offline_view(request):
    """
    Shown by the service worker when a page fails to load with no network
    AND no cached copy exists for it. This is the one page precached at
    install time, so it's always available even on a first-ever offline visit.
    """
    return render(request, 'offline.html')
