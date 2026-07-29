import os
import sys

from django.apps import AppConfig

_SKIP_COMMANDS = {
    'migrate', 'makemigrations', 'test', 'shell', 'createsuperuser',
    'collectstatic', 'dbshell', 'showmigrations', 'check',
}


class AccountsConfig(AppConfig):
    name = 'accounts'

    def ready(self):
        import accounts.signals  # noqa: F401

        if os.environ.get('THRESHING_FLOOR_DISABLE_SCHEDULER'):
            return

        command = sys.argv[1] if len(sys.argv) > 1 else ''
        if command in _SKIP_COMMANDS:
            return

        # Same runserver-autoreloader guard as events/apps.py — only the
        # real worker process (RUN_MAIN=true) should start the scheduler.
        if command == 'runserver' and os.environ.get('RUN_MAIN') != 'true':
            return

        from apscheduler.schedulers.background import BackgroundScheduler

        from .scheduler import expire_permissions

        scheduler = BackgroundScheduler(daemon=True)
        scheduler.add_job(
            expire_permissions,
            'interval',
            minutes=5,
            id='expire_permissions',
            replace_existing=True,
        )
        scheduler.start()
