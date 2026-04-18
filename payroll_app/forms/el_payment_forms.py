from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from hr_app.models import department_models, designation_models
from . import choicess
from payroll_app.models import benefites_models,promotion_models,payroll_models,el_payment_models

class ELUploadForm(forms.Form):
    # time = forms.TimeField(required = True, widget=TimePickerInput(attrs={'type':'time'})) 
    file=forms.FileField(required = False)
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)       
                


class ELCalculationForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)       
                
                
class ELManualCreateForm(forms.ModelForm):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)             
    class Meta:
        model = el_payment_models.ELPayment
        fields = ('employee','gross_salary','attendance_day','total_el','designation','use_of_el')
        exclude = ('mother_organization','sister_organization','branch','created_date','created_user','basic','hr','other','current_year_el','current_year_amount','pre_year_el','pre_year_amount','total_el_amount','payable_amount','balance_el','month','year',)

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['month'].empty_label = "--SELECT--"
        self.fields['year'].empty_label = "--SELECT--"
       
       
        # self.fields['branch'].queryset = branch_models.Branches.objects.all()
        