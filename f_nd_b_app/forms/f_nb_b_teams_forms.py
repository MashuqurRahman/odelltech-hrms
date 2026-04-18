from django import forms
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models,f_nb_b_teams_models
from merchant_app.models import budget_models,finance_companies_models

class SuperUserTeamCreateForm(forms.ModelForm):
    class Meta:
        model = f_nb_b_teams_models.F_nb_B_Teams
        fields = '__all__'
        exclude = ('created_date',)
        labels = {
            'short_name': "Short Name"
        }

    # def clean_name(self):
    #     name = self.cleaned_data.get('name')
    #     if f_nb_b_teams_models.F_nb_B_Teams.objects.filter(name=name).exists():
    #         raise forms.ValidationError("This name already exists.")
        
    #     return name
    
    # def clean_short_name(self):
    #     short_name = self.cleaned_data.get('short_name')
    #     if f_nb_b_teams_models.F_nb_B_Teams.objects.filter(short_name=short_name).exists():
    #         raise forms.ValidationError("This short name already exists.")
        
    #     return short_name
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['branch'].required = True
 

class SuperUserTeamUpdateForm(forms.ModelForm):
    class Meta:
        model = f_nb_b_teams_models.F_nb_B_Teams
        fields = '__all__'
        exclude = ('created_date',)
        labels = {
            'short_name': "Short Name"
        }
    

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['branch'].required = True

        

class SuperUserTeamUserCreateForm(forms.ModelForm):
    class Meta:
        model = f_nb_b_teams_models.F_nb_B_TeamUsers
        fields = '__all__'
        exclude = ('created_date',)
        labels = {
            'user_role' : "User Role"
        }


    # def clean_team(self):
    #     team = self.cleaned_data.get('team')
    #     if f_nb_b_teams_models.F_nb_B_TeamUsers.objects.filter(team=team).exists():
    #         raise forms.ValidationError("This team already exists.")
    #     return team

    # def clean_user(self):
    #     user = self.cleaned_data.get('user')
    #     if f_nb_b_teams_models.F_nb_B_TeamUsers.objects.filter(user=user).exists():
    #         raise forms.ValidationError("This user already exists.")
    #     return user
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['team'].empty_label = "--SELECT--"


class SuperUserTeamUserUpdateForm(forms.ModelForm):
    class Meta:
        model = f_nb_b_teams_models.F_nb_B_TeamUsers
        fields = '__all__'
        exclude = ('created_date',)
        labels = {
            'user_role' : "User Role"
        }

    def clean_user(self):
        user = self.cleaned_data.get('user')
        if f_nb_b_teams_models.F_nb_B_TeamUsers.objects.filter(user=user).exists():
            raise forms.ValidationError("This user already exists.")
        return user

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['team'].empty_label = "--SELECT--"


class SuperUserManagementUserCreateForm(forms.ModelForm):
    class Meta:
        model = f_nb_b_teams_models.F_nb_B_ManagementUsers
        fields = '__all__'
        exclude = ('created_date',)
        # labels = {
        #     'bank' : "Bank Name",
        #     'name' : "File Name",
        #     'value' : "File Value",
        #     # 'user_type' : "User Type",
        # }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].empty_label = "--SELECT--"