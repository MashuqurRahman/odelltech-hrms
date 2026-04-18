from django import forms
from payroll_app.models import benefites_models,promotion_models,choices
from . import choicess
from hr_app.models import department_models,employee_models,designation_models
from django.utils.translation import gettext_lazy as _
from django.forms import modelformset_factory,formset_factory
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from attendance_app.models import working_shift_setup_models

class SalaryComparisonForm(forms.Form):

    branch=forms.ModelMultipleChoiceField(queryset=branch_models.Branches.objects.all(),required=True, initial=[2,3,5,7,11,16,17] )
    employment_status = forms.ChoiceField(choices=choicess.employee_status)
    disbursement_status = forms.ChoiceField(choices=choices.disbursement_status_choices)
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)


    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)
        
        self.fields['disbursement_status'].required = False
        self.fields['employment_status'].required = True

    