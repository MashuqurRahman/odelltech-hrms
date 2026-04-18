from django import forms
from merchant_app.models import purchase_order_models, finance_companies_models, style_models, merchant_team_user_models, merchant_team_models, fabric_models, fabric_unit_models, accessory_models, accessory_unit_models,supplier_models,commercial_and_other_models,choices, budget_models, choices,wash_models,material_test_models
from django.forms import ModelForm, Textarea
from django.forms import formset_factory
from django.core.validators import MinValueValidator, MaxValueValidator
from odell_hrm_project import global_choices

class Agent_Commission_Payment_ModeForm(forms.Form):
    agent_commission1_mode_of_payment = forms.ChoiceField(choices=global_choices.agent_commission_payment_mode)
    agent_commission2_mode_of_payment = forms.ChoiceField(choices=global_choices.agent_commission_payment_mode)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['agent_commission1_mode_of_payment'].label = 'Mode of Payment(Agent Commission 1)'
        self.fields['agent_commission2_mode_of_payment'].label = 'Mode of Payment (Agent Commission 2)'
        self.fields['agent_commission2_mode_of_payment'].empty_label = '--SELECT--'
        self.fields['agent_commission1_mode_of_payment'].empty_label = '--SELECT--'


        
