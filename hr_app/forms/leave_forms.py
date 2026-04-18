from django import forms
from django.db.models import Q
from ..models import leave_models,employee_models,department_models,designation_models
from django.utils.translation import gettext_lazy as _
from django_select2 import forms as s2forms
import datetime
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from registration_app.models import user_models
from mother_organization_app.models import sister_organization_models,mother_organization_models,branch_models
from django.forms.widgets import HiddenInput
from . import choices
from datetime import date, timedelta
class DateInput(forms.DateInput):
    input_type = 'date'


class SuperUserLeaveAllocationsForm(forms.ModelForm):
    year=forms.ChoiceField(choices =choices.CHOICES,initial='2022')
    class Meta:
        model = leave_models.LeaveAllocations
        fields = ('leave_type','department','designation','allocated','year','mother_organization','sister_organization','branch')
        labels = {
            'leave_type' : "Leave Type",
            'allocated' :"Allocated Day",
            'year':"Year",
            'department':"Department",
            'designation':"Designation",
            'mother_organization':"Mother Organization",
            'sister_organization':"Sister Organization",
            'branch':"Branch"
              
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'department' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

                
                
class MotherUserLeaveAllocationsForm(forms.ModelForm):
    year=forms.ChoiceField(choices =choices.CHOICES,initial='2022')
    class Meta:
        model = leave_models.LeaveAllocations
        fields = ('leave_type','department','designation','allocated','year','sister_organization','branch')
        labels = {
            'leave_type' : "Leave Type",
            'allocated' :"Allocated Day",
            'year':"Year",
            'department':"Department",
            'designation':"Designation",
            'sister_organization':"Sister Organization",
            'branch':"Branch"
              
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        
        if 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id=int(self.data.get('department'))
                    self.fields['department'].queryset=department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                self.fields['designation'].queryset = designation_models.Designations.objects.all()
                

                
class SisterUserLeaveAllocationsForm(forms.ModelForm):
    year=forms.ChoiceField(choices =choices.CHOICES,initial='2022')
    class Meta:
        model = leave_models.LeaveAllocations
        fields = ('leave_type','department','designation','allocated','year','branch')
        labels = {
            'leave_type' : "Leave Type",
            'allocated' :"Allocated Day",
            'year':"Year",
            'department':"Department",
            'designation':"Designation",
            'branch':"Branch" 
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['department'].queryset=department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        if 'branch' in self.data and 'department' in self.data:
            try:
                branch_id=int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id=int(self.data.get('department'))
                    self.fields['department'].queryset=department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except:
                pass    
           
        elif self.instance.pk:
                self.fields['designation'].queryset = designation_models.Designations.objects.all()


class SisterUserLeaveAllocationsUpdateForm(forms.ModelForm):
    year=forms.ChoiceField(choices =choices.CHOICES,initial='2022')
    class Meta:
        model = leave_models.LeaveAllocations
        fields = ('leave_type','department','designation','allocated','year','branch')
        labels = {
            'leave_type' : "Leave Type",
            'allocated' :"Allocated Day",
            'year':"Year",
            'department':"Department",
            'designation':"Designation",
            'branch':"Branch"
              
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['department'].queryset=department_models.Departments.objects.all()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        if 'branch' in self.data and 'department' in self.data:
            try:
                branch_id=int(self.data.get('branch'))
                department_id=int(self.data.get('department'))
                self.fields['department'].queryset=department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['designation'].queryset = designation_models.Designations.objects.all()

class LeaveAllocationsForm(forms.ModelForm):
    year=forms.ChoiceField(choices =choices.CHOICES,initial='2022')
    class Meta:
        model = leave_models.LeaveAllocations
        fields = ('leave_type','department','designation','allocated','year',)
        labels = {
            'leave_type' : "Leave Type",
            'allocated' :"Allocated Day",
            'year':"Year",
            'department':"Department",
            'designation':"Designation",
           
              
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"

       
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        
        if 'department' in self.data:
            try:
                department_id=int(self.data.get('department'))
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['designation'].queryset = designation_models.Designations.objects.all()
        
        
        
class SuperUserApplicationForm(forms.ModelForm):
    reason = forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 3, 'cols': 15}))
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all(),required=False)
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all(),required=False)
    class Meta:
        model = leave_models.LeaveAplications
        fields = ('leave_type','from_date','to_date','work_handover','reason','employee','mother_organization','sister_organization','branch','department','designation')
        labels = {
            'leave_type' : "Leave Type",
            'from_date': "From Date",
            'to_date': "To Date",
            'work_handover':"Work Handover",
            'reason':"Reason",
            'employee':"employee",
            'mother_organization':"Mother Organization",
            'sister_organization':"Sister Organization",
            'branch':"Branch"
              
        },
    
    def __init__(self,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['work_handover'].empty_label = "--SELECT--"
        self.fields['leave_type'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['employee'].required=False
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['leave_type'].label = "Leave Type"
        self.fields['from_date'].label = "From Date"
        self.fields['to_date'].label = "To Date"
        self.fields['work_handover'].label = "Work Handover"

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
        self.fields['work_handover'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id)
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id)
                    self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')

                if self.data.get('designation'):
                    designation_id=int(self.data.get('designation'))
                    self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['work_handover'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class SuperUserApplicationUpdateForm(forms.ModelForm):
    reason = forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 3, 'cols': 15}))
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all(),required=False)
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all(),required=False)
    class Meta:
        model = leave_models.LeaveAplications
        fields = ('leave_type','from_date','to_date','work_handover','reason','employee','mother_organization','sister_organization','branch','status','department','designation')
        labels = {
            'leave_type' : "Leave Type",
            'from_date': "From Date",
            'to_date': "To Date",
            'work_handover':"Work Handover",
            'reason':"Reason",
            'employee':"employee",
            'mother_organization':"Mother Organization",
            'sister_organization':"Sister Organization",
            'branch':"Branch"
              
        },
    
    def __init__(self,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['work_handover'].empty_label = "--SELECT--"
        self.fields['leave_type'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['leave_type'].label = "Leave Type"
        self.fields['from_date'].label = "From Date"
        self.fields['to_date'].label = "To Date"
        self.fields['work_handover'].label = "Work Handover"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        # self.fields['work_handover'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id)
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id)
                    self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')

                if self.data.get('designation'):
                    designation_id=int(self.data.get('designation'))
                    self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['work_handover'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class MotherUserApplicationForm(forms.ModelForm):
    reason = forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 3, 'cols': 15}))
    class Meta:
        model = leave_models.LeaveAplications
        fields = ('leave_type','from_date','to_date','work_handover','reason','employee','sister_organization','branch')
        labels = {
            'leave_type' : "Leave Type",
            'from_date': "From Date",
            'to_date': "To Date",
            'work_handover':"Work Handover",
            'reason':"Reason",
            'employee':"employee",
            'sister_organization':"Sister Organization",
            'branch':"Branch"
              
        },
    
    def __init__(self,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['work_handover'].empty_label = "--SELECT--"
        self.fields['leave_type'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        self.fields['work_handover'].queryset = employee_models.Employees.objects.none()
        if 'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['work_handover'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

 
class SisterUserApplicationForm(forms.ModelForm):
    reason = forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 3, 'cols': 15}))
    class Meta:
        model = leave_models.LeaveAplications
        fields = ('leave_type','from_date','to_date','work_handover','reason','employee','branch')
        labels = {
            'leave_type' : "Leave Type",
            'from_date': "From Date",
            'to_date': "To Date",
            'work_handover':"Work Handover",
            'reason':"Reason",
            'employee':"employee",
            'branch':"Branch"
              
        },
    
    def __init__(self,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['work_handover'].empty_label = "--SELECT--"
        self.fields['leave_type'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
 
 
class ApplicationForm(forms.ModelForm):
    reason = forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 3, 'cols': 15}))
    class Meta:
        model = leave_models.LeaveAplications
        fields = ('leave_type','from_date','to_date','work_handover','reason','employee')
        labels = {
            'leave_type' : "Leave Type",
            'from_date': "From Date",
            'to_date': "To Date",
            'work_handover':"Work Handover",
            'reason':"Reason",
            'employee':"employee",
              
        },
    
    def __init__(self,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['work_handover'].empty_label = "--SELECT--"
        self.fields['leave_type'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
 

class RegularApplicationForm(forms.ModelForm):
    reason = forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 3, 'cols': 15}))
    class Meta:
        model = leave_models.LeaveAplications
        fields = ('leave_type','from_date','to_date','work_handover','reason')
        labels = {
            'leave_type' : "Leave Type",
            'from_date': "From Date",
            'to_date': "To Date",
            'work_handover':"Work Handover",
            'reason':"Reason",
              
        },
        max_date = (date.today() + timedelta(days=15)).strftime('%Y-%m-%d')
        min_date = (date.today() + timedelta(days=-3)).strftime('%Y-%m-%d')
        widgets = {
                'from_date': forms.DateInput(attrs={'type': 'date', 'min': min_date, 'max': max_date}),
                'to_date': forms.DateInput(attrs={'type': 'date', 'min': min_date, 'max': max_date}),
            }
    def __init__(self,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['work_handover'].empty_label = "--SELECT--"
        self.fields['leave_type'].empty_label = "--SELECT--"
        
class LeaveApplicationStatusManageForm(forms.Form):
    CHOICES=(
        (' ','--SELECT--'),
        ('Pending','Pending'),
        ('Approved','Approved'),
        ('Rejected','Rejected'),
        
    )
    action=forms.ChoiceField(choices=CHOICES,initial='--SELECT--')


class LeaveManageForm(forms.Form):
    CHOICES=(
        ('--SELECT--','--SELECT--'),
        ('Pending','Pending'),
        ('Approved','Approved'),
        ('Rejected','Rejected'),
        
    )
    comment= forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 3, 'cols': 100}))
    action=forms.ChoiceField(choices=CHOICES,initial='--SELECT--',)
    def __init__(self,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['action'].required = True


class BranchAdminCreateEranLeaveForms(forms.ModelForm):
    class Meta:
        model = leave_models.EranLeave
        fields = "__all__"
        # labels = {
        #     'name_en' : "Department Name (English)",
        #     'name_bn' : "Department Name (Bengali)",
        #     'code' :"Department Code",
        #     'short_name' : 'Department Short Name',            

        # }
        widgets = {
            'last_updated_date': DateInput(),
        }
        exclude = ('mother_organization', 'sister_organization', 'branch','after_payment_balance','previous_year_present','current_year_balance','total_balance','designation','basic','hr','other','gross_salary','one_day_salary','use_of_el','current_year_amount','total_amount' )
    def __init__(self,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"



class SuperUserEranLeaveForms(forms.ModelForm):
    class Meta:
        model = leave_models.EranLeave
        fields = "__all__"
        exclude = ('after_payment_balance','previous_year_present','current_year_balance','total_balance','designation','basic','hr','other','gross_salary','one_day_salary','use_of_el','current_year_amount','total_amount' )
        labels = {
            'mother_organization':"Mother Organization",
            'sister_organization':"Sister Organization",
            'branch':"Branch"
              
        }
        widgets = {
            'last_updated_date': DateInput(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SuperUserUpdateEranLeaveForms(forms.ModelForm):
    class Meta:
        model = leave_models.EranLeave
        fields = "__all__"
        exclude = ('after_payment_balance','previous_year_present','current_year_balance','total_balance','designation','basic','hr','other','gross_salary','one_day_salary','use_of_el','current_year_amount','total_amount' )
        labels = {
            'mother_organization':"Mother Organization",
            'sister_organization':"Sister Organization",
            'branch':"Branch"
              
        }
        widgets = {
            'last_updated_date': DateInput(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class MotherUserEranLeaveForms(forms.ModelForm):
    class Meta:
        model = leave_models.EranLeave
        fields = "__all__"
        exclude = ('mother_organization','after_payment_balance','previous_year_present','current_year_balance','total_balance','designation','basic','hr','other','gross_salary','one_day_salary','use_of_el','current_year_amount','total_amount' )
        labels = {
            'sister_organization':"Sister Organization",
            'branch':"Branch"
              
        }
        widgets = {
            'last_updated_date': DateInput(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()




class MotherUserUpdateEranLeaveForms(forms.ModelForm):
    class Meta:
        model = leave_models.EranLeave
        fields = "__all__"
        exclude = ('mother_organization','after_payment_balance','previous_year_present','current_year_balance','total_balance','designation','basic','hr','other','gross_salary','one_day_salary','use_of_el','current_year_amount','total_amount')
        labels = {
            'sister_organization':"Sister Organization",
            'branch':"Branch"
              
        }
        widgets = {
            'last_updated_date': DateInput(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SisterUserEranLeaveForms(forms.ModelForm):
    class Meta:
        model = leave_models.EranLeave
        fields = "__all__"
        exclude = ('mother_organization','sister_organization', )
        labels = {
            'sister_organization':"Sister Organization",
            'branch':"Branch"
              
        }
        widgets = {
            'last_updated_date': DateInput(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch'in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterUserUpdateEranLeaveForms(forms.ModelForm):
    class Meta:
        model = leave_models.EranLeave
        fields = "__all__"
        exclude = ('mother_organization','sister_organization', )
        labels = {
            'sister_organization':"Sister Organization",
            'branch':"Branch"
        }
        widgets = {
            'last_updated_date': DateInput(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        # self.fields['branch'].queryset = branch_models.Branches.objects.all()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        if 'branch'in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class SuperUserLeaveSearchForm(forms.ModelForm):
    class Meta:
        model = leave_models.LeaveAplications
        fields = ('leave_type','from_date','to_date','branch')
        labels = {
            'leave_type' : "Leave Type",
            'from_date': "From Date",
            'to_date': "To Date",
            'branch':"Branch"
              
        },
    
    def __init__(self,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['leave_type'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['leave_type'].label = "Leave Type"
        self.fields['from_date'].label = "From Date"
        self.fields['to_date'].label = "To Date"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()