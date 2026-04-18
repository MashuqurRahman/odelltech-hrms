from django import forms
from odelltech_app.models import development_planning_models, choices,sprint_models
from registration_app.models import user_models

class SprintForm(forms.ModelForm):
    sprint = forms.ModelChoiceField(queryset=sprint_models.OdelltechSprints.objects.all(), required=False)
   
    class Meta:
        model = sprint_models.OdelltechSprints
        fields = ['sprint_start_date', 'sprint_end_date','per_day_cost']

        widgets = {
            'sprint_start_date': forms.DateInput(attrs={'type':'date'}),
            'sprint_end_date': forms.DateInput(attrs={'type':'date'}),
            
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in ['sprint_start_date', 'sprint_end_date']:
            self.fields[field].required = False

       