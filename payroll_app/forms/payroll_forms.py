from django import forms
from payroll_app.models import payroll_models
from hr_app.models import department_models,employee_models
from django.utils.translation import gettext_lazy as _
# from django.forms import modelformset_factory,formset_factory
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models


class DateInput(forms.DateInput):
    input_type = 'date'

class SuperUserSalarySheetForm(forms.ModelForm):
    # late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        # fields = ('mother_organization','sister_organization','branch','department','employee','year','month','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process', 'late_count')
        fields = ('mother_organization','sister_organization','branch','department','employee','year','month',)
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].required = True
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['employee'].required = False
        # self.fields['late_count'].required = False
        # self.fields['late_count'].label =  "Time Based Remuneration"
        # self.fields['mercy_time'].label =  "Grace Period-Time"
        # self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data and 'department' in self.data:
            
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
                

class MotherAdminSalarySheetForm(forms.ModelForm):
    # late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        # fields = ('sister_organization','branch','department','employee','year','month','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process', 'late_count')
        fields = ('sister_organization','branch','department','employee','year','month',)
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['employee'].required = False
        # self.fields['late_count'].required = False
        # self.fields['late_count'].label =  "Time Based Remuneration"
        # self.fields['mercy_time'].label =  "Grace Period-Time"
        # self.fields['mercy_days'].label =  "Grace Period-Days"
        # self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch'in self.data and 'department' in self.data:
            
            try:
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])

                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
                

class SisterAdminSalarySheetForm(forms.ModelForm):
    # late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        # fields = ('branch','department','employee','year','month','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process', 'late_count')
        fields = ('branch','department','employee','year','month')
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['employee'].required = False
        # self.fields['late_count'].required = False
        # self.fields['late_count'].label =  "Time Based Remuneration"
        # self.fields['mercy_time'].label =  "Grace Period-Time"
        # self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch'in self.data and 'department' in self.data:
            
            try:
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])

                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class SisterAdminManualSalarySheetForm(forms.ModelForm):
    late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        # fields = ('branch','department','employee','year','month','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process', 'late_count')
        fields = ('branch','employee','year','month','on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process','total_present_day','cl','absent_day','over_time_hours','attendance_bonus_amount')
    
        labels = {
            'cl' : "Leave",
            'over_time_hours':"OT Hour",
            'attendance_bonus_amount':"Attendance Bonus"
        }

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['employee'].required = True
        self.fields['late_count'].required = False
        self.fields['late_count'].label =  "Time Based Remuneration"
        try:
            self.fields['mercy_time'].label =  "Grace Period-Time"
            self.fields['mercy_days'].label =  "Grace Period-Days"
        except:
            pass
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch'in self.data:
            try:
                branch_id = int(self.data['branch'])
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id)
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class BranchAdminSalarySheetForm(forms.ModelForm):
    # late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('department','employee','year','month',)
        # fields = ('department','employee','year','month','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process', 'late_count')
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = True
        self.fields['employee'].required = False
        # self.fields['late_count'].required = False
        # self.fields['late_count'].label =  "Time Based Remuneration"
        # self.fields['mercy_time'].label =  "Grace Period-Time"
        # self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'department' in self.data:
            
            try:
                department_id=int(self.data['department'])

                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
class BranchAdminManualSalarySheetForm(forms.ModelForm):
    # late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('employee','year','month','on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process','total_present_day','cl','absent_day','over_time_hours','attendance_bonus_amount')
    
        labels = {
            'cl' : "Leave",
            'over_time_hours':"OT Hour",
            'attendance_bonus_amount':"Attendance Bonus"
        }
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['employee'].required = True
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        
      




class SuperUserNewEmployeeSalarySheetForm(forms.ModelForm):
    late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('mother_organization','sister_organization','branch','department','employee','year','month','mercy_time', 'mercy_days','stamp', 'deduction_process', 'late_count')
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].required = True
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['employee'].required = False
        self.fields['late_count'].required = False
        self.fields['late_count'].label =  "Time Based Remuneration"
        self.fields['mercy_time'].label =  "Grace Period-Time"
        self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data and 'department' in self.data:
            
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
                

class MotherAdminNewEmployeeSalarySheetForm(forms.ModelForm):
    # late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        # fields = ('sister_organization','branch','department','employee','year','month','mercy_time', 'mercy_days', 'deduction_process', 'stamp', 'late_count')
        fields = ('sister_organization','branch','department','employee','year','month')
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['employee'].required = False
        # self.fields['late_count'].required = False
        # self.fields['late_count'].label =  "Time Based Remuneration"
        # self.fields['mercy_time'].label =  "Grace Period-Time"
        # self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch'in self.data and 'department' in self.data:
            
            try:
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])

                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
                

class SisterAdminNewEmployeeSalarySheetForm(forms.ModelForm):
    # late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        # fields = ('branch','department','employee','year','month','mercy_time', 'mercy_days','stamp', 'deduction_process', 'late_count')
        fields = ('branch','department','employee','year','month',)
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['employee'].required = False
        # self.fields['late_count'].required = False
        # self.fields['late_count'].label =  "Time Based Remuneration"
        # self.fields['mercy_time'].label =  "Grace Period-Time"
        # self.fields['mercy_days'].label =  "Grace Period-Days"

        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch'in self.data and 'department' in self.data:
            
            try:
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])

                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class BranchAdminNewEmployeeSalarySheetForm(forms.ModelForm):
    # late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        # fields = ('department','employee','year','month','mercy_time', 'mercy_days', 'stamp', 'deduction_process', 'late_count')
        fields = ('department','employee','year','month')
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = True
        self.fields['employee'].required = False
        # self.fields['late_count'].required = False
        # self.fields['late_count'].label =  "Time Based Remuneration"
        # self.fields['mercy_time'].label =  "Grace Period-Time"
        # self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'department' in self.data:
            
            try:
                department_id=int(self.data['department'])

                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
class BranchAdminNewEmployeePartialSalarySheetForm(forms.ModelForm):
    late_count = forms.BooleanField()
    from_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    to_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('department','employee','year','mercy_time', 'mercy_days', 'stamp', 'deduction_process', 'late_count')
        exclude = ('month',)

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = True
        self.fields['employee'].required = False
        self.fields['late_count'].required = False
        self.fields['late_count'].label =  "Time Based Remuneration"
        self.fields['mercy_time'].label =  "Grace Period-Time"
        self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'department' in self.data:
            
            try:
                department_id=int(self.data['department'])

                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        



class SuperUserSalarySheetNewORLeftForm(forms.ModelForm):
    late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('mother_organization','sister_organization','branch','department','employee','year','month','mercy_time', 'mercy_days', 'stamp', 'deduction_process', 'late_count')
        

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['employee'].required = False
        self.fields['late_count'].required = False
        self.fields['late_count'].label =  "Time Based Remuneration"
        self.fields['mercy_time'].label =  "Grace Period-Time"
        self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data and 'department' in self.data:
            
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])
            
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
                



class SuperUserSalarySheetLefteeForm(forms.ModelForm):
    late_count = forms.BooleanField()
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('mother_organization','sister_organization','branch','department','year','month','mercy_time', 'mercy_days', 'stamp', 'deduction_process', 'late_count')
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        # self.fields['employee'].required = False
        self.fields['late_count'].required = False
        self.fields['late_count'].label =  "Time Based Remuneration"
        self.fields['mercy_time'].label =  "Grace Period-Time"
        self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        # self.fields['employee'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data and 'department' in self.data:
            
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])
            
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                # self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class DateInput(forms.DateInput):
    input_type = 'date'

class BranchAdminPartialSalarySheetForm(forms.ModelForm):
    late_count = forms.BooleanField()
    from_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    to_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('department','employee','year','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process', 'late_count','from_date','to_date')
        exclude = ('month',)

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = True
        self.fields['employee'].required = False
        self.fields['late_count'].required = False
        self.fields['late_count'].label =  "Time Based Remuneration"
        self.fields['mercy_time'].label =  "Grace Period-Time"
        self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'department' in self.data:
            
            try:
                department_id=int(self.data['department'])

                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass 

class SuperUserPartialSalarySheetForm(forms.ModelForm):
    late_count = forms.BooleanField()
    from_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    to_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('mother_organization','sister_organization','branch','department','employee','year','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process', 'late_count')
        exclude = ('month',)

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].required = True
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['employee'].required = False
        self.fields['late_count'].required = False
        self.fields['late_count'].label =  "Time Based Remuneration"
        self.fields['mercy_time'].label =  "Grace Period-Time"
        self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data and 'department' in self.data:
            
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminPartialSalarySheetForm(forms.ModelForm):
    late_count = forms.BooleanField()
    from_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    to_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('sister_organization','branch','department','employee','year','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process', 'late_count')
        exclude = ('month',)

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['employee'].required = False
        self.fields['late_count'].required = False
        self.fields['late_count'].label =  "Time Based Remuneration"
        self.fields['mercy_time'].label =  "Grace Period-Time"
        self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch'in self.data and 'department' in self.data:
            
            try:
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])

                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterAdminPartialSalarySheetForm(forms.ModelForm):
    late_count = forms.BooleanField()
    from_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    to_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('branch','department','employee','year','mercy_time', 'mercy_days', 'on_which_penalty_permanent', 'on_which_penalty_provision','stamp', 'deduction_process', 'late_count')
        exclude = ('month',)

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['employee'].required = False
        self.fields['late_count'].required = False
        self.fields['late_count'].label =  "Time Based Remuneration"
        self.fields['mercy_time'].label =  "Grace Period-Time"
        self.fields['mercy_days'].label =  "Grace Period-Days"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch'in self.data and 'department' in self.data:
            
            try:
                branch_id = int(self.data['branch'])
                department_id=int(self.data['department'])

                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class BranchAdminManualLefteeSalarySheetForm(forms.ModelForm):
    After_Leftee = forms.IntegerField()
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('employee','year','month','stamp', 'deduction_process','total_present_day','cl','absent_day','over_time_hours','mercy_days','mercy_time')
        labels = {
            'cl' : "Leave",
            'over_time_hours':"OT Hour"
        }
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['employee'].required = True
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        


class SisterAdminLefteeManualSalarySheetForm(forms.ModelForm):
    After_Leftee = forms.IntegerField()
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('branch','employee','year','month','stamp', 'deduction_process','total_present_day','cl','absent_day','over_time_hours','mercy_days','mercy_time')
        labels = {
            'cl' : "Leave",
            'over_time_hours':"OT Hour"
        }

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = False
        self.fields['employee'].required = True
        # self.fields['late_count'].required = False
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        
        if 'branch'in self.data:
            try:
                branch_id = int(self.data['branch'])
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id)
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminLefteeManualSalarySheetForm(forms.ModelForm):
    After_Leftee = forms.IntegerField()
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('sister_organization','branch','employee','year','month','stamp', 'deduction_process','total_present_day','cl','absent_day','over_time_hours','mercy_days','mercy_time')
        labels = {
            'cl' : "Leave",
            'over_time_hours':"OT Hour"
        }

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['employee'].required = True
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        
        if 'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id)
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SupperAdminLefteeManualSalarySheetForm(forms.ModelForm):
    After_Leftee = forms.IntegerField()
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('mother_organization','sister_organization','branch','employee','year','month','stamp', 'deduction_process','total_present_day','cl','absent_day','over_time_hours','mercy_days','mercy_time')
        labels = {
            'cl' : "Leave",
            'over_time_hours':"OT Hour"
        }

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['employee'].required = True
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id)
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()