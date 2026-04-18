from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models

from ..models import working_shift_setup_models
class SuperUserCreateShiftForm(forms.ModelForm):
    class Meta:
        model = working_shift_setup_models.WorkingShiftSetup
        fields = '__all__'
        widgets = {
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'over_time_boundary': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),

            'tiffin_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'night_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'single_punch_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),

        }
        labels = {
            'overtime_counting_mintue' : "Floor Mintue",
        }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()




class SuperUserUpdateShiftForm(forms.ModelForm):
   
    class Meta:
        model = working_shift_setup_models.WorkingShiftSetup
        fields = '__all__'
        widgets = {
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'over_time_boundary': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            
            'tiffin_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'night_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'single_punch_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            

        }
        
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminCreateShiftForms(forms.ModelForm):
    class Meta:
        model = working_shift_setup_models.WorkingShiftSetup
        fields = '__all__'
        widgets = {
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'over_time_boundary': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            
            'tiffin_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'night_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'single_punch_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),

        }
        exclude = ('mother_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminUpdateShiftForms(forms.ModelForm):
    class Meta:
        model = working_shift_setup_models.WorkingShiftSetup
        fields = '__all__'
        widgets = {
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'over_time_boundary': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            
            'tiffin_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'night_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'single_punch_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),

        }
        exclude = ('mother_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterAdminCreaetShiftForms(forms.ModelForm):
    class Meta:
        model = working_shift_setup_models.WorkingShiftSetup
        
        fields = "__all__"
        widgets = {
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'over_time_boundary': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            
            'tiffin_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'night_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'single_punch_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),

        }
        exclude = ('mother_organization', 'sister_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()

class BranchAdminCreaetShiftForms(forms.ModelForm):
    class Meta:
        model = working_shift_setup_models.WorkingShiftSetup
        
        fields = "__all__"
        widgets = {
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'over_time_boundary': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'lunch_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_start': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'evening_break_end': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'tiffin_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'night_bill_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
            'single_punch_time': forms.TimeInput(attrs={'class': 'form-control', 'type':'time'}),
        }
        exclude = ('mother_organization', 'sister_organization', 'branch', )





class SuperUserCreateWorkHourControllerForm(forms.ModelForm):
    class Meta:
        model = working_shift_setup_models.WorkHourControllers
        fields = '__all__'
        widgets = {
            'weekly_maximum_hour': forms.NumberInput(attrs={'min': '0'}),
            'per_day_maximum_ot_hour': forms.NumberInput(attrs={'min': '0'}),
            'per_day_minimum_ot_hour': forms.NumberInput(attrs={'min': '0'}),
            'alert_hour': forms.NumberInput(attrs={'min': '0'}),
        }
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SuperUserUpdateWorkHourControllerForm(forms.ModelForm):
    class Meta:
        model = working_shift_setup_models.WorkHourControllers
        fields = '__all__'
        widgets = {
            'weekly_maximum_hour': forms.NumberInput(attrs={'min': '0'}),
            'per_day_maximum_ot_hour': forms.NumberInput(attrs={'min': '0'}),
            'per_day_minimum_ot_hour': forms.NumberInput(attrs={'min': '0'}),
            'alert_hour': forms.NumberInput(attrs={'min': '0'}),
        }
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['branch'].empty_label = "--SELECT--"

        # self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
