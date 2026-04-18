from django import forms
from ..models import accounts_models
from ..models import choices

class BudgetsForm(forms.ModelForm):
    class Meta:
        model = accounts_models.Budgets
        fields = ['name', 'month', 'year']

class EarningsForm(forms.ModelForm):
    class Meta:
        model = accounts_models.Earnings
        fields = ['budgets', 'client', 'month', 'year', 'amount', 'invoice_no', 'description', 'document']
        widgets = {
            'description': forms.TextInput(attrs={'rows': 1, 'cols': 1})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['budgets'].empty_label = '--SELECT--'

class ExpenseBudgetForm(forms.ModelForm):
    class Meta:
        model = accounts_models.ExpenseBudget
        fields = ['budgets', 'month', 'year', 'amount', 'description', 'responsible_person']
        widgets = {
            'description': forms.TextInput(attrs={'rows': 1, 'cols': 1})
        }
        labels = {
            'responsible_person': "Responsible Person"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['budgets'].empty_label = '--SELECT--'
        self.fields['responsible_person'].empty_label = '--SELECT--'

class ExpenseForm(forms.ModelForm):
    month = forms.ChoiceField(choices=choices.select_month)
    year = forms.ChoiceField(choices=choices.select_year)
    class Meta:
        model = accounts_models.Expense
        fields = "__all__"
        labels = {
            'expense_budget': "Expense Budget",
            'invoice': "Documents",
        }
        widgets = {
            'description': forms.TextInput(attrs={'rows': 1, 'cols': 1})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['expense_budget'].empty_label = '--SELECT--'

class ExpenseUpdateForm(forms.ModelForm):
    class Meta:
        model = accounts_models.Expense
        fields = "__all__"
        labels = {
            'expense_budget': "Expense Budget",
            'invoice': "Documents",
        }
        widgets = {
            'description': forms.TextInput(attrs={'rows': 1, 'cols': 1})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['expense_budget'].empty_label = '--SELECT--'