from django.conf import settings


def push_vapid_key(request):
    """Inject the VAPID public key into every template context."""
    return {
        'vapid_public_key': getattr(settings, 'VAPID_PUBLIC_KEY', ''),
    }
