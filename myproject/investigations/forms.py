from django import forms
from .models import Investigation, CollectedData, Evidence, Finding


class InvestigationForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].required = False
        self.fields['status'].initial = 'draft'
        self.fields['name'].required = True
        self.fields['organization'].required = True
        self.fields['target_domain'].required = True
        for field_name in ('name', 'organization', 'target_domain'):
            self.fields[field_name].widget.attrs['required'] = 'required'

    class Meta:
        model = Investigation
        fields = [
            'name', 'organization', 'target_domain', 'description',
            'scope', 'authorization_notes', 'assessment_date', 'status',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Example Organization Assessment'}),
            'organization': forms.TextInput(attrs={'placeholder': 'Organization name'}),
            'target_domain': forms.TextInput(attrs={'placeholder': 'example.com'}),
            'assessment_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Optional investigation description'}),
            'scope': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Optional authorized scope'}),
            'authorization_notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Optional authorization details'}),
        }
        labels = {
            'name': 'Name',
            'organization': 'Organization',
            'target_domain': 'Target domain',
            'assessment_date': 'Assessment date',
            'scope': 'Scope',
            'authorization_notes': 'Authorization notes',
            'description': 'Description',
            'status': 'Status',
        }


class CollectedDataForm(forms.ModelForm):
    class Meta:
        model = CollectedData
        fields = ['collected_value', 'source_url', 'notes', 'status', 'confidence']
        widgets = {
            'collected_value': forms.Textarea(attrs={'rows': 4}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class EvidenceForm(forms.ModelForm):
    class Meta:
        model = Evidence
        fields = ['file', 'description', 'source_url', 'collected_data']


class FindingForm(forms.ModelForm):
    class Meta:
        model = Finding
        fields = [
            'title', 'description', 'affected_asset', 'evidence', 'source_url',
            'impact', 'likelihood', 'severity', 'recommendation', 'status',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'evidence': forms.Textarea(attrs={'rows': 3}),
            'impact': forms.Textarea(attrs={'rows': 3}),
            'recommendation': forms.Textarea(attrs={'rows': 3}),
        }
