from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from hr_app.models import department_models, designation_models
from permission_app.models import permission_models


class SuperUserDesignationWisePermissionForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    class Meta:
        model = permission_models.DesignationPermission

        fields = ('mother_organization','sister_organization', 'branch', 'department', 'designation')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['designation'].required = True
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
                
                
class MotherAdminDesignationWisePermissionForms(forms.ModelForm):
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['designation'].required = True
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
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
                pass
            

class SisterAdminDesignationWisePermissionForms(forms.ModelForm):
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('branch',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['designation'].required = True
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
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
                pass  
            
            

class BranchAdminDesignationWisePermissionForms(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('department','designation',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['department'].required = True
        self.fields['designation'].required = True
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        if 'department' in self.data:
            try:
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass
