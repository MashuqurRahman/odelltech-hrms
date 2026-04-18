from django import forms

from django.utils.translation import gettext_lazy as _

from commercial_app.models.UD import consignment_models
from merchant_app.models import pi_upload_models,sales_contract_models,fabric_models,accessory_models

class ConsignmentCreateForm(forms.ModelForm):
    class Meta:
        model = consignment_models.Consignments
        fields = '__all__'
        widgets = {
            'edd': forms.DateInput(attrs={'type':'date'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'mail_frm': forms.DateInput(attrs={'type':'date'}),
            'bl_date': forms.DateInput(attrs={'type':'date'}),
            'on_board_date': forms.DateInput(attrs={'type':'date'}),
            'eta': forms.DateInput(attrs={'type':'date'}),
            'etd': forms.DateInput(attrs={'type':'date'}),
            'berth_date': forms.DateInput(attrs={'type':'date'}),
            'un_stuff_date': forms.DateInput(attrs={'type':'date'}),
            'docs_to_c_nd_f': forms.DateInput(attrs={'type':'date'}),
            'docs_to_c_nd_f': forms.DateInput(attrs={'type':'date'}),
            'delivered_date': forms.DateInput(attrs={'type':'date'}),
            'bill_checked_date': forms.DateInput(attrs={'type':'date'}),
            'remarks': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['supplier'].required=False
        self.fields['btb_lc'].empty_label = "--SELECT--"
        self.fields['btb_lc'].required=True
        self.fields['delivery_point'].empty_label = "--SELECT--"

class ConsignmentPICreateForm(forms.Form):
    pi=forms.ModelMultipleChoiceField(queryset=pi_upload_models.SupplierPIs.objects.all(),required=True)
    # class Meta:
    #     model = consignment_models.ConsignmentPIs
    #     fields = ('pi',)
    #     # exclude='__all__'
       
    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.fields['pi'] = forms.ModelMultipleChoiceField(
    #         queryset=pi_upload_models.SupplierPIs.objects.all(),
    #         widget=forms.SelectMultiple,  # You can use a different widget like SelectMultiple if preferred
    #         required=True
    #     )
    #     self.fields['pi'].empty_label = "--SELECT--"

class ConsignmentPIFabricCreateForm(forms.ModelForm):
    class Meta:
        model = pi_upload_models.SupplierPiFabrics
        fields = ('received_qty',)
    def __init__(self, *args, **kwargs):
        super(ConsignmentPIFabricCreateForm, self).__init__(*args, **kwargs)
        self.fields['received_qty'].widget.attrs.update({'class': 'form-control'})
class ConsignmentPIAccessoriesCreateForm(forms.ModelForm):
    class Meta:
        model = pi_upload_models.SupplierPIAccessories
        fields = ('received_qty',)
    def __init__(self, *args, **kwargs):
        super(ConsignmentPIAccessoriesCreateForm, self).__init__(*args, **kwargs)
        self.fields['received_qty'].widget.attrs.update({'class': 'form-control'})


class ConsignmentDocumentCreateForm(forms.Form):
    file = forms.FileField(
        widget=forms.ClearableFileInput(attrs={'multiple': True}),
        label="Upload Files",
    )
    # class Meta:
    #     model = consignment_models.ConsignmentDocuments
    #     fields = ('file',)
    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.fields['file'] = forms.FileField(
    #         widget=forms.ClearableFileInput(attrs={'multiple': True}),
    #         required=True
    #     )



class ConsignmentSalesContractCreateForm(forms.Form):
    sales_contract=forms.ModelMultipleChoiceField(queryset=sales_contract_models.BuyerSalesContracts.objects.all(),required=True)


class ConsignmentsalesContractFabicCreateForm(forms.ModelForm):
    receive_quantity = forms.FloatField(
        widget=forms.NumberInput(attrs={'class': 'form-control'}),required=False
    )
    class Meta:
        model = fabric_models.ConsolidatedFabricBudgets
        fields = ('receive_quantity',)
        exclude= '__all__'
    # def __init__(self, *args, **kwargs):
    #     super(ConsignmentsalesContractFabicCreateForm, self).__init__(*args, **kwargs)
    #     self.fields['booking_quantity'].widget.attrs.update({'class': 'form-control'})
class ConsignmentsalesContractAccessoryCreateForm(forms.ModelForm):
    receive_quantity = forms.FloatField(
        widget=forms.NumberInput(attrs={'class': 'form-control'}),required=False
    )
    class Meta:
        model = accessory_models.ConsolidatedAccessoryBudgets
        fields = ('receive_quantity',)
        exclude= '__all__'
        
    # def __init__(self, *args, **kwargs):
    #     super(ConsignmentsalesContractAccessoryCreateForm, self).__init__(*args, **kwargs)
    #     self.fields['booking_quantity'].widget.attrs.update({'class': 'form-control'})

class ConsignmentSalasContractCreateForm(forms.ModelForm):
    class Meta:
        model = consignment_models.Consignments
        fields = '__all__'
        widgets = {
            'edd': forms.DateInput(attrs={'type':'date'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'mail_frm': forms.DateInput(attrs={'type':'date'}),
            'bl_date': forms.DateInput(attrs={'type':'date'}),
            'on_board_date': forms.DateInput(attrs={'type':'date'}),
            'eta': forms.DateInput(attrs={'type':'date'}),
            'etd': forms.DateInput(attrs={'type':'date'}),
            'berth_date': forms.DateInput(attrs={'type':'date'}),
            'un_stuff_date': forms.DateInput(attrs={'type':'date'}),
            'docs_to_c_nd_f': forms.DateInput(attrs={'type':'date'}),
            'docs_to_c_nd_f': forms.DateInput(attrs={'type':'date'}),
            'delivered_date': forms.DateInput(attrs={'type':'date'}),
            'bill_checked_date': forms.DateInput(attrs={'type':'date'}),
            'remarks': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['supplier'].required=False

        self.fields['delivery_point'].empty_label = "--SELECT--"