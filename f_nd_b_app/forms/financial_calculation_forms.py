from django import forms
from django.forms import widgets
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models

from f_nd_b_app.models import files_models,back_to_back_models,financial_calculation_models,beneficiary_companies
from merchant_app.models import budget_models,supplier_models,style_models,procurement_models,purchase_order_models,btb_opening_request_models,pi_upload_models,sales_contract_models
from django.forms import modelformset_factory

class FinancialCalculationForm(forms.ModelForm):
    receivable_dollar = forms.CharField(initial="0", disabled=True)
    class Meta:
        model = financial_calculation_models.FinancialCalculations
        fields = "__all__"
        labels = {
            'file_budget': "File Budget",
            'value_tk': "Value Tk",
            'conversion_rate': "Conversion Rate",
            'sales_contract': "Sales Contract",

            'loan_create_date': "Loan Create Date",
            'expiry_date': "Expiry Date",
            'interest_rate': "Interest Rate",
            'finance_company': "Finance Company",
            'order_no': "Order No",
            'tenor': "Tenure (Days)",
        }
        widgets = {
            'loan_create_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),
            'expiry_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control',
                    'readonly': 'readonly'
                }
            ),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def clean_value_tk(self):
        value_tk = self.cleaned_data.get('value_tk')
        if value_tk < 0:
            raise forms.ValidationError("Please enter positive value")
        elif value_tk == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return value_tk
    
    def clean_conversion_rate(self):
        conversion_rate = self.cleaned_data.get('conversion_rate')
        if conversion_rate < 0:
            raise forms.ValidationError("Please enter positive value")
        elif conversion_rate == 0:
            raise forms.ValidationError("This value must be greater than 0")
        return conversion_rate

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['receivable_dollar'].label = "Receivable Dollar"

        self.fields['ld_no'].label = "LD NO"
        self.fields['ld_no'].required=True

        self.fields['file'].empty_label = "--SELECT--"
        self.fields['finance_company'].empty_label = "--SELECT--"
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['account'].empty_label = "--SELECT--"
        self.fields['account'].required=True
        self.fields['loan_create_date'].required=True
        self.fields['file_budget'].empty_label = "--SELECT--"
        # self.fields['sales_contract'].empty_label = "--SELECT--"
        self.fields['file_budget'].queryset = files_models.FileBudgets.objects.none()
        self.fields['file'].queryset = files_models.Files.objects.none()
        self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.none()
        self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.none()
        # self.fields['sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.none()

        if 'finance_company' in self.data:
            self.fields['file_budget'].queryset = files_models.FileBudgets.objects.all()
            self.fields['file'].queryset = files_models.Files.objects.all()
            self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.all()
            self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.all()
            # self.fields['sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.all()






class FinancialCalculationUpdateForm(forms.ModelForm):
    receivable_dollar = forms.CharField(initial="0", disabled=True)
    class Meta:
        model = financial_calculation_models.FinancialCalculations
        fields = "__all__"
        labels = {
            'file_budget': "File Budget",
            'value_tk': "Value Tk",
            'conversion_rate': "Conversion Rate",
            'sales_contract': "Sales Contract",

            'loan_create_date': "Loan Create Date",
            'expiry_date': "Expiry Date",
            'interest_rate': "Interest Rate",
            'finance_company': "Finance Company",
            'order_no': "Order No",
            'tenor': "Tenure (Days)",
            'is_settlement_done': "Is Settlement Done",
        }
        widgets = {
            'loan_create_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),
            'expiry_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control',
                    'readonly': 'readonly'
                }
            ),
            'is_settlement_done': forms.CheckboxInput(
                attrs={
                    'class': 'form-check-input'
                }
            ),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def clean_value_tk(self):
        value_tk = self.cleaned_data.get('value_tk')
        if value_tk < 0:
            raise forms.ValidationError("Please enter positive value")
        elif value_tk == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return value_tk
    
    def clean_conversion_rate(self):
        conversion_rate = self.cleaned_data.get('conversion_rate')
        if conversion_rate < 0:
            raise forms.ValidationError("Please enter positive value")
        elif conversion_rate == 0:
            raise forms.ValidationError("This value must be greater than 0")
        return conversion_rate

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['receivable_dollar'].label = "Receivable Dollar"

        self.fields['ld_no'].label = "LD NO"
        self.fields['ld_no'].required=True

        self.fields['file'].empty_label = "--SELECT--"
        self.fields['finance_company'].empty_label = "--SELECT--"
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['account'].empty_label = "--SELECT--"
        self.fields['account'].required=True
        self.fields['loan_create_date'].required=True
        self.fields['file_budget'].empty_label = "--SELECT--"
        # self.fields['sales_contract'].empty_label = "--SELECT--"
        self.fields['file_budget'].queryset = files_models.FileBudgets.objects.none()
        # self.fields['file'].queryset = files_models.Files.objects.none()
        # self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.none()
        # self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.none()
        # self.fields['sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.none()

        if 'finance_company' in self.data:
            self.fields['file_budget'].queryset = files_models.FileBudgets.objects.all()
            self.fields['file'].queryset = files_models.Files.objects.all()
            self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.all()
            self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.all()


class DeptAdminFinancialCalculationUpdateForm(forms.ModelForm):
    receivable_dollar = forms.CharField(initial="0", disabled=True)
    class Meta:
        model = financial_calculation_models.FinancialCalculations
        fields = "__all__"
        labels = {
            'file_budget': "File Budget",
            'value_tk': "Value Tk",
            'conversion_rate': "Conversion Rate",
            'sales_contract': "Sales Contract",

            'loan_create_date': "Loan Create Date",
            'expiry_date': "Expiry Date",
            'interest_rate': "Interest Rate",
            'finance_company': "Finance Company",
            'order_no': "Order No",
            'tenor': "Tenure (Days)",
            'is_settlement_done': "Is Settlement Done",
        }
        widgets = {
            'loan_create_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),
            'expiry_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control',
                    'readonly': 'readonly'
                }
            ),
            'is_settlement_done': forms.CheckboxInput(
                attrs={
                    'class': 'form-check-input'
                }
            ),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def clean_value_tk(self):
        value_tk = self.cleaned_data.get('value_tk')
        if value_tk < 0:
            raise forms.ValidationError("Please enter positive value")
        elif value_tk == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return value_tk
    
    def clean_conversion_rate(self):
        conversion_rate = self.cleaned_data.get('conversion_rate')
        if conversion_rate < 0:
            raise forms.ValidationError("Please enter positive value")
        elif conversion_rate == 0:
            raise forms.ValidationError("This value must be greater than 0")
        return conversion_rate

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)

        
        super().__init__(*args, **kwargs)
        self.fields['receivable_dollar'].label = "Receivable Dollar"
        self.fields['ld_no'].label = "LD NO"

        self.fields['file'].empty_label = "--SELECT--"
        self.fields['finance_company'].empty_label = "--SELECT--"
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['account'].empty_label = "--SELECT--"
        self.fields['account'].required=True
        self.fields['loan_create_date'].required=True
        self.fields['ld_no'].required=True
        self.fields['file_budget'].empty_label = "--SELECT--"
        # self.fields['sales_contract'].empty_label = "--SELECT--"
        # self.fields['file_budget'].queryset = files_models.FileBudgets.objects.none()
        # self.fields['file'].queryset = files_models.Files.objects.none()
        # self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.none()
        # self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.none()
        # self.fields['sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.none()

        if 'finance_company' in self.data:
            self.fields['file_budget'].queryset = files_models.FileBudgets.objects.all()
            self.fields['file'].queryset = files_models.Files.objects.all()
            self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.all()
            self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.all()




class DeptAdminFinancialCalculationForm(forms.ModelForm):
    receivable_dollar = forms.CharField(initial="0", disabled=True)
    class Meta:
        model = financial_calculation_models.FinancialCalculations
        fields = "__all__"
        labels = {
            'file_budget': "File Budget",
            'value_tk': "Value Tk",
            'conversion_rate': "Conversion Rate",
            'sales_contract': "Sales Contract",

            'loan_create_date': "Loan Create Date",
            'expiry_date': "Expiry Date",
            'interest_rate': "Interest Rate",
            'finance_company': "Finance Company",
            'order_no': "Order No",
            'tenor': "Tenure (Days)",
        }
        widgets = {
            'loan_create_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),
            'expiry_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control',
                    'readonly': 'readonly'
                }
            ),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def clean_value_tk(self):
        value_tk = self.cleaned_data.get('value_tk')
        if value_tk < 0:
            raise forms.ValidationError("Please enter positive value")
        elif value_tk == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return value_tk
    
    def clean_conversion_rate(self):
        conversion_rate = self.cleaned_data.get('conversion_rate')
        if conversion_rate < 0:
            raise forms.ValidationError("Please enter positive value")
        elif conversion_rate == 0:
            raise forms.ValidationError("This value must be greater than 0")
        return conversion_rate

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)
        
        super().__init__(*args, **kwargs)
        self.fields['receivable_dollar'].label = "Receivable Dollar"

        self.fields['ld_no'].label = "LD NO"

        self.fields['file'].empty_label = "--SELECT--"
        self.fields['finance_company'].empty_label = "--SELECT--"
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['account'].empty_label = "--SELECT--"
        self.fields['account'].required=True
        self.fields['loan_create_date'].required=True
        self.fields['ld_no'].required=True
        self.fields['file_budget'].empty_label = "--SELECT--"
        # self.fields['sales_contract'].empty_label = "--SELECT--"
        self.fields['file_budget'].queryset = files_models.FileBudgets.objects.none()
        self.fields['file'].queryset = files_models.Files.objects.none()
        self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.none()
        self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.none()
        # self.fields['sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.none()

        if 'finance_company' in self.data:
            self.fields['file_budget'].queryset = files_models.FileBudgets.objects.all()
            self.fields['file'].queryset = files_models.Files.objects.all()
            self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.all()
            self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.all()

class ForceLoanForm(forms.ModelForm):
    receivable_dollar = forms.CharField(initial="0", disabled=True)
    btb_lc=forms.ModelChoiceField(
        queryset=back_to_back_models.BTBLCs.objects.all(),
        required=False,
        label="BTB LC",
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-select'})

    )
    payment_documents = forms.FileField(
        widget=forms.ClearableFileInput(attrs={
            'multiple': True,
            'class': 'form-control'
        }),
        required=False,
        label="Payment Documents"
    )
    class Meta:
        model = financial_calculation_models.FinancialCalculations
        exclude=('head','purpose','order_no',)
        labels = {
            'file_budget': "File Budget",
            'value_tk': "Value Tk",
            'conversion_rate': "Conversion Rate",
            'sales_contract': "Sales Contract",
            'loan_create_date': "Loan Create Date",
            'expiry_date': "Expiry Date",
            'interest_rate': "Interest Rate",
            'finance_company': "Finance Company",
            'tenor': "Tenure (Days)",
            'document': "Force Loan Document",
            'account': "Deposit Account",
        }
        widgets = {
            'loan_create_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),
            'expiry_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control',
                    'readonly': 'readonly'
                }
            ),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
    def clean_value_tk(self):
        value_tk = self.cleaned_data.get('value_tk')
        if value_tk < 0:
            raise forms.ValidationError("Please enter positive value")
        elif value_tk == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return value_tk
    
    def clean_conversion_rate(self):
        conversion_rate = self.cleaned_data.get('conversion_rate')
        if conversion_rate < 0:
            raise forms.ValidationError("Please enter positive value")
        elif conversion_rate == 0:
            raise forms.ValidationError("This value must be greater than 0")
        return conversion_rate

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['file'].disabled = True

        self.fields['btb_lc'].disabled = True
        # self.fields['finance_company'].disabled = True
        # self.fields['finance_company'].required = True
        self.fields['receivable_dollar'].label = "Receivable Dollar"
        self.fields['ld_no'].label = "LD NO"
        self.fields['ld_no'].required=True

        self.fields['file'].empty_label = "--SELECT--"
        self.fields['finance_company'].empty_label = "--SELECT--"
        self.fields['account'].empty_label = "--SELECT--"
        self.fields['account'].required=True
        self.fields['loan_create_date'].required=True
        self.fields['file_budget'].empty_label = "--SELECT--"
        self.fields['file_budget'].queryset = files_models.FileBudgets.objects.none()
        self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.none()

        if 'finance_company' in self.data:
            self.fields['file_budget'].queryset = files_models.FileBudgets.objects.all()
            self.fields['file'].queryset = files_models.Files.objects.all()
            self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.all()
class UpdateForceLoanForm(forms.ModelForm):
    receivable_dollar = forms.CharField(initial="0", disabled=True)
    btb_lc=forms.ModelChoiceField(
        queryset=back_to_back_models.BTBLCs.objects.all(),
        required=False,
        label="BTB LC",
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-select'})

    )
    payment_documents = forms.FileField(
        widget=forms.ClearableFileInput(attrs={
            'multiple': True,
            'class': 'form-control'
        }),
        required=False,
        label="Payment Documents"
    )
    class Meta:
        model = financial_calculation_models.FinancialCalculations
        exclude=('head','purpose','order_no',)
        labels = {
            'file_budget': "File Budget",
            'value_tk': "Value Tk",
            'conversion_rate': "Conversion Rate",
            'sales_contract': "Sales Contract",
            'loan_create_date': "Loan Create Date",
            'expiry_date': "Expiry Date",
            'interest_rate': "Interest Rate",
            'finance_company': "Finance Company",
            'tenor': "Tenure (Days)",
            'document': "Force Loan Document",
            'account': "Deposit Account",
        }
        widgets = {
            'loan_create_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),
            'expiry_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control',
                    'readonly': 'readonly'
                }
            ),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
    def clean_value_tk(self):
        value_tk = self.cleaned_data.get('value_tk')
        if value_tk < 0:
            raise forms.ValidationError("Please enter positive value")
        elif value_tk == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return value_tk
    
    def clean_conversion_rate(self):
        conversion_rate = self.cleaned_data.get('conversion_rate')
        if conversion_rate < 0:
            raise forms.ValidationError("Please enter positive value")
        elif conversion_rate == 0:
            raise forms.ValidationError("This value must be greater than 0")
        return conversion_rate

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].disabled = True

        self.fields['btb_lc'].disabled = True
        self.fields['finance_company'].required = True
        self.fields['receivable_dollar'].label = "Receivable Dollar"
        self.fields['ld_no'].label = "LD NO"
        self.fields['ld_no'].required=True

        self.fields['file'].empty_label = "--SELECT--"
        self.fields['finance_company'].empty_label = "--SELECT--"
        self.fields['account'].empty_label = "--SELECT--"
        self.fields['account'].required=True
        self.fields['loan_create_date'].required=True
        self.fields['file_budget'].empty_label = "--SELECT--"
        self.fields['file_budget'].queryset = files_models.FileBudgets.objects.none()
        # self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.none()

        if 'finance_company' in self.data:
            self.fields['file_budget'].queryset = files_models.FileBudgets.objects.all()
            self.fields['file'].queryset = files_models.Files.objects.all()
            self.fields['account'].queryset = beneficiary_companies.BankAccount.objects.all()



class EccPccSettlementForm(forms.ModelForm):
    is_settlement_done = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    class Meta:
        model = financial_calculation_models.EccPccSettlement
        fields = ['ld_no', 'principle', 'interset', 'deposit_date', 'settlement_account','remarks','is_settlement_done',]
        widgets = {
            'ld_no': forms.HiddenInput(),
            'principle': forms.NumberInput(attrs={'class': 'form-control'}),
            'interset': forms.NumberInput(attrs={'class': 'form-control'}),
            'deposit_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'settlement_account': forms.Select(attrs={'class':'form-control select2', 'style':'width:100% !important;'  }),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)

            ld_no = None

            # POST request
            if self.data.get(self.add_prefix('ld_no')):
                try:
                    ld_no = financial_calculation_models.FinancialCalculations.objects.get(
                        id=self.data.get(self.add_prefix('ld_no'))
                    )
                except:
                    pass

            # GET request (initial data)
            elif self.initial.get('ld_no'):
                try:
                    ld_no = financial_calculation_models.FinancialCalculations.objects.get(
                        id=self.initial.get('ld_no')
                    )
                except:
                    pass

            if ld_no:
                self.fields['settlement_account'].queryset = beneficiary_companies.BankAccount.objects.filter(
                    finance_company=ld_no.finance_company
                )
            else:
                self.fields['settlement_account'].queryset = beneficiary_companies.BankAccount.objects.none()


EccPccSettlementFormSet = modelformset_factory(
    financial_calculation_models.EccPccSettlement,
    form=EccPccSettlementForm,
    extra=0   # ⭐ VERY IMPORTANT
)

