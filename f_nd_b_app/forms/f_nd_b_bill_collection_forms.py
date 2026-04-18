from django import forms
from commercial_app.models import export_models
from f_nd_b_app.models import advance_payment_receiving_models,f_nd_b_export_request_models, files_models


budget_choices = (
    ('','--SELECT--'),
    ('back_to_com', "Back To Commercial"),
)
# class FDBCForm(forms.Form):
#     fdbc = forms.CharField(
#         label="FDBC",
#         required=False,
#         widget=forms.TextInput(attrs={'class': 'form-control'})
#     )

class FDBCForm(forms.ModelForm):
    class Meta:
        model = advance_payment_receiving_models.FDBC
        fields = ['fdbc']
        widgets = {
            'fdbc': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter FDBC'
            })
        }
class FnbBExportRequestsForm(forms.ModelForm):
    class Meta:
        model = f_nd_b_export_request_models.FnbBExportRequests
        exclude = ['export_request', 'com_request']
        widgets = {
            'shipping_bill_sub_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'bill_submitted_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'filanl_bills_sub_to_bank_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'remarks': forms.TextInput(attrs={'class': 'form-control'}),
            'fdbc_no': forms.Select(attrs={'class': 'form-control'}),
            'submit_to_bill_realistion': forms.Select(attrs={'class': 'form-control'}),
            'expected_due_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'bank_to_bank_doc_submission_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'courier_name': forms.TextInput(attrs={'class': 'form-control'}),
            'courier_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'courier_details': forms.TextInput(attrs={'class': 'form-control'}),
            'actual_due_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'maturity_copy': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'payment_rcvd_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'rcvd_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'fdbc_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'is_archive': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fdbc_no'].empty_label = "--SELECT--"
        self.fields['fdbc_no'].queryset =advance_payment_receiving_models.FDBC.objects.all()
class FnbBExportRequestsActualDueDateForm(forms.ModelForm):
    status = forms.ChoiceField(choices=budget_choices, label='', widget=forms.Select(attrs={'class': 'form-control d-none-label'}),required=False)
    class Meta:
        model = f_nd_b_export_request_models.FnbBExportRequests
        exclude = ['export_request', 'com_request']
        widgets = {
            'remarks': forms.TextInput(attrs={'class': 'form-control'}),
            'actual_due_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'maturity_copy': forms.ClearableFileInput(attrs={'class': 'form-control'}),

        }


class FnbBExportRequestsCreateForm(forms.ModelForm):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all(), empty_label="--SELECT--")
    order = forms.ModelChoiceField(queryset=files_models.BacklogBudgets.objects.all(), empty_label="--SELECT--")
    invoice_no = forms.ModelMultipleChoiceField(queryset=export_models.CommercialExportRequests.objects.none().order_by('-id'), label='Invoice No', required=True)
    class Meta:
        model = f_nd_b_export_request_models.FnbBExportRequests
        exclude = ['export_request', 'com_request']
        widgets = {
            'shipping_bill_sub_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'bill_submitted_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'filanl_bills_sub_to_bank_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'remarks': forms.TextInput(attrs={'class': 'form-control'}),
            'fdbc_no': forms.Select(attrs={'class': 'form-control'}),
            'expected_due_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'bank_to_bank_doc_submission_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'courier_name': forms.TextInput(attrs={'class': 'form-control'}),
            'courier_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'courier_details': forms.TextInput(attrs={'class': 'form-control'}),
            'actual_due_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'maturity_copy': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'payment_rcvd_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fdbc_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'rcvd_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_archive': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fdbc_no'].empty_label = "--SELECT--"
        self.fields['invoice_no'].queryset = export_models.CommercialExportRequests.objects.none()
        if 'order' in self.data:
            try:
                order_id = int(self.data.get('order'))
                budget_ids = files_models.BacklogBudgets.objects.filter(id=order_id).values_list('budget', flat=True)
                self.fields['invoice_no'].queryset = export_models.CommercialExportRequests.objects.filter(export_request__budget__id__in=list(budget_ids),com_f_nd_b_export_request_bill_of_exchange__isnull=True)

            except (ValueError, TypeError):
                pass  
        else:
            self.fields['invoice_no'].queryset = export_models.CommercialExportRequests.objects.none()