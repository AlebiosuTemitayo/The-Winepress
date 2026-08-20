"""
Lightweight helper to send push notifications alongside in-app notifications.

Import and call send_push() wherever you currently create a Notification
object — it's a no-op if VAPID keys aren't configured.
"""
import logging

logger = logging.getLogger(__name__)


def send_push(user, title, body, url='/', urgent=False):
    """Send a Web Push notification. Best-effort — never raises."""
    try:
        from .push_views import send_push_notification
        send_push_notification(user, title, body, url=url, urgent=urgent)
    except Exception as ex:
        logger.debug(f'Push notification skipped: {ex}')
