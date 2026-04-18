from django import forms
from merchant_app.models import merchant_team_models

class MerchantTeamCreationForm(forms.ModelForm):

    class Meta:
        model = merchant_team_models.MerchantTeams        
        fields = ('department','team','team_code','responsible_person')
        exclude = ('mother_organization','sister_organization','branch',)
 
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)        
        self.fields['department'].required = True
        self.fields['department'].empty_label = "--SELECT--"