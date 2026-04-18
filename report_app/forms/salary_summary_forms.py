from . import choicess
from django import forms
class YearMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
    status = forms.ChoiceField(choices=choicess.employment_status)
    
    
     