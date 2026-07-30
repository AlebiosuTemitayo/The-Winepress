from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import (
    PasswordResetForm,
    SetPasswordForm,
    UserCreationForm,
)

from .models import MemberProfile, Permission

User = get_user_model()


TEXT_INPUT_CLASSES = (
    'w-full rounded-md bg-tf-charcoal border border-tf-border px-3 py-2 '
    'text-tf-white placeholder-tf-muted focus:outline-none focus:ring-2 '
    'focus:ring-tf-gold focus:border-tf-gold transition'
)


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'First name'}),
    )
    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'Last name'}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'you@example.com'}),
    )
    phone_number = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'Optional'}),
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone_number', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': TEXT_INPUT_CLASSES, 'placeholder': 'Password',
        })
        self.fields['password2'].widget.attrs.update({
            'class': TEXT_INPUT_CLASSES, 'placeholder': 'Confirm password',
        })

    def clean_email(self):
        email = self.cleaned_data['email'].lower().strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.username = self.cleaned_data['email']
        user.phone_number = self.cleaned_data.get('phone_number', '')
        user.role = User.Role.GUEST
        user.status = User.Status.PENDING
        if commit:
            user.save()
        return user


class EmailLoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': TEXT_INPUT_CLASSES,
            'placeholder': 'you@example.com',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'Password'})
    )


CHECKBOX_CLASSES = 'rounded border-tf-border bg-tf-charcoal text-tf-gold focus:ring-tf-gold'


class UserNameForm(forms.ModelForm):
    """
    Edits the User model's own first/last name — separate from
    MemberProfileForm, which only ever touched the linked MemberProfile
    (skills/notes). Without this, there was no way to set your name after
    account creation via createsuperuser/shell, which don't ask for one.
    """
    class Meta:
        model = User
        fields = ('first_name', 'last_name')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'First name'}),
            'last_name': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'Last name'}),
        }


class MemberProfileForm(forms.ModelForm):
    skills = forms.MultipleChoiceField(
        choices=MemberProfile.Skill.choices,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': CHECKBOX_CLASSES}),
    )

    class Meta:
        model = MemberProfile
        fields = ('avatar', 'skills', 'notes')
        widgets = {
            'avatar': forms.ClearableFileInput(attrs={
                'class': 'text-sm text-tf-white file:mr-3 file:py-1.5 file:px-3 file:rounded-lg '
                         'file:border-0 file:bg-tf-gold file:text-white file:text-sm file:font-medium '
                         'hover:file:bg-tf-gold-light file:cursor-pointer cursor-pointer',
                'accept': 'image/*',
            }),
            'notes': forms.Textarea(attrs={
                'class': TEXT_INPUT_CLASSES, 'rows': 3,
                'placeholder': 'Anything else worth noting (optional)',
            }),
        }


class ApprovalForm(forms.Form):
    """One of these renders per pending user on the review page."""
    role = forms.ChoiceField(
        choices=User.Role.choices,
        widget=forms.Select(attrs={
            'class': 'rounded-md bg-tf-charcoal border border-tf-border px-2 py-1.5 text-sm text-tf-white focus:outline-none focus:ring-2 focus:ring-tf-gold',
        }),
    )


class RoleChangeForm(forms.Form):
    role = forms.ChoiceField(
        choices=User.Role.choices,
        widget=forms.Select(attrs={
            'class': 'rounded-md bg-tf-charcoal border border-tf-border px-2 py-1.5 text-sm text-tf-white focus:outline-none focus:ring-2 focus:ring-tf-gold',
        }),
    )


class GrantPermissionForm(forms.Form):
    kind = forms.ChoiceField(
        choices=Permission.Kind.choices,
        widget=forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
    )
    event = forms.ModelChoiceField(
        queryset=None, required=False,
        widget=forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
        help_text='Only needed for Temporary Event Edit grants.',
    )
    event_reference = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': TEXT_INPUT_CLASSES,
            'placeholder': 'Or type a free-text label if the event isn\'t listed above',
        }),
    )
    expires_at = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={
            'class': TEXT_INPUT_CLASSES,
            'type': 'datetime-local',
        }),
        help_text='Optional. Leave blank for a permission that never expires. '
                   'If set, this is auto-revoked around this time (checked every few minutes).',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        try:
            from events.models import Event
            self.fields['event'].queryset = Event.objects.order_by('-event_date')
        except Exception:
            self.fields['event'].queryset = Permission.objects.none()


class ThemedPasswordResetForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs.update({
            'class': TEXT_INPUT_CLASSES, 'placeholder': 'you@example.com',
        })


class ThemedSetPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['new_password1'].widget.attrs.update({
            'class': TEXT_INPUT_CLASSES, 'placeholder': 'New password',
        })
        self.fields['new_password2'].widget.attrs.update({
            'class': TEXT_INPUT_CLASSES, 'placeholder': 'Confirm new password',
        })
