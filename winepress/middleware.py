"""Project middleware."""

from urllib.parse import urlsplit

from django.conf import settings
from django.core.exceptions import DisallowedHost
from django.middleware.csrf import CsrfViewMiddleware
from django.utils.http import is_same_domain


class TrustedOriginCsrfMiddleware(CsrfViewMiddleware):
    """
    CsrfViewMiddleware that matches wildcard CSRF_TRUSTED_ORIGINS entries
    correctly.

    Django 6.0's built-in origin check mishandles wildcard entries:

    * ``https://*.example.com`` entries are parsed, the ``*`` is stripped, and
      the bare netloc (``example.com``) is compared with ``is_same_domain``,
      which only treats leading-dot patterns as subdomain wildcards — so the
      stripped entry never matches any subdomain.
    * ``https://.example.com`` entries contain no ``*``, so they land in the
      exact-match set and are never passed through ``is_same_domain`` at all.

    This override compares each trusted origin's scheme + netloc using
    ``is_same_domain`` (the same leading-dot wildcard logic ``ALLOWED_HOSTS``
    uses), so the leading-dot form matches the domain and every subdomain.
    Everything else (same-origin fast path, exact entries like
    ``https://localhost:8000``, and untrusted origins) behaves exactly as the
    base class does.
    """

    def _origin_verified(self, request):
        request_origin = request.META.get("HTTP_ORIGIN")
        if not request_origin:
            return False
        try:
            good_host = request.get_host()
        except DisallowedHost:
            pass
        else:
            good_origin = "%s://%s" % (
                "https" if request.is_secure() else "http",
                good_host,
            )
            if request_origin == good_origin:
                return True
        try:
            parsed_origin = urlsplit(request_origin)
        except ValueError:
            return False
        return any(
            parsed_origin.scheme == urlsplit(trusted).scheme
            and is_same_domain(parsed_origin.netloc, urlsplit(trusted).netloc)
            for trusted in settings.CSRF_TRUSTED_ORIGINS
        )
