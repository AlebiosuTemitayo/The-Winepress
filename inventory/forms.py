from django import forms

from .models import (
    DamageReport,
    EquipmentCategory,
    EventEquipmentItem,
    InventoryAudit,
    InventoryAuditRow,
    InventoryItem,
)

TEXT_INPUT_CLASSES = (
    'w-full rounded-md bg-tf-charcoal border border-tf-border px-3 py-2 '
    'text-tf-white placeholder-tf-muted focus:outline-none focus:ring-2 '
    'focus:ring-tf-gold focus:border-tf-gold transition'
)
SMALL_INPUT_CLASSES = (
    'rounded-md bg-tf-charcoal border border-tf-border px-2 py-1.5 text-sm '
    'text-tf-white focus:outline-none focus:ring-2 focus:ring-tf-gold'
)
CHECKBOX_CLASSES = 'rounded border-tf-border bg-tf-charcoal text-tf-gold focus:ring-tf-gold'


class InventoryItemForm(forms.ModelForm):
    categories = forms.ModelMultipleChoiceField(
        queryset=EquipmentCategory.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': CHECKBOX_CLASSES}),
    )

    class Meta:
        model = InventoryItem
        fields = ['name', 'categories', 'status', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'e.g. Sony A7III Camera'}),
            'status': forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
            'description': forms.Textarea(attrs={'class': TEXT_INPUT_CLASSES, 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk is None:
            # New items always start Available — status only becomes
            # editable once an item exists (Maintenance, manual corrections, etc.)
            self.fields.pop('status')


class CategoryForm(forms.ModelForm):
    class Meta:
        model = EquipmentCategory
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'e.g. Lighting'}),
        }


class ManualCodeEntryForm(forms.Form):
    code = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': TEXT_INPUT_CLASSES,
            'placeholder': 'e.g. A1B2C3D4',
            'autocapitalize': 'characters',
        }),
        label='Or type the item code',
    )


class CheckInForm(forms.Form):
    CONDITION_CHOICES = [
        ('good', 'Good condition'),
        ('damaged', 'Damaged'),
        ('lost', 'Lost / not returned'),
    ]
    condition = forms.ChoiceField(
        choices=CONDITION_CHOICES,
        widget=forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
    )
    notes = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'Optional note'}),
    )


class AddEventEquipmentForm(forms.Form):
    item = forms.ModelChoiceField(
        queryset=InventoryItem.objects.none(),
        widget=forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
    )

    def __init__(self, *args, event=None, **kwargs):
        super().__init__(*args, **kwargs)
        qs = InventoryItem.objects.exclude(status=InventoryItem.Status.LOST).order_by('name')
        if event is not None:
            qs = qs.exclude(event_assignments__event=event)
        self.fields['item'].queryset = qs


class EventEquipmentMarkForm(forms.Form):
    status = forms.ChoiceField(
        choices=EventEquipmentItem.Status.choices,
        widget=forms.Select(attrs={'class': SMALL_INPUT_CLASSES}),
    )
    notes = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': SMALL_INPUT_CLASSES, 'placeholder': 'Optional note'}),
    )


# ---------------------------------------------------------------------------
# Inventory audits ("Inventory Sheet")
# ---------------------------------------------------------------------------

class InventoryAuditForm(forms.ModelForm):
    class Meta:
        model = InventoryAudit
        fields = ['title', 'date', 'description', 'location', 'taken_by_name']
        widgets = {
            'title': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'e.g. Q3 Equipment Count'}),
            'date': forms.DateInput(attrs={'class': TEXT_INPUT_CLASSES, 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': TEXT_INPUT_CLASSES, 'rows': 2}),
            'location': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'e.g. Media Storage Room'}),
            'taken_by_name': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES}),
        }


class AuditRowForm(forms.ModelForm):
    class Meta:
        model = InventoryAuditRow
        fields = ['item', 'equipment_name', 'state', 'description']
        widgets = {
            'item': forms.Select(attrs={'class': SMALL_INPUT_CLASSES}),
            'equipment_name': forms.TextInput(attrs={
                'class': SMALL_INPUT_CLASSES,
                'placeholder': 'Or type a name not in the catalog',
            }),
            'state': forms.Select(attrs={'class': SMALL_INPUT_CLASSES}),
            'description': forms.TextInput(attrs={'class': SMALL_INPUT_CLASSES, 'placeholder': 'Required unless Good'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['item'].queryset = InventoryItem.objects.order_by('name')
        self.fields['item'].required = False

    def clean(self):
        cleaned = super().clean()
        item = cleaned.get('item')
        name = cleaned.get('equipment_name')
        if not item and not name:
            raise forms.ValidationError('Pick an item from the catalog or type its name.')
        if item and not name:
            cleaned['equipment_name'] = item.name
        state = cleaned.get('state')
        description = cleaned.get('description')
        if state and state != InventoryAuditRow.State.GOOD and not description:
            self.add_error('description', 'Please describe the issue — required for anything other than Good.')
        return cleaned


# ---------------------------------------------------------------------------
# Damage reports
# ---------------------------------------------------------------------------

class DamageReportForm(forms.ModelForm):
    class Meta:
        model = DamageReport
        fields = ['unit', 'item', 'equipment_text', 'date_occurred', 'time_occurred', 'description']
        widgets = {
            'unit': forms.TextInput(attrs={'class': TEXT_INPUT_CLASSES, 'placeholder': 'e.g. Camera Unit'}),
            'item': forms.Select(attrs={'class': TEXT_INPUT_CLASSES}),
            'equipment_text': forms.TextInput(attrs={
                'class': TEXT_INPUT_CLASSES,
                'placeholder': "Or type equipment name if it's not in the catalog",
            }),
            'date_occurred': forms.DateInput(attrs={'class': TEXT_INPUT_CLASSES, 'type': 'date'}),
            'time_occurred': forms.TimeInput(attrs={'class': TEXT_INPUT_CLASSES, 'type': 'time'}),
            'description': forms.Textarea(attrs={'class': TEXT_INPUT_CLASSES, 'rows': 4, 'placeholder': 'What happened?'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['item'].queryset = InventoryItem.objects.order_by('name')
        self.fields['item'].required = False
        self.fields['time_occurred'].required = False

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('item') and not cleaned.get('equipment_text'):
            raise forms.ValidationError('Pick an item from the catalog or type its name.')
        return cleaned
