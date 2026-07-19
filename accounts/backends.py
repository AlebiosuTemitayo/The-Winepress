from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

User = get_user_model()


class EmailAuthBackend(ModelBackend):
    """
    Authenticate with email + password instead of username + password.

    Pending or Rejected accounts authenticate here (so we can show them a
    clear "your account is pending approval" message) but the login view
    is responsible for refusing to actually log them in.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        email = kwargs.get('email', username)
        if email is None or password is None:
            return None
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def user_can_authenticate(self, user):
        # Overridden to allow pending/rejected users to authenticate here;
        # the view layer decides whether they're actually let in, so we
        # can distinguish "wrong password" from "not approved yet".
        return getattr(user, 'is_active', True) or True
