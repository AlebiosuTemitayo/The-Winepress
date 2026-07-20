from django import forms
from django.contrib.auth import get_user_model

from .models import Task, TaskAttachment, TaskComment

User = get_user_model()

TEXT_INPUT_CLASSES = (
    'w-full rounded-md bg-tf-charcoal border border-tf-border px-3 py-2 '
    'text-tf-white placeholder-tf-muted focus:outline-none focus:ring-2 '
    'focus:ring-tf-gold focus:border-tf-gold transition'
)


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'priority', 'due_date', 'assigned_to']
        widgets = {
            'title': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'Task title'}),
            'description': forms.Textarea(attrs={'class': TEXT_INPUT_CLASSES, 'rows': 4, 'placeholder': 'What needs to be done?'}),
            'priority': forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
            'due_date': forms.DateInput(attrs={'class': TEXT_INPUT_CLASSES, 'type': 'date'}),
            'assigned_to': forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['assigned_to'].queryset = User.objects.filter(status=User.Status.APPROVED).order_by('first_name', 'last_name')
        self.fields['assigned_to'].required = False
        self.fields['due_date'].required = False


class TaskCommentForm(forms.ModelForm):
    class Meta:
        model = TaskComment
        fields = ['body']
        widgets = {
            'body': forms.Textarea(attrs={
                'class': TEXT_INPUT_CLASSES, 'rows': 2, 'placeholder': 'Add a comment...',
            }),
        }


class TaskAttachmentForm(forms.ModelForm):
    class Meta:
        model = TaskAttachment
        fields = ['file']
        widgets = {
            'file': forms.ClearableFileInput(attrs={
                'class': 'text-sm text-tf-muted file:mr-3 file:py-1.5 file:px-3 file:rounded-md '
                         'file:border-0 file:bg-tf-gold file:text-tf-black file:text-sm file:font-medium '
                         'hover:file:bg-tf-gold-light',
            }),
        }
