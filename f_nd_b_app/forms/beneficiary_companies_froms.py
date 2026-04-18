from django import forms
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models,f_nb_b_teams_models,beneficiary_companies
from merchant_app.models import budget_models,finance_companies_models

class SuperUserBeneficiaryCompaniesCreateForm(forms.ModelForm):
    class Meta:
        model = beneficiary_companies.F_nb_B_BeneficiaryCompanies
        fields = '__all__'
        exclude=('branch',)
        labels = {
            # 'branch':'Branch',
            'company': "Beneficiary Company"
        }
        exclude = ('created_date',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['company'].empty_label = "--SELECT--"
        self.fields['company'].required = True

    # def clean_company(self):
    #     company = self.cleaned_data.get('company')
    #     if beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.filter(company=company).exists():
    #         raise forms.ValidationError("This Compnay already exists.")
    #     return company



class AccountTypeForm(forms.ModelForm):
    class Meta:
        model = beneficiary_companies.AccountType
        fields = '__all__'
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['ac_head'].label = "AC Head"
        # self.fields['bank'].empty_label = "--SELECT--"
class BankAccountForm(forms.ModelForm):
    class Meta:
        model = beneficiary_companies.BankAccount
        fields = ('finance_company', 'ac_number','ac_type', 'is_active','bank')
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['finance_company'].label = "Finance Company"
        self.fields['ac_number'].label = "AC Number"
        self.fields['ac_type'].label = "AC Type"
        self.fields['is_active'].label = "Is Active"
        self.fields['finance_company'].empty_label = "--SELECT--"
        self.fields['ac_type'].empty_label = "--SELECT--"
        self.fields['bank'].empty_label = "--SELECT--"

class AccountCurrentBalanceForm(forms.ModelForm):
    class Meta:
        model = beneficiary_companies.AccountCurrentBalance
        fields = (
            'bank_account',
            'initial_amount',
            'initial_amount_with_taka',
        )
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['bank_account'].label = "Bank Account"
        self.fields['initial_amount'].label = "Initial Amount ($)"
        self.fields['initial_amount_with_taka'].label = "Initial Amount (৳)"
        self.fields['bank_account'].empty_label = "--SELECT--"