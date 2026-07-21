from django import forms
from django.contrib.auth import get_user_model

from .models import Event, EventAssignment, EventTimelineItem

User = get_user_model()

TEXT_INPUT_CLASSES = (
    'w-full rounded-md bg-tf-charcoal border border-tf-border px-3 py-2 '
    'text-tf-white placeholder-tf-muted focus:outline-none focus:ring-2 '
    'focus:ring-tf-gold focus:border-tf-gold transition'
)
SMALL_INPUT_CLASSES = (
    'rounded-md bg-tf-charcoal border border-tf-border px-2 py-1.5 text-sm '
    'text-tf-white focus:outline-none focus:ring-2 focus:ring-tf-gold'
)


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'location', 'event_date', 'coordinator', 'equipment_notes']
        widgets = {
            'title': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'Event title'}),
            'description': forms.Textarea(attrs={'class': TEXT_INPUT_CLASSES, 'rows': 3}),
            'location': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'e.g. Main Auditorium'}),
            'event_date': forms.DateInput(attrs={'class': TEXT_INPUT_CLASSES, 'type': 'date'}),
            'coordinator': forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
            'equipment_notes': forms.Textarea(attrs={
                'class': TEXT_INPUT_CLASSES, 'rows': 2,
                'placeholder': 'e.g. 2x camera, 1x mixing board (proper inventory linking comes in Stage 5)',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['coordinator'].queryset = User.objects.filter(status=User.Status.APPROVED).order_by('first_name', 'last_name')
        self.fields['coordinator'].required = False


class TimelineItemForm(forms.ModelForm):
    class Meta:
        model = EventTimelineItem
        fields = ['label', 'time', 'notes']
        widgets = {
            'label': forms.TextInput(attrs={'class': SMALL_INPUT_CLASSES, 'placeholder': 'e.g. Arrival'}),
            'time': forms.TimeInput(attrs={'class': SMALL_INPUT_CLASSES, 'type': 'time'}),
            'notes': forms.TextInput(attrs={'class': SMALL_INPUT_CLASSES, 'placeholder': 'Optional note'}),
        }


class AssignMemberForm(forms.Form):
    user = forms.ModelChoiceField(
        queryset=User.objects.none(),
        widget=forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
    )
    note = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'Role for this event (optional)'}),
    )

    def __init__(self, *args, event=None, **kwargs):
        super().__init__(*args, **kwargs)
        qs = User.objects.filter(status=User.Status.APPROVED).order_by('first_name', 'last_name')
        if event is not None:
            qs = qs.exclude(event_assignments__event=event)
        self.fields['user'].queryset = qs
