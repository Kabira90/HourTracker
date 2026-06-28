from django import forms
from .models import DailyLog, MISS_REASONS


class DailyLogForm(forms.ModelForm):
    class Meta:
        model = DailyLog
        fields = [
            'date',
            'deep_work_hours',
            'satisfaction_percentage',
            'missed_reason',
            'missed_custom_reason',
            'notes',
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'deep_work_hours': forms.NumberInput(attrs={'step': '0.1', 'min': '0', 'max': '24', 'class': 'form-control'}),
            'satisfaction_percentage': forms.NumberInput(attrs={'type': 'range', 'min': '0', 'max': '100', 'class': 'form-range', 'oninput': 'updateSatisfactionValue(this.value)'}),
            'missed_reason': forms.Select(attrs={'class': 'form-select', 'onchange': 'toggleCustomReason(this.value)'}),
            'missed_custom_reason': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Describe why you missed work'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional notes about your deep work'}),
        }
        labels = {
            'deep_work_hours': 'Deep Work Hours',
            'satisfaction_percentage': 'Satisfaction %',
            'missed_reason': 'Missed Reason',
            'missed_custom_reason': 'Custom reason for missed day',
            'notes': 'Notes',
        }

    def clean(self):
        cleaned_data = super().clean()
        missed_reason = cleaned_data.get('missed_reason')
        custom = cleaned_data.get('missed_custom_reason')
        hours = cleaned_data.get('deep_work_hours')
        if missed_reason == 'other' and not custom:
            self.add_error('missed_custom_reason', 'Please provide a custom missed reason.')
        if hours is not None and hours == 0 and not missed_reason:
            self.add_error('missed_reason', 'Select a reason for a missed workday when hours are zero.')
        return cleaned_data
