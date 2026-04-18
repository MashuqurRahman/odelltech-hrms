from django import forms
from ..models import loading_plans_models
from merchant_app.models import budget_models, purchase_order_models
from . import choicess

class BranchUserPlannedPOsForms(forms.ModelForm):
   
    po = forms.ModelChoiceField(queryset=budget_models.BudgetPOS.objects.all(), empty_label="--SELECT--")

    class Meta:
        model = loading_plans_models.PlannedPOs
        fields = ['po']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['po'].label = "PO"


class BranchUserLoadingPlansForms(forms.ModelForm):
    budget = forms.ModelChoiceField(queryset=budget_models.BudgetNames.objects.filter(management_budget_submit_status='Approved'), empty_label="--SELECT--")
    style = forms.ModelChoiceField(queryset=budget_models.Budgets.objects.all(), empty_label="--SELECT--")

    class Meta:
        model = loading_plans_models.LoadingPlans
        fields = '__all__'
        widgets = {
            'pcd': forms.DateInput(attrs={'type': 'date'}),
            'input_date': forms.DateInput(attrs={'type': 'date'}),
            'production_completion_date': forms.DateInput(attrs={'type': 'date'}),
            'propose_fri_date': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['line_no'].empty_label = "--SELECT--"
        self.fields['production_factory'].empty_label = "--SELECT--"
        self.fields['smv'].label = "SMV"
        self.fields['pcd'].label = "PCD"
        self.fields['propose_fri_date'].label = "Propose FRI Date"
        self.fields['plan_hr'].label = "Plan Hour"
        self.fields['planned_qty'].label = "Planned Quantity"
        self.fields['budget'].required = False



class YearMontWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)