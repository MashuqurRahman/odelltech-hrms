from django import forms
from ..models import line_plans_models, line_list_models

class LinePlanningsForms(forms.ModelForm):
    lines=forms.ModelMultipleChoiceField(queryset=line_list_models.Line.objects.all())
    class Meta:
        model = line_plans_models.LinePlannings
        fields = '__all__'
        widgets = {
            'plan_start_date': forms.DateInput(attrs={'type': 'date'}),
            'plan_end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['plan'].empty_label = "--SELECT--"

class PlannedLinesForms(forms.ModelForm):
    class Meta:
        model = line_plans_models.PlannedLines
        fields = '__all__'

class LineQCsForms(forms.ModelForm):
    class Meta:
        model = line_plans_models.LineQCs
        fields = '__all__'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['qc'].empty_label = "--SELECT--"
        self.fields['unit'].empty_label = "--SELECT--"