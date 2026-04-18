from django import forms

budget_choices = (
    ('','--SELECT--'),
    ('all', "All"),
    ('not_opened', "File Not Opened"),
    ('opened', "File Opened"),
)

class BudgetFilterForm(forms.Form):
    status = forms.ChoiceField(choices=budget_choices, label='', widget=forms.Select(attrs={'class': 'form-control d-none-label'}))