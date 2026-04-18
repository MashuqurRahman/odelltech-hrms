from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from hr_app.models import employee_models
from ..models import roaster_group_models,roaster_plan_models,working_shift_setup_models
from django.forms import formset_factory
from datetime import date,timedelta
class DateInput(forms.DateInput):
    input_type = 'date'


DAY_CHOICES = [
    ('','--SELECT--'),
    ('Friday', 'Friday'),
    ('Saturday', 'Saturday'),
    ('Sunday', 'Sunday'),
    ('Monday', 'Monday'),
    ('Tuesday', 'Tuesday'),
    ('Wednesday', 'Wednesday'),
    ('Thursday', 'Thursday'),
]

class BranchUserRoasterPlanCreateForm(forms.ModelForm):
    from_date= forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="From Date")
    to_date=forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="To Date")
    weekly_holiday=forms.MultipleChoiceField(choices=DAY_CHOICES, label="Select Weekly Holiday",required = False)
    class Meta:
        model = roaster_plan_models.RoastingPlans
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization','sister_organization','branch','date','holiday_reason','type')
        # labels = {
        #     'from_date' : "From Date",
        #     'to_date' : "To Date",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['group'].empty_label = "--SELECT--"
        self.fields['shift'].empty_label = "--SELECT--"

class ExtraHolidayaddForm(forms.Form):
    date=forms.DateField(required = False, widget=DateInput(attrs={'type':'date'}))
    reason=forms.CharField(max_length=250,required=False)
    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get('date')
        reason = cleaned_data.get('reason')

        if date and not reason:
            self.add_error('reason', 'This field is required when a date is provided.')

        return cleaned_data
        
ExtraFormSet = formset_factory(ExtraHolidayaddForm, extra=1)


class BranchUserRoasterPlanDeleteForm(forms.ModelForm):
    from_date= forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="From Date")
    to_date=forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="To Date")
    # weekly_holiday=forms.ChoiceField(choices=DAY_CHOICES, label="Select Weekly Holiday")
    class Meta:
        model = roaster_plan_models.RoastingPlans
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization','sister_organization','branch','date','holiday_reason','type','shift',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.fields['group'].empty_label = "--SELECT--"




class SisterUserRoasterPlanCreateForm(forms.ModelForm):
    from_date= forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="From Date")
    to_date=forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="To Date")
    weekly_holiday=forms.MultipleChoiceField(choices=DAY_CHOICES, label="Select Weekly Holiday",required = False)
    class Meta:
        model = roaster_plan_models.RoastingPlans
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization','sister_organization','date','holiday_reason','type')
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['group'].empty_label = "--SELECT--"
        self.fields['shift'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
  

  
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.none()
        self.fields['shift'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.none()
        
        if 'branch' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
                self.fields['shift'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SisterUserRoasterPlanDeleteForm(forms.ModelForm):
    from_date= forms.DateField(required = True, widget=DateInput(attrs={'type':'date','min': date.today()+timedelta(days=1)}),label="From Date")
    to_date=forms.DateField(required = True, widget=DateInput(attrs={'type':'date','min': date.today()+timedelta(days=1)}),label="To Date")
    # weekly_holiday=forms.ChoiceField(choices=DAY_CHOICES, label="Select Weekly Holiday")
    class Meta:
        model = roaster_plan_models.RoastingPlans
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization','sister_organization','date','holiday_reason','type','shift',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.fields['group'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
  

  
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['group'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.none()
        if 'branch' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherUserRoasterPlanCreateForm(forms.ModelForm):
    from_date= forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="From Date")
    to_date=forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="To Date")
    weekly_holiday=forms.MultipleChoiceField(choices=DAY_CHOICES, label="Select Weekly Holiday",required = False)
    class Meta:
        model = roaster_plan_models.RoastingPlans
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization','date','holiday_reason','type')
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['group'].empty_label = "--SELECT--"
        self.fields['shift'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
  
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].label = "Sister Organization"
  
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['shift'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.none()
        self.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
                self.fields['shift'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class MotherUserRoasterPlanDeleteForm(forms.ModelForm):
    from_date= forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="From Date")
    to_date=forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="To Date")
    # weekly_holiday=forms.ChoiceField(choices=DAY_CHOICES, label="Select Weekly Holiday")
    class Meta:
        model = roaster_plan_models.RoastingPlans
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization','date','holiday_reason','type','shift',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.fields['group'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
  
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].label = "Sister Organization"

  
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
  
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['group'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.none()
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SupperUserRoasterPlanCreateForm(forms.ModelForm):
    from_date= forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="From Date")
    to_date=forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="To Date")
    weekly_holiday=forms.MultipleChoiceField(choices=DAY_CHOICES, label="Select Weekly Holiday",required = False)
    class Meta:
        model = roaster_plan_models.RoastingPlans
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','date','holiday_reason','type')
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['group'].empty_label = "--SELECT--"
        self.fields['shift'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
  
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['shift'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.none()
        self.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
                self.fields['shift'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SupperUserRoasterPlanDeleteForm(forms.ModelForm):
    from_date= forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="From Date")
    to_date=forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="To Date")
    # weekly_holiday=forms.ChoiceField(choices=DAY_CHOICES, label="Select Weekly Holiday")
    log_delete=forms.BooleanField(
        required=False,
        label="Log Delete"
    )
    class Meta:
        model = roaster_plan_models.RoastingPlans
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','date','holiday_reason','type','shift',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.fields['group'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
  
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['group'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.none()
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
