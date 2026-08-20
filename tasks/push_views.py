"""
Web Push subscription management views.

Handles subscribing/unsubscribing browser devices for push notifications,
and sends push messages through the Web Push protocol.
"""
import json
import logging

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import PushSubscription

logger = logging.getLogger(__name__)


@require_POST
@login_required
def subscribe_view(request):
    """Store a push subscription from the browser."""
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'ok': False, 'error': 'Invalid JSON'}, status=400)

    endpoint = data.get('endpoint', '')
    p256dh = data.get('keys', {}).get('p256dh', '')
    auth = data.get('keys', {}).get('auth', '')

    if not all([endpoint, p256dh, auth]):
        return JsonResponse({'ok': False, 'error': 'Missing subscription keys'}, status=400)

    sub, created = PushSubscription.objects.update_or_create(
        user=request.user,
        endpoint=endpoint,
        defaults={
            'p256dh': p256dh,
            'auth': auth,
            'is_active': True,
            'last_used': timezone.now(),
        },
    )

    return JsonResponse({'ok': True, 'created': created})


@require_POST
@login_required
def unsubscribe_view(request):
    """Deactivate a push subscription."""
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'ok': False, 'error': 'Invalid JSON'}, status=400)

    endpoint = data.get('endpoint', '')
    if endpoint:
        PushSubscription.objects.filter(
            user=request.user, endpoint=endpoint,
        ).update(is_active=False)

    return JsonResponse({'ok': True})


@login_required
def vapid_public_key_view(request):
    """Return the VAPID public key for the frontend to use during subscription."""
    return JsonResponse({
        'publicKey': getattr(settings, 'VAPID_PUBLIC_KEY', ''),
    })


def send_push_notification(user, title, body, url='', urgent=False):
    """
    Send a Web Push notification to all of a user's active subscriptions.

    Returns the number of successfully sent notifications.

    Args:
        user: The target User instance.
        title: Notification title.
        body: Notification body text.
        url: URL to open when the notification is clicked.
        urgent: If True, adds vibration and alarm-like behavior.
    """
    from pywebpush import webpush, WebPushException

    private_key = getattr(settings, 'VAPID_PRIVATE_KEY', '')
    claim_email = getattr(settings, 'VAPID_CLAIM_EMAIL', 'admin@thewinepress.local')

    if not private_key:
        logger.warning('VAPID_PRIVATE_KEY not configured — skipping push notification')
        return 0

    subscriptions = PushSubscription.objects.filter(
        user=user, is_active=True,
    )

    payload = json.dumps({
        'title': title,
        'body': body,
        'url': url,
        'urgent': urgent,
        'tag': 'winepress-notification',
    })

    sent = 0
    for sub in subscriptions:
        try:
            webpush(
                subscription_info={
                    'endpoint': sub.endpoint,
                    'keys': {
                        'p256dh': sub.p256dh,
                        'auth': sub.auth,
                    },
                },
                data=payload,
                vapid_private_key=private_key,
                vapid_claims={'sub': claim_email},
            )
            sub.mark_used()
            sent += 1
        except WebPushException as ex:
            # Subscription expired or invalid — deactivate it
            logger.info(f'Push subscription failed for {user}: {ex}')
            sub.is_active = False
            sub.save(update_fields=['is_active'])
        except Exception as ex:
            logger.error(f'Unexpected push error for {user}: {ex}')

    return sent
