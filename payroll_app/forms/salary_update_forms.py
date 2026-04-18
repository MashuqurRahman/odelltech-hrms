from django import forms
from payroll_app.models import payroll_models
from hr_app.models import department_models,employee_models
from django.utils.translation import gettext_lazy as _
# from django.forms import modelformset_factory,formset_factory
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models


class DateInput(forms.DateInput):
    input_type = 'date'


        
class BranchAdminSalarySheetUpdateForm(forms.ModelForm):
    # late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        # exclude = ('employee','year','month','on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process','total_present_day','cl','absent_day','over_time_hours','attendance_bonus_amount')
        exclude = ('__all__')
    
        fields = ('total_working_day','total_present_day','weekly_holiday','general_holiday','cl','ml','ol','el','sl','ul','basic','house_rent','food','conveyance','medical','gross_salary','absent_day','over_time_hours','over_time_rate','night_bill','tiffin_bill','lunch_bill',)
    # def __init__(self, *args, **kwargs):
        
    #     super().__init__(*args, **kwargs)
    #     self.fields['employee'].required = True
    #     self.fields['employee'].empty_label = "--SELECT--"

    #     self.fields['employee'].queryset = employee_models.Employees.objects.all()