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
    





class BranchUserDataPruningForm(forms.ModelForm):
    month = forms.ChoiceField(choices=choices.select_month)
    year = forms.ChoiceField(choices=choices.CHOICES)
    Work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = working_shift_setup_models.WorkHourControllers
        fields = ('weekly_maximum_hour','per_day_maximum_ot_hour','per_day_minimum_ot_hour','alert_hour','week_start_day','week_end_day',)
        exclude=('mother_organization','sister_organization','branch','active',)
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)
        self.fields['Work_place'].empty_label = "--SELECT--"
        self.fields['Work_place'].required = True
        self.fields['weekly_maximum_hour'].disabled = True
        self.fields['per_day_maximum_ot_hour'].disabled = True
        self.fields['per_day_minimum_ot_hour'].disabled = True
        self.fields['alert_hour'].disabled = True
        self.fields['week_start_day'].disabled = True
        self.fields['week_end_day'].disabled = True


class BranchUserDataPruningIndexForm(forms.ModelForm):
    month = forms.ChoiceField(choices=choices.select_month)
    year = forms.ChoiceField(choices=choices.CHOICES)
    Work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = working_shift_setup_models.WorkHourControllers
        fields = ('weekly_maximum_hour','per_day_maximum_ot_hour','per_day_minimum_ot_hour','alert_hour','week_start_day','week_end_day',)
        exclude=('mother_organization','sister_organization','branch','active',)
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)
        self.fields['Work_place'].empty_label = "--SELECT--"
        self.fields['Work_place'].required = True
        self.fields['weekly_maximum_hour'].disabled = True
        self.fields['per_day_maximum_ot_hour'].disabled = True
        self.fields['per_day_minimum_ot_hour'].disabled = True
        self.fields['alert_hour'].disabled = True
        self.fields['week_start_day'].disabled = True
        self.fields['week_end_day'].disabled = True