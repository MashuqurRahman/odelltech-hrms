from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from hr_app.models import department_models, designation_models,employee_models
from . import choicess


disbursement_status_choices=(
    ('', '--SELECT--'),
    ('first_phase', 'First Phase'),
    ('second_phase', 'Second Phase'),
   
    ('third_phase','Third Phase'),
)

class DateInput(forms.DateInput):
    input_type = 'date'


class SalaryYearMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
    status = forms.ChoiceField(choices=choicess.employment_status)
    
class FianlSalaryYearMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)


class FianlsuuperuserSalaryYearMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
    disbursement_status = forms.ChoiceField(choices=disbursement_status_choices)

class YearMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
    Work_place=forms.CharField(label='Work Place')
    
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)
        
        self.fields['Work_place'].required = False

class SalaryDisbursementChoiceForm(forms.Form):
    disbursement_status = forms.ChoiceField(choices=disbursement_status_choices)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['disbursement_status'].empty_label = "--SELECT--"

