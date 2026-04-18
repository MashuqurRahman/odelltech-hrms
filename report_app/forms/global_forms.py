from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from hr_app.models import department_models, designation_models,employee_models,working_place_models
from . import choicess

class SisterAdminSearchForms(forms.ModelForm):
    class Meta:
        model = get_user_model()
        
        fields = ('branch',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
class SuperUserSearchRowEmployeeWiseForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all(), required=False)
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch', 'employee',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['employee'].required = False
        
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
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
                print("employee", self.fields['employee'].queryset)

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
class MotherUserSearchRowEmployeeWiseForms(forms.ModelForm):
    # mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all(), required=False)
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['employee'].required = False
        
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))

                
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class SisterUserSearchRowEmployeeWiseForms(forms.ModelForm):
    # mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all(), required=False)
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['branch'].required = True
        self.fields['employee'].required = False
        

        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))

                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class BranchUserSearchRowEmployeeWiseForms(forms.ModelForm):
    # mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all(), required=False)
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('employee',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['employee'].required = False
        

        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
   
        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        
        if 'department' in self.data:
            try:
                department_id = int(self.data.get('department'))

                self.fields['employee'].queryset = employee_models.Employees.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class SuperUserSearchForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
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
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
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
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class SuperUserSearchInTimeOutTimeForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['work_place'].required = False
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SuperUserFinalSaalrySearchForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()

        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                


class SuperUserSearchLineWiseForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['work_place'].required = False
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()
        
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
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
class SuperUserSearchOTSummaryLineWiseForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['work_place'].required = False
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                

class MotherAdminSearchForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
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
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class MotherAdminSearchInTimeOutTimeForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())

    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['work_place'].required = False
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()

        
        if 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

disbursement_status_choices=(
    ('', '--SELECT--'),
    ('first_phase', 'First Phase'),
    ('second_phase', 'Second Phase'),
   
    ('third_phase','Third Phase'),
)

class MotherAdmin_final_SearchForms(forms.ModelForm):
    disbursement_status = forms.ChoiceField(choices=disbursement_status_choices)
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['disbursement_status'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()

        
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
             
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminSearchLineWiseForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['work_place'].required = False
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()             
                
class SisterAdminSearchForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch',)
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        if 'branch' in self.data and 'department' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class SisterAdminSearchInTimeOutTimeForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch',)
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['work_place'].required = False
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()

        
        if 'branch' in self.data and 'department' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
class SisterAdminSearchLineWiseForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch',)
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['work_place'].required = False
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()
        if 'branch' in self.data and 'department' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
                           


class BranchAdminSearchForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('department','designation',)
        exclude = ('mother_organization','sister_organization','branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        if 'department' in self.data:
            try:
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
            
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class BranchAdminSearchInTimeOutTimeForms(forms.ModelForm):
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('department','designation','work_place',)
        exclude = ('mother_organization','sister_organization','branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['work_place'].required = False
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        if 'department' in self.data:
            try:
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
            
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class BranchAdminSearchWagesForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee= forms.ModelChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('department','designation','employee',)
        exclude = ('mother_organization','sister_organization','branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        if 'department' in self.data:
            try:
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
            
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
status_choices=(
    ('', '--SELECT--'),
    ('running','Running'),
    ('resign','Resign'),
    ('left','Leftee'),
)
deduction_process=(
    ('','--SELECT--'),
    ('basic','Basic'),
    ('gross','Gross'),
)
class BranchAdminLateSummaryForms(forms.ModelForm):
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    emplyment_status=forms.ChoiceField(choices=status_choices)
    deduction_process=forms.ChoiceField(choices=deduction_process)
    class Meta:
        model = get_user_model()
        
        fields = ('work_place',)
        exclude = ('mother_organization','sister_organization','branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['work_place'].required = False
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['deduction_process'].label =  "Deduction Process"
        self.fields['emplyment_status'].label =  "Emplyment Status"

        
class SisterAdminLateSummaryForms(forms.ModelForm):
    emplyment_status=forms.ChoiceField(choices=status_choices)
    deduction_process=forms.ChoiceField(choices=deduction_process)
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].required = True
        self.fields['work_place'].required = False
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['deduction_process'].label =  "Deduction Process"
        self.fields['emplyment_status'].label =  "Emplyment Status"
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()
        if 'branch' in self.data:
            try:

                branch_id = int(self.data.get('branch'))
                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()  
class MotherAdminLateSummaryForms(forms.ModelForm):
    emplyment_status=forms.ChoiceField(choices=status_choices)
    deduction_process=forms.ChoiceField(choices=deduction_process)
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['work_place'].required = False
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['deduction_process'].label =  "Deduction Process"
        self.fields['emplyment_status'].label =  "Emplyment Status"
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()

        
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
     
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SuperUserSearchlateSummaryForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    emplyment_status=forms.ChoiceField(choices=status_choices)
    deduction_process=forms.ChoiceField(choices=deduction_process)
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['work_place'].required = False
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['deduction_process'].label =  "Deduction Process"
        self.fields['emplyment_status'].label =  "Emplyment Status"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()




class BranchAdminSearchLineWiseForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('department','designation',)
        exclude = ('mother_organization','sister_organization','branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['work_place'].required = False
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        if 'department' in self.data:
            try:
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
            
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class BranchAdminSearchLineEmployeeWiseForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    employee = forms.ModelChoiceField(queryset=employee_models.Employees.objects.all(),required=False)
    class Meta:
        model = get_user_model()
        
        fields = ('department','designation',)
        exclude = ('mother_organization','sister_organization','branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['work_place'].required = False
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        if 'department' in self.data:
            try:
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
            
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherdminSearchForms(forms.ModelForm):
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
 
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

class SisterAdminSearchSalarySummaryForms(forms.ModelForm):
    class Meta:
        model = get_user_model()
        
        fields = ('branch',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].required = True


class DateInput(forms.DateInput):
    input_type = 'date'

class DateWiseForm(forms.Form):
    from_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    to_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
class DateForm(forms.Form):
    date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))

class YearMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
class incementYearMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.YEAR_CHOICES)


class YearMonthWiseStatusForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
    status=forms.ChoiceField(choices=choicess.increment_type,required = False)   

class YearMonthStatusForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
    status=forms.ChoiceField(choices=choicess.inc_type)   
class MultipleYearMonthWiseForm(forms.Form):
    month = forms.MultipleChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)


class ELYearMonthWiseForm(forms.Form):
    status=forms.ChoiceField(choices=choicess.over_time,required = False)
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
  

class OnlyYearWiseForm(forms.Form):
    year = forms.ChoiceField(choices=choicess.CHOICES)
    
class OnlyMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)   


class SuperUserSearchSingleEmployeeWiseForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = False
        self.fields['branch'].required = False
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        self.fields['mother_organization'].required = False
        
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        # self.fields['employee'].label_from_instance = self.get_custom_employee_label
        
        if 'employee' in self.data :
            try:
                # mother_organization_id = int(self.data.get('mother_organization'))
                # sister_organization_id = int(self.data.get('sister_organization'))
                # branch_id = int(self.data.get('branch'))
                # department_id = int(self.data.get('department'))
                # designation_id = int(self.data.get('designation'))
                
                # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                # self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                # self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.all()

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
    # def get_custom_employee_label(self, obj):
        
    #     return('Designation : {} Employee : {}'.format(obj.department,obj))

class SuperUserSearchSingleEmployeeWiseSalaryForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all(),required=True)
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = True
        
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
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
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class SuperUserSearchMultipleEmployeeWiseSalaryForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all(),required=True)
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = True
        
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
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
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
                
                
                
class MotherAdminSingleEmployeeWiseForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['designation'].required = True
        self.fields['employee'].required = True
        
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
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
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
class MotherAdminSingleEmployeeWiseSalaryForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = True
        
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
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
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
class MotherAdminMultipleEmployeeWiseSalaryForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = True
        
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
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
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
                

class SisterAdminSingleEmployeeWiseForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['branch'].required = False
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = True
        
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
class SisterAdminSingleEmployeeWiseSalaryForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = True
        
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                                
class SisterAdminSingleMultipleEmployeeWiseSalaryForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch', 'employee')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = True
        
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                                
                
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
        
class BranchAdminMultiplSingleEmployeeWiseForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    employee = forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all(),required = True)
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
        





class WorkSpaceSeacrhForms(forms.Form):
    work_place = forms.CharField()
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['work_place'].required = False


class SlarayWorkSpaceSeacrhForms(forms.Form):
    Workplace= forms.CharField()
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['Workplace'].required = False



class WorkingPlaceSeacrhELForms(forms.ModelForm):
    working_place = forms.ModelChoiceField(queryset=working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        fields = ('working_place',)
        labels = {
            'working_place' : "Line",
         
        }
        exclude = ('mother_organization','sister_organization','branch')
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['working_place'].empty_label = "--SELECT--"
        self.fields['working_place'].required = False

        self.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.all()

class SuperUserAdminSearchForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True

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


class MotherAdminSalarySummaryForms(forms.ModelForm):
  
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['work_place'].required = False
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')

                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()    


class MotherAdminSalarySummaryHeadOfficeForms(forms.ModelForm):
  
    work_place = forms.ModelChoiceField(working_place_models.WorkingPlace.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = False
        self.fields['work_place'].required = False
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['work_place'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')

                self.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()  

class SisterAdminSearchSalarySummaryHeadOfficeForms(forms.ModelForm):
    class Meta:
        model = get_user_model()
        
        fields = ('branch',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].required = False
