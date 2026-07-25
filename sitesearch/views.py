from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render

from events.models import Event
from inventory.models import InventoryItem
from sop.models import SOPPage
from tasks.models import Task

User = get_user_model()


@login_required
def search_view(request):
    query = (request.GET.get('q') or '').strip()
    results = {'tasks': [], 'events': [], 'members': [], 'equipment': [], 'sop': []}

    if query:
        results['tasks'] = Task.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        ).select_related('assigned_to')[:15]

        results['events'] = Event.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query)
        )[:15]

        results['members'] = User.objects.filter(
            Q(status=User.Status.APPROVED),
        ).filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query) | Q(email__icontains=query)
        )[:15]

        results['equipment'] = InventoryItem.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(code__iexact=query)
        )[:15]

        results['sop'] = SOPPage.objects.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        ).select_related('category')[:15]

    total = sum(len(v) for v in results.values())

    return render(request, 'sitesearch/results.html', {
        'query': query, 'results': results, 'total': total,
    })
