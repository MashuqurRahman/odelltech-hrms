from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from hr_app.models import department_models, designation_models,working_place_models
from . import choicess
from payroll_app.models import benefites_models,promotion_models,payroll_models
class DateInput(forms.DateInput):
    input_type = 'date'

class TimePickerInput(forms.TimeInput):
    input_type = 'time'

class DateWiseForm(forms.Form):
    date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    from_time = forms.TimeField(required = True, widget=TimePickerInput(attrs={'type':'time'})) 
    to_time = forms.TimeField(required = True, widget=TimePickerInput(attrs={'type':'time'})) 
    # Work_place=forms.CharField(label='Work Place')
    # def __init__(self, *args, **kwargs):
            
    #     super().__init__(*args, **kwargs)
        
        # self.fields['Work_place'].required = False



class SuperUserSearchForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
  
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()

        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminSearchForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    work_place = forms.ModelChoiceField(queryset=working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch','work_place')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['work_place'].required = False
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        #self.fields['work_place'].empty_label = "--SELECTyyyyy--"
        # self.fields['work_place'].initial = None
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['work_place'].queryest = working_place_models.WorkingPlace.objects.none()

        
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                if self.data.get('work_place'):
                    work_place_id=int(self.data.get('work_place'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['work_place'].queryest=working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SisterAdminSearchForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch',)
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        
        self.fields['department'].queryset = department_models.Departments.objects.none()
        
        if 'branch' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
              
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
class BranchAdminSearchForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('work_place','department',)
        exclude = ('mother_organization','sister_organization','branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['work_place'].required = False
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['department'].required = False
        self.fields['department'].empty_label = "--SELECT--"
        
   


