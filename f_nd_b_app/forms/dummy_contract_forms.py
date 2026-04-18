from django import forms
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models,back_to_back_models, dummy_sales_contract_models
from merchant_app.models import budget_models,style_models,procurement_models,purchase_order_models


class DateInput(forms.DateInput):
    input_type = 'date'
    
class DummyContractCreateForm(forms.ModelForm):
    class Meta:
        model = dummy_sales_contract_models.DummySalesContracts
        exclude = ('team','created_date')
        labels = {
            'contract_no': "Contract No"
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"

class DummyContractGarmentsDetailsForm(forms.ModelForm):
    class Meta:
        model = dummy_sales_contract_models.GarmentInformations
        exclude = ('dummy_contract','created_date')
class DummyContractDetailsForm(forms.ModelForm):
    class Meta:
        model = dummy_sales_contract_models.DummyContractDetails
        exclude = ('dummy_contract','created_date')

class DummyBTBCreateForm(forms.ModelForm):
    lc_date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = dummy_sales_contract_models.DummyBTBs
        exclude = ('file','dummy_contract','created_date',)
        labels = {
            'good_description' : "Goods Description",
            'lc_no' : "LC No",
            'lc_date' : "LC Date",

          
        }

class DummyBTBAmendmentForm(forms.ModelForm):
    class Meta:
        model = dummy_sales_contract_models.DummyBTBAmendments
        fields = ('value',)
