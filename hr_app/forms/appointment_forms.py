
from django import forms
from payroll_app.models import benefites_models,promotion_models,payroll_models
from hr_app.models import department_models,employee_models,designation_models
from django.utils.translation import gettext_lazy as _
from django.forms import modelformset_factory,formset_factory
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from . import choices
from django.contrib.auth import get_user_model
class SuperUserEmployeeApointmentForm(forms.ModelForm):
    designation=forms.ModelChoiceField(queryset= designation_models.Designations.objects.all(),required=False)
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('mother_organization','sister_organization','branch','department','employee','designation')
        exclude = ('year','month','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp','deduction_process')

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['employee'].required = True
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data and 'department' in self.data and 'designation' in self.data:
            
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])
                designation_id=int(self.data['designation'])
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset=designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherUserEmployeeApointmentForm(forms.ModelForm):
    designation=forms.ModelChoiceField(queryset= designation_models.Designations.objects.all(),required=False)
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('sister_organization','branch','department','employee','designation')
        exclude = ('year','mother_organization','month','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp','deduction_process')

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['employee'].required = True
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"



        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch'in self.data and 'department' in self.data and 'designation' in self.data:
            
            try:
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])
                designation_id=int(self.data['designation'])
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset=designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class SisterUserEmployeeApointmentForm(forms.ModelForm):
    designation=forms.ModelChoiceField(queryset= designation_models.Designations.objects.all(),required=False)
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('branch','department','employee','designation')
        exclude = ('year','mother_organization','sister_organization','month','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp','deduction_process')

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['employee'].required = True
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"


        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch'in self.data and 'department' in self.data and 'designation' in self.data:
            
            try:
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])
                designation_id=int(self.data['designation'])
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset=designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class UserEmployeeApointmentForm(forms.ModelForm):
    designation=forms.ModelChoiceField(queryset= designation_models.Designations.objects.all(),required=False)
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('department','employee','designation')
        exclude = ('year','branch','mother_organization','sister_organization','month','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp','deduction_process')

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['employee'].required = True
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['department'].queryset = department_models.Departments.objects.all()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'department' in self.data and 'designation' in self.data:
            
            try:
                department_id=int(self.data['department'])
                designation_id=int(self.data['designation'])
                self.fields['designation'].queryset=designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class AppointmentSelectForm(forms.Form):
    Appointment = forms.ChoiceField(choices=choices.select_appointment_letter)
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['Appointment'].required = False




class BranchAdminSingleEmployeeWiseForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('employee','department', 'designation')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = True
        
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        
        if 'department' in self.data and 'designation' in self.data:
            try:
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  
        
