from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django.contrib.auth import get_user_model
from attendance_app.models import attendance_divice_log_models
from hr_app.models import department_models, designation_models, employee_models
from attendance_app.models import attendance_log_models

class DateInput(forms.DateInput):
    input_type = 'date'

class DateWiseForm(forms.Form):
    id_card_validity = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))

class SuperUserIdCardGeneratorForm(forms.Form):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    branch = forms.ModelChoiceField(queryset= branch_models.Branches.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['designation'].required = True
        self.fields['employee'].required = False
        
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        # self.fields['employee'].empty_label = "--SELECT--"
        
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
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()



class MotherUserIdCardGeneratorForm(forms.Form):
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    branch = forms.ModelChoiceField(queryset= branch_models.Branches.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['designation'].required = True
        self.fields['employee'].required = False
      
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        # self.fields['employee'].empty_label = "--SELECT--"
        

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterUserIdCardGeneratorForm(forms.Form):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    branch = forms.ModelChoiceField(queryset= branch_models.Branches.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
      
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        # self.fields['employee'].empty_label = "--SELECT--"
        

        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        # self.fields['department'].queryset = department_models.Departments.objects.none()
        # self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                #self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()




class BranchUserIdCardGeneratorForm(forms.Form):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        # self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['department'].queryset = department_models.Departments.objects.all()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        
        if 'department' in self.data and 'designation' in self.data:
            try:
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                if designation_id:
                    self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()