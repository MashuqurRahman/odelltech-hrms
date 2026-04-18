from django import forms
from merchant_app.models import finance_companies_models
from django.forms import modelformset_factory,formset_factory


class FinanceCompaniesForm(forms.ModelForm):
    class Meta:
        model = finance_companies_models.FinanceCompanies
        fields = '__all__'
        exclude= ('created_date',)

    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['division'].empty_label = "--SELECT--"
        self.fields['district'].empty_label = "--SELECT--"
        self.fields['thana'].empty_label = "--SELECT--"
        self.fields['email'].required = True
        self.fields['phone'].required = True