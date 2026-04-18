
from django import forms
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models, f_nb_b_teams_models
from merchant_app.models import budget_models,finance_companies_models
from django.core.exceptions import ValidationError
from django.forms.widgets import DateInput
from merchant_app.models import sales_contract_models

class BacklogBudgetCostingPIForm(forms.ModelForm):
    
    pi_qty = forms.FloatField(label='PI Quantity')
    pi_value = forms.FloatField(label='PI Value')
    hs_code = forms.CharField(max_length=355)
   
    class Meta:
        model = files_models.BacklogBudgetCosting
        fields = ('id',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['pi_qty'].required =  False    
        self.fields['pi_value'].required =  False    
        self.fields['hs_code'].required =  False    

    def clean_pi_value(self):
        pi_value = self.cleaned_data.get('pi_value')
        instance = self.instance

        if pi_value is not None and instance:
            if round(pi_value,3) > round(instance.costing_value,3):
                self.add_error('pi_value',"PI Value must be less than or equal to Costing Value.")
            elif round(pi_value,3) > round(instance.balance,3):
                self.add_error('pi_value', "PI Value must be less or equal to Balance.")
            elif pi_value < 0:
                    self.add_error('pi_value',"Please enter a positive value.")
            elif pi_value == 0:
                self.add_error('pi_value',"Value must be greater than 0.")
        return pi_value
    
    def clean_pi_qty(self):
        pi_qty = self.cleaned_data.get('pi_qty')
        if pi_qty is not None:
            if pi_qty < 0:
                self.add_error('pi_qty',"Please enter the positive value")
            elif pi_qty == 0:
                self.add_error('pi_qty',"Value must be greater than 0")
        return pi_qty
    

class OldBacklogBudgetCostingPIForm(forms.ModelForm):
    
    pi_qty = forms.FloatField(label='PI Quantity')
    pi_value = forms.FloatField(label='PI Value')
    hs_code = forms.CharField(max_length=355)
   
    class Meta:
        model = files_models.BacklogBudgetCosting
        fields = ('id',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['pi_qty'].required =  False    
        self.fields['pi_value'].required =  False    
        self.fields['hs_code'].required =  False    

    def clean_pi_value(self):
        pi_value = self.cleaned_data.get('pi_value')
        if pi_value is not None:
            if pi_value < 0:
                    self.add_error('pi_value',"Please enter a positive value.")
            elif pi_value == 0:
                self.add_error('pi_value',"Value must be greater than 0.")
        return pi_value
    
    # def clean_pi_qty(self):
    #     pi_qty = self.cleaned_data.get('pi_qty')
    #     if pi_qty is not None:
    #         if pi_qty < 0:
    #             self.add_error('pi_qty',"Please enter the positive value")
    #         elif pi_qty == 0:
    #             self.add_error('pi_qty',"Value must be greater than 0")
    #     return pi_qty

