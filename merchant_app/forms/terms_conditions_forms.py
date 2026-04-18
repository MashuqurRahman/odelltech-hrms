from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from ..models import registered_department_models,merchant_team_models,style_models,merchant_team_user_models, terms_condition_models




class DateInput(forms.DateInput):
    input_type = 'date'

class PaymentTermsCreateForm(forms.ModelForm):
    # ex_factory = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    # inquiry_recevie_date=forms.DateField(widget=DateInput(attrs={'type':'date'}))
    
    class Meta:
        model = terms_condition_models.PaymentTerms
        exclude = ('created_by',)
        labels = {
            'terms_short_name': "Terms Short Name",
            'days_need': "Days Need"
        }
       
    
    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.fields['team'].empty_label = "--SELECT--"
    #     self.fields['department'].empty_label = "--SELECT--"
    #     self.fields['factory'].empty_label = "--SELECT--"
    #     self.fields['style_number'].required = True
    #     self.fields['department'].required = False
    #     self.fields['team'].required = True
    #     self.fields['style_description'].required = True
    #     self.fields['buyer'].required = True
    #     self.fields['season'].required = False
    #     self.fields['agent'].required = False
    #     self.fields['factory'].required = False
    #     self.fields['ex_factory'].required = False
    #     self.fields['factory'].label = "Beneficiary Factory"       
    #     # self.fields['department'].queryset = registered_department_models.MerchantDepartments.objects.all()
    #     self.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.all()
        
       