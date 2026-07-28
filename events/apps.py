import os
import sys

from django.apps import AppConfig

# Management commands where we should never start a background scheduler
# (short-lived processes — starting a thread there is pointless/noisy).
_SKIP_COMMANDS = {
    'migrate', 'makemigrations', 'test', 'shell', 'createsuperuser',
    'collectstatic', 'dbshell', 'showmigrations', 'check',
}


class EventsConfig(AppConfig):
    name = 'events'

    def ready(self):
        if os.environ.get('THRESHING_FLOOR_DISABLE_SCHEDULER'):
            return

        command = sys.argv[1] if len(sys.argv) > 1 else ''
        if command in _SKIP_COMMANDS:
            return

        # `manage.py runserver` with the autoreloader (the default) spawns a
        # watcher process plus a real one; only the real one sets
        # RUN_MAIN=true. Skip the watcher so the scheduler doesn't start
        # twice. This check only applies to `runserver` — a production WSGI
        # server (gunicorn etc.) never sets RUN_MAIN and isn't invoked via
        # `manage.py runserver`, so it starts the scheduler normally.
        if command == 'runserver' and os.environ.get('RUN_MAIN') != 'true':
            return

        from apscheduler.schedulers.background import BackgroundScheduler

        from .scheduler import check_event_reminders

        scheduler = BackgroundScheduler(daemon=True)
        scheduler.add_job(
            check_event_reminders,
            'interval',
            minutes=5,
            id='check_event_reminders',
            replace_existing=True,
        )
        scheduler.start()
