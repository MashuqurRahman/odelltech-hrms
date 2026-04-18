from django import forms
from hr_app.models import department_models,employee_models,designation_models
from payroll_app.models import night_ot_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django.forms import modelformset_factory,formset_factory

class SuperUserNightOTDeductionTimeForm(forms.ModelForm):
    class Meta:
        model = night_ot_models.NightOTDeductionTime
        fields = '__all__'
        labels = {
            'night_ot_time_deduct' : "OT Minute",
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


class SuperUserUpdateNightOTDeductionTimeForm(forms.ModelForm):
    class Meta:
        model = night_ot_models.NightOTDeductionTime
        fields = '__all__'
        labels = {
            'night_ot_time_deduct' : "OT Minute",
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


class MotherAdminNightOTDeductionTimeForms(forms.ModelForm):
    class Meta:
        model = night_ot_models.NightOTDeductionTime
        fields = '__all__'
        exclude = ('mother_organization', )
        labels = {
            'night_ot_time_deduct' : "OT Minute",
        }

        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
       

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminUpdateNightOTDeductionTimeForms(forms.ModelForm):
    class Meta:
        model = night_ot_models.NightOTDeductionTime
        fields = '__all__'
        exclude = ('mother_organization', )
        labels = {
            'night_ot_time_deduct' : "OT Minute",
        }

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterAdminNightOTDeductionTimeForms(forms.ModelForm):
    class Meta:
        model = night_ot_models.NightOTDeductionTime
        fields = "__all__"
        exclude = ('mother_organization', 'sister_organization', )
        labels = {
            'night_ot_time_deduct' : "OT Minute",
        }
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterAdminNightOTDeductionTimeForms(forms.ModelForm):
    class Meta:
        model = night_ot_models.NightOTDeductionTime
        
        fields = "__all__"
        exclude = ('mother_organization', 'sister_organization', )
        labels = {
            'night_ot_time_deduct' : "OT Minute",
        }
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
     
class BranchAdminNightOTDeductionTimeForms(forms.ModelForm):
    class Meta:
        model = night_ot_models.NightOTDeductionTime
        fields = "__all__"
        exclude = ('mother_organization', 'sister_organization', 'branch', )
        labels = {
            'night_ot_time_deduct' : "OT Minute",
        }
class DateInput(forms.DateInput):
    input_type = 'date'

class BranchAdminOTTimeCreateForm(forms.ModelForm):
    from_out_time= forms.TimeField(required = True, widget=DateInput(attrs={'type':'time',"class":"form-control"}))
    to_out_time= forms.TimeField(required = True, widget=DateInput(attrs={'type':'time',"class":"form-control"}))
    date= forms.DateField(required =True, widget=DateInput(attrs={'type':'date',"class":"form-control"}))
    deduct_ot_hour=forms.ModelChoiceField(queryset=night_ot_models.NightOTDeductionTime.objects.all(),required =True)
    class Meta:
        model = employee_models.LefteeSheet
        fields = ('department', 'designation', 'employee','from_out_time','date','deduct_ot_hour','to_out_time')
        exclude = ('process', 'number_of_days', )
    
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        
        if 'department' in self.data and 'designation' in self.data:
            try:
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SisterAdminOTTimeCreateForm(forms.ModelForm):
    out_time= forms.TimeField(required = True, widget=DateInput(attrs={'type':'time',"class":"form-control"}))
    date= forms.DateField(required =True, widget=DateInput(attrs={'type':'date',"class":"form-control"}))
    deduct_ot_hour=forms.ModelChoiceField(queryset=night_ot_models.NightOTDeductionTime.objects.all(),required =True)
    class Meta:
        model = employee_models.LefteeSheet
        fields = ('branch','department', 'designation', 'employee','out_time','date','deduct_ot_hour')
        exclude = ('process', 'number_of_days', )
    
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # self.fields['department'].queryset = department_models.Departments.objects.none()
        # self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminOTTimeCreateForm(forms.ModelForm):
    out_time= forms.TimeField(required = True, widget=DateInput(attrs={'type':'time',"class":"form-control"}))
    date= forms.DateField(required =True, widget=DateInput(attrs={'type':'date',"class":"form-control"}))
    deduct_ot_hour=forms.ModelChoiceField(queryset=night_ot_models.NightOTDeductionTime.objects.all(),required =True)
    class Meta:
        model = employee_models.LefteeSheet
        fields = ('sister_organization','branch','department', 'designation', 'employee','out_time','date','deduct_ot_hour')
        exclude = ('process', 'number_of_days', )
    
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id)
                if 'branch' in self.data:
                    try:
                        branch_id = int(self.data.get('branch'))
                        if'department' in self.data:
                            department_id = int(self.data.get('department'))
                            self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                            self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                        self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
                    except:
                        pass

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SuperUserOTTimeCreateForm(forms.ModelForm):
    out_time= forms.TimeField(required = True, widget=DateInput(attrs={'type':'time',"class":"form-control"}))
    date= forms.DateField(required =True, widget=DateInput(attrs={'type':'date',"class":"form-control"}))
    deduct_ot_hour=forms.ModelChoiceField(queryset=night_ot_models.NightOTDeductionTime.objects.all(),required =True)
    class Meta:
        model = employee_models.LefteeSheet
        fields = ('mother_organization','sister_organization','branch','department', 'designation', 'employee','out_time','date','deduct_ot_hour')
        exclude = ('process', 'number_of_days', )
    
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                if self.data.get('designation'):
                    designation_id = int(self.data.get('designation'))
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                if self.data.get('designation'):
                    self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
    