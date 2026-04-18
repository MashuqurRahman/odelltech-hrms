from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from hr_app.models import department_models, designation_models,employee_models
from permission_app.models import permission_models
from registration_app.models import user_models

class SuperUserUserWisePermissionsForm(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())
    class Meta:
        model = permission_models.UserPermissions

        fields = ('mother_organization','sister_organization', 'branch', 'user')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['user'].required = True

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"

        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['user'].queryset =user_models.Users.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['user'].queryset = user_models.Users.objects.filter(branch__id=branch_id)
               

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
                
class MotherAdminUserWisePermissionsForm(forms.ModelForm):
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())
    class Meta:
        model = permission_models.UserPermissions

        fields = ('sister_organization', 'branch', 'user')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['branch'].required = True
        self.fields['user'].required = True
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"

        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['user'].queryset =user_models.Users.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['user'].queryset = user_models.Users.objects.filter(branch__id=branch_id)
               

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()   
                
                
                

class SisterAdminUserWisePermissionsForm(forms.ModelForm):
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())
    class Meta:
        model = permission_models.UserPermissions

        fields = ('branch', 'user')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['branch'].required = True
        self.fields['user'].required = True
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"

        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['user'].queryset =user_models.Users.objects.none()
        
        if 'branch' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['user'].queryset = user_models.Users.objects.filter(branch__id=branch_id)
               

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all() 
    


class BranchAdminUserWisePermissionsForm(forms.ModelForm):
    class Meta:
        model = permission_models.UserPermissions
        fields = ('user',)
 
   