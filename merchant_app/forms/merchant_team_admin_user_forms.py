from django import forms
from merchant_app.models import registered_department_models,merchant_team_models, merchant_team_user_models
from registration_app.models import user_models

class MerchantTeamAdminUserFormCreate(forms.ModelForm):
    department=forms.ModelChoiceField(queryset= registered_department_models.MerchantDepartments.objects.all(),required=True)
    team=forms.ModelChoiceField(queryset= merchant_team_models.MerchantTeams.objects.all(),required=True)
    user=forms.ModelChoiceField(queryset= user_models.Users.objects.all(),required=True)
    
    class Meta:
        model = merchant_team_user_models.MerchantTeamsUsers        
        fields = ('department','team','user')
        exclude = ('mother_organization','sister_organization','branch',)
 
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)
        self.fields['department'].required = True
        self.fields['team'].required = True
        self.fields['user'].required = True
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['team'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"   
        self.fields['department'].queryset = registered_department_models.MerchantDepartments.objects.all()
        self.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.none()

        if  'department' in self.data:
            
            try:
                department_id = int(self.data.get('department'))   
                self.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(department__id=department_id).order_by('-id')
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset =merchant_team_models.MerchantTeams.objects.all()