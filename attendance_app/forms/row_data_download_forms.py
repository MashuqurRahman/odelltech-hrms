from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from ..models import working_shift_setup_models
from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django.contrib.auth import get_user_model
from attendance_app.models import attendance_divice_log_models
from hr_app.models import department_models, designation_models, employee_models,working_place_models
from attendance_app.models import attendance_log_models
from ..forms import choices
class DateInput(forms.DateInput):
    input_type = 'date'
    
class BranchUserRowDataForm(forms.Form):
    device_code=forms.CharField(label="Device Code")
    from_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    to_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))


class BranchUserRowDataForm(forms.ModelForm):
    device_code=forms.CharField(label="Device Code")
    from_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    to_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = attendance_log_models.EmployeePunchList
        fields = ('employee',)
        # exclude = ('create_by_user', 'updated_by_user','mother_organization','sister_organization','branch','date','holiday_reason','type')
        # labels = {
        #     'from_date' : "From Date",
        #     'to_date' : "To Date",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['employee'].required=False
        # self.fields['shift'].empty_label = "--SELECT--"

class BranchAdminUploadFileForm(forms.Form):
    file = forms.FileField()