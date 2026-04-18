from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django.contrib.auth import get_user_model
from attendance_app.models import attendance_divice_log_models
from hr_app.models import department_models, designation_models, employee_models,working_place_models
from attendance_app.models import attendance_log_models
class DateInput(forms.DateInput):
    input_type = 'date'
    


class PerdaySalaryCostingReportForm(forms.Form):
    date=forms.DateField()
    Work_place=forms.ModelChoiceField(queryset=working_place_models.WorkingPlace.objects.all())
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)
        
        self.fields['Work_place'].required = False
        self.fields['Work_place'].empty_label = "--SELECT--"