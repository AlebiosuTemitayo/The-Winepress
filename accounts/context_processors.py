def active_theme(request):
    """
    Exposes the signed-in user's saved theme as ``active_theme`` so
    base.html can render ``data-theme`` on <html> before any JavaScript
    runs. Anonymous users (and any account with no profile for some
    reason) fall back to the default Golden Hour theme.
    """
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        theme = getattr(profile, 'theme', '') if profile is not None else ''
        if theme:
            return {'active_theme': theme}
    return {'active_theme': 'golden'}
