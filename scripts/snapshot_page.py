"""Render one page of this app to a self-contained HTML snapshot.

The dashboard and every other page sit behind a login, which makes them hard to
eyeball in an automated browser. This writes a normal page to disk with its
static URLs pointed at the running dev server, so it can be opened straight from
the filesystem:

    .venv\\Scripts\\python.exe scripts\\snapshot_page.py / .tmp_preview.html

Then open file:///.../.tmp_preview.html in a browser.

Notes
-----
* The dev server must be running on 127.0.0.1:8000 for CSS, images and JS.
* Templates use absolute /static/ URLs, which do not resolve from file://, so
  they are rewritten to http://127.0.0.1:8000/static/.
* The page scrolls inside <main>, not the document. To exercise scroll-linked
  behaviour, set main.scrollTop rather than window.scrollTo.
* Never commit the snapshots: they contain a real member's name and nav state.
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'winepress.settings')

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402

from accounts.models import User  # noqa: E402

path = sys.argv[1] if len(sys.argv) > 1 else '/'
out = sys.argv[2] if len(sys.argv) > 2 else '.tmp_preview.html'
origin = 'http://127.0.0.1:8000'


def main():
    user = User.objects.filter(status='approved').first()
    if user is None:
        print('No approved user in the database — register and approve one first.')
        return 1

    client = Client()
    client.force_login(user)
    response = client.get(path)
    print('%s -> %s (%s bytes)' % (path, response.status_code, len(response.content)))
    if response.status_code != 200:
        return 1

    html = response.content.decode('utf-8')
    for pattern in ('"/static/', "'/static/", 'url(/static/'):
        html = html.replace(pattern, pattern.replace('/static/', origin + '/static/'))

    io.open(out, 'w', encoding='utf-8').write(html)
    print('wrote %s as %s' % (out, user.email))
    return 0


if __name__ == '__main__':
    sys.exit(main())
