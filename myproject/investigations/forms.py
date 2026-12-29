from django import forms
from .models import Investigation, CollectedData, Evidence, Finding


class InvestigationForm(forms.ModelForm):
    class Meta:
        model = Investigation
        fields = [
            'name', 'organization', 'target_domain', 'description',
            'scope', 'authorization_notes', 'assessment_date', 'status',
        ]
        widgets = {
            'assessment_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'scope': forms.Textarea(attrs={'rows': 3}),
            'authorization_notes': forms.Textarea(attrs={'rows': 3}),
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
