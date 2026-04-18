from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from ..models import merchant_team_models
class SpecialTeamUserCreateForm(forms.ModelForm):

    is_team_admin = forms.BooleanField(initial=False,required=False)
    is_team_reg_user = forms.BooleanField(initial=False,required=False)
    class Meta:
        model = merchant_team_models.MerchantTeams
        fields = ('id',)

class SpecialuserForm(forms.Form):
    is_mother_admin = forms.BooleanField(initial=False,required=False)
    is_management_user = forms.BooleanField(initial=False,required=False)