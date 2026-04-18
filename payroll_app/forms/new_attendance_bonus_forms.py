from django import forms
from mother_organization_app.models import branch_models
from hr_app.models import department_models, designation_models
from ..models import attendance_bonous_models

class SuperUserAttendanceBonusModeCreate(forms.ModelForm):
    class Meta:
        model = attendance_bonous_models.AttendanceBonousModes
        fields = '__all__'
    
    def __init__(self, *args, **kwargs):            
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['attendance_bonous_mode'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all() 
        self.fields['branch'].required = True
        self.fields['attendance_bonous_mode'].required = True

class SuperUserAttendanceBonusModeUpdate(forms.ModelForm):
    class Meta:
        model = attendance_bonous_models.AttendanceBonousModes
        fields = '__all__'
    
    def __init__(self, *args, **kwargs):            
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['attendance_bonous_mode'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all() 
        self.fields['branch'].required = True
        self.fields['attendance_bonous_mode'].required = True

class SuperUserAttendanceBonusRangeCreate(forms.ModelForm):
    class Meta:
        model = attendance_bonous_models.AttendanceBonusRanges
        fields = '__all__'
    
    def __init__(self, *args, **kwargs):            
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = attendance_bonous_models.AttendanceBonousModes.objects.filter(attendance_bonous_mode = 'Salary Wise') 
        self.fields['min_salary'].required = True
        self.fields['max_salary'].required = True
        self.fields['attendance_bonus_amount'].required = True

class SuperUserAttendanceBonusRangeUpdate(forms.ModelForm):
    class Meta:
        model = attendance_bonous_models.AttendanceBonusRanges
        fields = '__all__'
    
    def __init__(self, *args, **kwargs):            
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = attendance_bonous_models.AttendanceBonousModes.objects.filter(attendance_bonous_mode = 'Salary Wise') 
        self.fields['min_salary'].required = True
        self.fields['max_salary'].required = True
        self.fields['attendance_bonus_amount'].required = True  

class SuperUserSalaryWiseDesignationCreate(forms.ModelForm):
    class Meta:
        model = attendance_bonous_models.SalarywiseDesignition
        fields = '__all__'

    def __init__(self, *args, **kwargs):            
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['department'].required = False
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['designation'].required = False
        self.fields['branch'].queryset = attendance_bonous_models.AttendanceBonousModes.objects.filter(attendance_bonous_mode = 'Salary Wise') 
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()

        if 'branch' in self.data and 'department' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class SuperUserSalaryWiseDesignationUpdate(forms.ModelForm):
    class Meta:
        model = attendance_bonous_models.SalarywiseDesignition
        fields = '__all__'

    def __init__(self, *args, **kwargs):            
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = attendance_bonous_models.AttendanceBonousModes.objects.filter(attendance_bonous_mode = 'Salary Wise') 
        self.fields['department'].queryset = department_models.Departments.objects.all()
        self.fields['designation'].queryset = designation_models.Designations.objects.all()

        if 'branch' in self.data and 'department' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



          