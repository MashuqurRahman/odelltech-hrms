
from django import forms
from django.forms import widgets
from hr_app.models import department_models
from django.db.models import Sum
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models,back_to_back_models,advance_payment_receiving_models,bill_realisation_models,beneficiary_companies,btb_settlement_models
from merchant_app.models import budget_models,supplier_models,style_models,procurement_models,purchase_order_models,btb_opening_request_models,pi_upload_models,buyer_info_models
from datetime import date,timedelta
from django.forms import modelformset_factory

class SetelmentFilterForm(forms.Form):
    company=forms.ModelChoiceField(
        queryset=beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all(),
        required=False,
        label="Company",
        empty_label="-- All Company --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all(),
        required=False,
        label="File",
        empty_label="-- All Files --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    from_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="From Date"
    )
    to_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="To Date"
    )
    supplier=forms.ModelChoiceField(
        queryset=supplier_models.Suppliers.objects.all(),
        required=False,
        label="Supplier",
        empty_label="-- All Supplier --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )




class BTBSettlementForm(forms.ModelForm):
    documents = forms.FileField(
        widget=forms.ClearableFileInput(attrs={
            'multiple': True,
            'class': 'form-control'
        }),
        required=False,
        label="Payment Copy"
    )
    company_balance = forms.DecimalField(
        label='Account Balance',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': True
        })
    )
    order_balance = forms.DecimalField(
        label='Order Balance',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': True
        })
    )
    order_no= forms.CharField(
        label='Order',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'readonly': True
        })
    )
    file_balance = forms.DecimalField(
        label='BTB File Balance',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': True
        })
    )

    class Meta:
        model = btb_settlement_models.BTBSettlement
        fields = [
            'company',
            'file',
            'account',
            'order',
            'payment_date',
            'payment_amount',
            'is_payment_done',
            'btb_payment_request',
        ]
        widgets = {
            'payment_date': forms.DateInput(attrs={'type': 'date'}),
            'payment_amount': forms.NumberInput(attrs={
            'readonly': 'readonly'
        }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ✅ file field disable
        self.fields['file'].disabled = True
        self.fields['file'].label="BTB File"
        self.fields['payment_amount'].label="Payment Amount"
        self.fields['payment_date'].label="Payment Date"

class BTBSettlementPIForm(forms.Form):
    payment_pi_breakdown = forms.IntegerField(widget=forms.HiddenInput())
    pi_number = forms.CharField(
        disabled=True,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control'
        })
    )
    file = forms.CharField(
        disabled=True,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control'
        })
    )
    order_balance = forms.CharField(
        disabled=True,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control'
        })
    )

    received_qty = forms.FloatField(
        disabled=True,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control'
        })
    )

    consignment_value = forms.FloatField(
        disabled=True,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control'
        })
    )
    balance = forms.FloatField(
        disabled=True,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control'
        })
    )

    payment_value = forms.FloatField(
        required=True,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01'
        })
    )
from django.forms import formset_factory

BTBSettlementPIFormSet = formset_factory(
    BTBSettlementPIForm,
    extra=0
)



class BTBSettlementIndexFilterForm(forms.Form):

    company = forms.ModelChoiceField(
        queryset=beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all(),
        required=False,
        empty_label="-- All Company --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all(),
        required=False,
        empty_label="-- All File --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    supplier = forms.ModelChoiceField(
        queryset=supplier_models.Suppliers.objects.all(),
        required=False,
        empty_label="-- All Supplier --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    from_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="From Date"
    )

    to_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="To Date"
    )



class AccountStatementFilterForm(forms.Form):
    company = forms.ModelChoiceField(
        queryset=beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all(),
        required=False,
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    account = forms.ModelChoiceField(
        queryset=beneficiary_companies.BankAccount.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
        empty_label="--SELECT--",
    )

    from_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        required=True,
        label="From Date"
    )

    to_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        required=True,
        label="To Date"
    )
class AccountStatementFileOrderFilterForm(forms.Form):
    company = forms.ModelChoiceField(
        queryset=beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all(),
        required=True,
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    # account = forms.ModelMultipleChoiceField(
    #     queryset=beneficiary_companies.AccountType.objects.all(),
    #     widget=forms.SelectMultiple(attrs={'class': 'form-control'}),
    #     required=False,
    #     label="Account Type"
    # )
    account = forms.ModelChoiceField(
        queryset=beneficiary_companies.BankAccount.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
        empty_label="--SELECT--",
    )
    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all(),
        required=False,
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    order_no = forms.ModelChoiceField(
        queryset=files_models.BacklogBudgets.objects.all(),
        required=False,
        label="Order",
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-control'}),
    )