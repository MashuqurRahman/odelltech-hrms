from secrets import choice
from django import forms
from ..models import attendance_log_models
from django.utils.translation import gettext_lazy as _
from hr_app.models import department_models,employee_models, attendance_device_models, designation_models,working_place_models
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from .choices import log_type_choices
from ..forms import choices
class DateInput(forms.DateInput):
    input_type = 'date'
    
class SuperUserAttendenceLogCreateForm(forms.ModelForm):
   
    log_type = forms.ChoiceField(choices = log_type_choices)
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all(), empty_label="--SELECT--")
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.none(), empty_label="--SELECT--")
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.none(), empty_label="--SELECT--")
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.none(),required=False,empty_label="--SELECT--")
    employee=forms.ModelChoiceField(queryset= employee_models.Employees.objects.none(),required=False,empty_label="--SELECT--")
    device_id=forms.ModelChoiceField(queryset= attendance_device_models.AttendanceDevices.objects.none(),required=True,empty_label="--SELECT--")
    datetime = forms.DateTimeField()
    class Meta:
        model = attendance_log_models.AttendanceLogs
        fields = ('mother_organization','sister_organization','branch','department','employee','device_id','log_type', 'datetime')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['device_id'].empty_label = "--SELECT--"
        
        self.fields['sister_organization'].queryset=sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset=branch_models.Branches.objects.none()
        self.fields['department'].queryset= department_models.Departments.objects.none()
        self.fields['employee'].queryset= employee_models.Employees.objects.none()
        self.fields['device_id'].queryset = attendance_device_models.AttendanceDevices.objects.none()

        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
                
                
                self.fields['device_id'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        

                

class MotherAdminAttendenceLogCreateForm(forms.ModelForm):
   
    log_type = forms.ChoiceField(choices = log_type_choices)
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all(), empty_label="--SELECT--")
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.none(), empty_label="--SELECT--")
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.none(),required=False,empty_label="--SELECT--")
    employee=forms.ModelChoiceField(queryset= employee_models.Employees.objects.none(),required=False,empty_label="--SELECT--")
    device_id=forms.ModelChoiceField(queryset= attendance_device_models.AttendanceDevices.objects.none(),required=True,empty_label="--SELECT--")
    datetime = forms.DateTimeField()
    class Meta:
        model = attendance_log_models.AttendanceLogs
        fields = ('sister_organization','branch','department','employee','device_id','log_type', 'datetime')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['device_id'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset=branch_models.Branches.objects.none()
        self.fields['department'].queryset= department_models.Departments.objects.none()
        self.fields['employee'].queryset= employee_models.Employees.objects.none()
        self.fields['device_id'].queryset = attendance_device_models.AttendanceDevices.objects.none()

        if 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
                
                
                self.fields['device_id'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
            
            

class SisterAdminAttendenceLogCreateForm(forms.ModelForm):

    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all(), empty_label="--SELECT--")

    employee=forms.ModelChoiceField(queryset= employee_models.Employees.objects.all(),required=False,empty_label="--SELECT--")
    #device_id=forms.ModelChoiceField(queryset= attendance_device_models.AttendanceDevices.objects.none(),required=True,empty_label="--SELECT--")
    date = forms.DateField(required=True)
    in_time = forms.TimeField(required=True)
    out_time = forms.TimeField(required=True)
    class Meta:
        model = attendance_log_models.AttendanceLogs
        fields = ('branch','employee','date',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].required = False
        self.fields['employee'].required = True
        #self.fields['device_id'].empty_label = "--SELECT--"
        
        #self.fields['employee'].queryset= employee_models.Employees.objects.none()
        #self.fields['device_id'].queryset = attendance_device_models.AttendanceDevices.objects.none()

        if 'branch' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset


   
   
class BranchAdminAttendenceLogCreateForm(forms.ModelForm):
    in_time = forms.TimeField(required=True)
    out_time = forms.TimeField(required=True)
    class Meta:
        model = attendance_log_models.AttendanceLogs
        fields = ('employee', 'date', )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
   
    # log_type = forms.ChoiceField(choices = log_type_choices,required=True)
    # department=forms.ModelChoiceField(queryset= department_models.Departments.objects.all(),required=False,empty_label="--SELECT--")
    # # employee=forms.ModelChoiceField(queryset= employee_models.Employees.objects.none(),required=True,empty_label="--SELECT--")
    # # device_id=forms.ModelChoiceField(queryset= attendance_device_models.AttendanceDevices.objects.all(),required=False,empty_label="--SELECT--")
    # date = forms.DateField(required=True)
    # time = forms.TimeField(required=True)
    # class Meta:
    #     model = attendance_log_models.AttendanceLogs
    #     fields = ('department','employee','log_type', )

    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)

    #     self.fields['employee'].empty_label = "--SELECT--"
        # self.fields['device_id'].empty_label = "--SELECT--"
        # self.fields['datetime'].required=True
        # self.fields['employee'].queryset= employee_models.Employees.objects.all()
        # self.fields['device_id'].queryset = attendance_device_models.AttendanceDevices.objects.all()

        # if'department' in self.data:
        #     try:
        #         department_id = int(self.data.get('department'))
                
        #         self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
        #     except (ValueError, TypeError):
        #         pass  # invalid input from the client; ignore and fallback to empty City queryset

   
   
   
class SuperUserAttendenceLogSearchForm(forms.Form):
   
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all(), empty_label="--SELECT--")
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.none(), empty_label="--SELECT--")
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.none(), empty_label="--SELECT--")
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.none(),required=False,empty_label="--SELECT--")
    designation=forms.ModelChoiceField(queryset= designation_models.Designations.objects.none(),required=False,empty_label="--SELECT--")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
            
class SuperUserAttendenceLogDelateSearchForm(forms.Form):
   
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all(), empty_label="--SELECT--")
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.none(), empty_label="--SELECT--")
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.none(), empty_label="--SELECT--")
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.none(),required=False,empty_label="--SELECT--")
    designation=forms.ModelChoiceField(queryset= designation_models.Designations.objects.none(),required=False,empty_label="--SELECT--")
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.none(),required=False,empty_label="--SELECT--")
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
            
            
            

class MotherAadminAttendenceLogSearchForm(forms.Form):
   
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all(), empty_label="--SELECT--")
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.none(), empty_label="--SELECT--")
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.none(),required=False,empty_label="--SELECT--")
    designation=forms.ModelChoiceField(queryset= designation_models.Designations.objects.none(),required=False,empty_label="--SELECT--")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  


class SisterAadminAttendenceLogSearchForm(forms.Form):
   
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all(), empty_label="--SELECT--")
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.none(),required=False,empty_label="--SELECT--")
    designation=forms.ModelChoiceField(queryset= designation_models.Designations.objects.none(),required=False,empty_label="--SELECT--")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'branch' in self.data and 'department' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass
            
            
class BranchAadminAttendenceLogSearchForm(forms.Form):
   
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.all(),required=False,empty_label="--SELECT--")
    designation=forms.ModelChoiceField(queryset= designation_models.Designations.objects.none(),required=False,empty_label="--SELECT--")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'department' in self.data:
            try:
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass
                

class SuperUserAttendenceLogUpdateForm(forms.ModelForm):
   
    class Meta:
        model = attendance_log_models.AttendanceLogs
        fields = ('employee', 'date', 'in_time', 'out_time', )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        
   
class AttendenceLogUpdateForm(forms.Form):

    check_in=forms.DateTimeField(input_formats=["%Y-%m-%d %I:%M %p"])
    check_out=forms.DateTimeField(input_formats=["%Y-%m-%d %I:%M %p"])
    

class AttendenceLogFilterForm(forms.Form):
    from_date= forms.DateField()
    to_date=forms.DateField()


class OTDeductionForm(forms.Form):
    employee=forms.ModelChoiceField(queryset= employee_models.Employees.objects.all(),required=False,empty_label="--SELECT--")
    emplyment_status=forms.ChoiceField(choices = choices.employment_status,required=True)
    Ot_hour=forms.IntegerField()
    from_date= forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    to_date=forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all(),required=False,empty_label="--SELECT--")

