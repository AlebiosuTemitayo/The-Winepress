from django import forms

from .models import SOPCategory, SOPPage

TEXT_INPUT_CLASSES = (
    'w-full rounded-md bg-tf-charcoal border border-tf-border px-3 py-2 '
    'text-tf-white placeholder-tf-muted focus:outline-none focus:ring-2 '
    'focus:ring-tf-gold focus:border-tf-gold transition'
)


class SOPCategoryForm(forms.ModelForm):
    class Meta:
        model = SOPCategory
        fields = ['name', 'order']
        widgets = {
            'name': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'e.g. Lighting Unit'}),
            'order': forms.NumberInput(attrs={'class': TEXT_INPUT_CLASSES}),
        }


class SOPPageForm(forms.ModelForm):
    class Meta:
        model = SOPPage
        fields = ['category', 'title', 'content', 'order']
        widgets = {
            'category': forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
            'title': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'e.g. Pre-Service Checklist'}),
            'content': forms.Textarea(attrs={
                'class': TEXT_INPUT_CLASSES + ' font-mono text-xs', 'rows': 20,
                'placeholder': '<h2>Section title</h2>\n<p>Paragraph text...</p>\n<ul><li>Bullet point</li></ul>',
            }),
            'order': forms.NumberInput(attrs={'class': TEXT_INPUT_CLASSES}),
        }
