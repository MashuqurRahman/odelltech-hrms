from django import forms
from django.forms import widgets
from hr_app.models import department_models
from django.db.models import Sum
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models,back_to_back_models,advance_payment_receiving_models,bill_realisation_models,beneficiary_companies,f_nd_b_export_request_models
from merchant_app.models import budget_models,supplier_models,style_models,procurement_models,purchase_order_models,btb_opening_request_models,pi_upload_models,buyer_info_models
from datetime import date,timedelta

class BillsRealisationForm(forms.ModelForm):
    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all().order_by("-id"),
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'disabled': True
        })
    )

    bank_sl = forms.CharField(
        label="Bank SL",
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'readonly': True
        })
    )

    ac_bill_value = forms.DecimalField(
        label='Ac. Bill Value',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': True
        })
    )
    adjusted_value = forms.DecimalField(
        label='Adjusted Value',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': True
        })
    )

    bank_submitted_value = forms.DecimalField(
        label='Bank Submitted Value',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': True
        })
    )

    payment_date = forms.DateField(
        label='Payment Date',
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )

    realised_date = forms.DateField(
        label='Realised Date',
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'

        }),
        required=False

    )

    class Meta:
        model = bill_realisation_models.BillsRealisation
        fields = [
            'fac',
            'lac',
            'air_freight',
            'dollar_rate',
            'bank_discrapancy_value',
            'payment_date',
            'realised_date',
            'fdbc',
            'remarks',
            'short',
            'is_exceptional',
        ]
        labels = {
            'fac': 'FAC',
            'lac': 'LAC',
            'air_freight': 'Air Freight',
            'dollar_rate': 'Dollar Rate',
            'bank_discrapancy_value': 'Bank Discrepancy Value',
            'payment_date': 'Payment Date',
            'realised_date': 'Realised Date',
            'fdbc': 'FDBC',
            'remarks': 'Remarks',
            'short': 'Short',
            'is_exceptional': 'Is Exceptional',
        }
        widgets = {
            'fac': forms.NumberInput(attrs={'class': 'form-control'}),
            'lac': forms.NumberInput(attrs={'class': 'form-control'}),
            'air_freight': forms.NumberInput(attrs={'class': 'form-control'}),
            'dollar_rate': forms.NumberInput(attrs={'class': 'form-control'}),
            'bank_discrapancy_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'fdbc': forms.Select(attrs={
                'class': 'form-control',
                'disabled': True
                
            }),
            'is_exceptional': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)
        super().__init__(*args, **kwargs)
        self.fields['fdbc'].required=False
    def clean(self):
        """
        disabled fields POST data te ase na,
        তাই instance / initial value ধরে রাখি
        """
        cleaned_data = super().clean()

        if self.instance.pk:
            cleaned_data['fdbc'] = self.instance.fdbc

        return cleaned_data
    

class FundAllocationForm(forms.Form):
    account_id = forms.IntegerField(widget=forms.HiddenInput())
    account_number = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'readonly': True,
            'class': 'form-control'
        })
    )
    amount = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter amount'
        })
    )

from django.forms import formset_factory

FundAllocationFormSet = formset_factory(
    FundAllocationForm,
    extra=0
)


class BankAccountFilterForm(forms.Form):
    finance_company = forms.ModelChoiceField(
        queryset=beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all(),
        required=False,
        empty_label="All Companies",
        label="Finance Company"
    )



class BillCollectionFilterForm(forms.Form):
    company = forms.ModelChoiceField(
        queryset=beneficiary_companies.F_nb_B_BeneficiaryCompanies.objects.all(),
        required=False,
        empty_label="-- All Companies --",
        label="Company"
    )
    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all(),
        required=False,
        label="File",
        empty_label="-- All Files --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    order_no = forms.ModelChoiceField(
        queryset=files_models.BacklogBudgets.objects.all(),
        required=False,
        label="Order",
        empty_label="-- All Orders --",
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
    buyer_name = forms.ModelChoiceField(
        queryset=buyer_info_models.Buyers.objects.all(),
        required=False,
        label="Buyer",
        empty_label="-- All Buyers --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    # def clean(self):
    #     cleaned_data = super().clean()
    #     from_date = cleaned_data.get('from_date')
    #     to_date = cleaned_data.get('to_date')

    #     if from_date and to_date and from_date > to_date:
    #         raise forms.ValidationError("From Date cannot be after To Date.")





class ActualDueDateForm(forms.ModelForm):
    class Meta:
        model = f_nd_b_export_request_models.FnbBExportRequests
        fields = ['actual_due_date']
        widgets = {
            'actual_due_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            })
        }