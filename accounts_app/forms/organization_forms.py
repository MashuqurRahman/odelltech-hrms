from django import forms
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models


class SuperUserCreateorganizationForm(forms.ModelForm):
    class Meta:
        model = organization_models.Accounts_MotherOrganizations
        fields = '__all__'
        labels = {
            'mother_organization': "Mother Organization"
        }

    def clean_mother_organization(self):
        mother_organization = self.cleaned_data.get('mother_organization')
        if organization_models.Accounts_MotherOrganizations.objects.filter(mother_organization=mother_organization).exists():
            raise forms.ValidationError("This Mother Organization already exists.")
        return mother_organization



    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"


        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()



class SuperUserCreateSisterOrganizationsForm(forms.ModelForm):
    class Meta:
        model = organization_models.Accounts_SisterOrganizations
        fields = '__all__'
        labels = {
            'mother_organization':"Mother Organization",
            'sister_organization':"Sister Organization"
        }

    def clean_sister_organization(self):
        sister_organization = self.cleaned_data.get('sister_organization')
        if organization_models.Accounts_SisterOrganizations.objects.filter(sister_organization=sister_organization).exists():
            raise forms.ValidationError("This Sister Organization already exists.")
        return sister_organization

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"

        # self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()

class SuperUserCreateBranchForm(forms.ModelForm):
    class Meta:
        model = organization_models.Accounts_Branches
        fields = '__all__'
        labels = {
            'mother_organization':"Mother Organization",
            'sister_organization':"Sister Organization",
        }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

    def clean_branch(self):
        branch = self.cleaned_data.get('branch')
        if organization_models.Accounts_Branches.objects.filter(branch=branch).exists():
            raise forms.ValidationError("This branch already exists.")
        return branch

        # self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()

class SuperUserCreateDepartmentForm(forms.ModelForm):
    class Meta:
        model = organization_models.Accounts_Departments
        fields = '__all__'
        labels = {
            'mother_organization':"Mother Organization",
            'sister_organization':"Sister Organization",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = organization_models.Accounts_MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.none()
        self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                print('branch_id ',branch_id )
                get_branch=organization_models.Accounts_Branches.objects.get(id=branch_id)
                self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id)
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.filter(sister_organization__id=sister_organization_id)
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=get_branch.branch.id)
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.all()


class SuperUserUpdateDepartmentForm(forms.ModelForm):
    class Meta:
        model = organization_models.Accounts_Departments
        fields = '__all__'
        labels = {
            'mother_organization':"Mother Organization",
            'sister_organization':"Sister Organization",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"
        # self.fields['mother_organization'].queryset = organization_models.Accounts_MotherOrganizations.objects.all()
        # self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.none()
        # self.fields['department'].queryset = department_models.Departments.objects.none()
        
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                print('branch_id ', branch_id )
                get_branch=organization_models.Accounts_Branches.objects.get(id=branch_id)
                self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id)
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.filter(sister_organization__id=sister_organization_id)
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=get_branch.branch.id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.all()


class SuperUserCreateAccountUserForm(forms.ModelForm):
    class Meta:
        model = organization_models.AccountUsers
        fields = '__all__'

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['user'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"
        self.fields['user'].required = True

        # self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()


class SuperUserCreateBankForm(forms.ModelForm):
    class Meta:
        model = organization_models.Banks
        fields = '__all__'

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)


class SuperUserCreateBankBranchForm(forms.ModelForm):
    class Meta:
        model = organization_models.BankBranches
        fields = '__all__'
        labels = {
            'bank': "Bank Name",
            'name': "Branch Name"
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.fields['bank'].empty_label = "--SELECT--"

