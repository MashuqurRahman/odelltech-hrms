
from django import forms
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models

class SuperUserCreateF_an_B_MotherUserForm(forms.ModelForm):
    class Meta:
        model = f_nd_b_user_models.AccountAllUsers
        fields = '__all__'
        exclude = ('sister_organization','branch','department','user_type',)
        labels = {
            'mother_organization' : "Mother Organization",
            # 'user_type' : "User Type",
        }

    def clean_user(self):
        user = self.cleaned_data.get('user')
        if f_nd_b_user_models.AccountAllUsers.objects.filter(user=user).exists():
            raise forms.ValidationError("This user already exists.")
        return user
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = organization_models.Accounts_MotherOrganizations.objects.all()
    


class SuperUserCreateF_an_B_SisterUserForm(forms.ModelForm):
    class Meta:
        model = f_nd_b_user_models.AccountAllUsers
        fields = '__all__'
        exclude = ('branch','department','user_type',)
        labels = {
            'mother_organization' : "Mother Organization",
            'sister_organization':"Sister Organization"
            # 'user_type' : "User Type",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = organization_models.Accounts_MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.none()
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id)
            
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
            self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.all()

class SuperUserUpdateF_an_B_SisterUserForm(forms.ModelForm):
    class Meta:
        model = f_nd_b_user_models.AccountAllUsers
        fields = '__all__'
        exclude = ('branch','department','user_type',)
        labels = {
            'mother_organization' : "Mother Organization",
            'sister_organization':"Sister Organization"
            # 'user_type' : "User Type",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"

        # self.fields['mother_organization'].queryset = organization_models.Accounts_MotherOrganizations.objects.all()
        # self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.none()
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id)
            
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
            self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.all()




class SuperUserCreateF_an_B_BranchUserForm(forms.ModelForm):
    class Meta:
        model = f_nd_b_user_models.AccountAllUsers
        fields = '__all__'
        exclude = ('user_type','department',)
        labels = {
            'mother_organization' : "Mother Organization",
            'sister_organization':"Sister Organization"
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = organization_models.Accounts_MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.none()
        self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
    
                self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id)
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.filter(sister_organization__id=sister_organization_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.all()






class SuperUserUpdateF_an_B_BranchUserForm(forms.ModelForm):
    class Meta:
        model = f_nd_b_user_models.AccountAllUsers
        fields = '__all__'
        exclude = ('user_type',)
        labels = {
            'mother_organization' : "Mother Organization",
            'sister_organization':"Sister Organization"
            # 'user_type' : "User Type",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"

        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        # self.fields['mother_organization'].queryset = organization_models.Accounts_MotherOrganizations.objects.all()
        # self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
    
                self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id)
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.filter(sister_organization__id=sister_organization_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.all()


# Department User form

#create
class SuperUserCreateF_an_B_DeptUserForm(forms.ModelForm):
    class Meta:
        model = f_nd_b_user_models.AccountAllUsers
        fields = '__all__'
        exclude = ('user_type',)
        labels = {
            'mother_organization': "Mother Organization",
            'sister_organization': "Sister Organization",
            'user_type': "User Type",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = organization_models.Accounts_MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.none()
        self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
    
                self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id)
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.filter(sister_organization__id=sister_organization_id)
            except (ValueError, TypeError):
                pass
        
        elif self.instance.pk:
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.all()
        
#update
class SuperUserUpdateF_an_B_DeptUserForm(forms.ModelForm):
    class Meta:
        model = f_nd_b_user_models.AccountAllUsers
        fields = '__all__'
        exclude = ('user_type',)
        labels = {
            'mother_organization': "Mother Organization",
            'sister_organization': "Sister Organization",
            'user_type': "User Type",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
    
                self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id)
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.filter(sister_organization__id=sister_organization_id)
            except (ValueError, TypeError):
                pass
        
        elif self.instance.pk:
                self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.all()
            
