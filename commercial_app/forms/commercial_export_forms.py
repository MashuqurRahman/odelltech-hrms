from django import forms
from f_nd_b_app.models import files_models
from merchant_app.models import budget_models,export_request_models,style_models,lot_number_models,size_scale_models, sales_contract_models
from django.forms import ClearableFileInput
from django.forms import modelformset_factory
from commercial_app.models import export_models
from hr_app.models import employee_models

class InvoiceNumberForm(forms.ModelForm):
    class Meta:
        model = export_models.InvoiceNumber
        fields = "__all__"   
        widgets = {
            "invoice_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "exp_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "vessel_info": forms.Textarea(attrs={"rows": 2, "class": "form-control"}),
            "invoice_number": forms.TextInput(attrs={"class": "form-control"}),
            "exp_no": forms.TextInput(attrs={"class": "form-control"}),
            "port_of_loading": forms.Select(attrs={"class": "form-select"}),
            "total_net_weight": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "total_gross_weight": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "total_cbm": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "exp_doc": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }


class ExportRequestFilterForm(forms.Form):

    request_type = forms.ChoiceField(choices=((None, '-- SELECT --'),('all', 'ALL'),('running','Running'),('archived','Archived')),required=False )
    file = forms.ModelMultipleChoiceField(queryset=files_models.Files.objects.all().order_by('-id'),required=False,label="File")
    order=forms.ModelMultipleChoiceField(queryset=files_models.BacklogBudgets.objects.none(),required=False,label="Order")
class BillOfExchangeFilterForm(forms.Form):
    request_type = forms.ChoiceField(choices=((None, '-- SELECT --'),('all', 'ALL'),('running','Running'),('archived','Archived')),required=False )
    file = forms.ModelMultipleChoiceField(queryset=files_models.Files.objects.all().order_by('-id'),required=False,label="File")
    order=forms.ModelMultipleChoiceField(queryset=files_models.BacklogBudgets.objects.none(),required=False,label="Order")


class CommercialExportRequestsForm(forms.ModelForm):
    class Meta:
        model = export_models.CommercialExportRequests
        exclude=('export_request','invoice_number')
        widgets = {
            'ho_date_to_forworder': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'eta': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'ic_apply_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'ic_collect_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            's_b_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'bl_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'bl_collect_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'bill_check_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fri_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'shipment_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'cut_of_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'inspection_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'ex_factory_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'odell_truck': forms.NumberInput(attrs={'class': 'form-control'}),
            'out_truck': forms.NumberInput(attrs={'class': 'form-control'}),
            'cnf_cost': forms.NumberInput(attrs={'class': 'form-control'}),
            'transport_cost': forms.NumberInput(attrs={'class': 'form-control'}),
            'dise_freight': forms.NumberInput(attrs={'class': 'form-control'}),
            'carton_qty': forms.NumberInput(attrs={'class': 'form-control'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control'}),
            'cbm': forms.NumberInput(attrs={'class': 'form-control'}),
            'final_bill': forms.NumberInput(attrs={'class': 'form-control'}),
            'shipping_bill_no': forms.TextInput(attrs={'class': 'form-control'}),
            'bl_awb_lr_no': forms.TextInput(attrs={'class': 'form-control'}),
            'cnf_req_bill_no': forms.TextInput(attrs={'class': 'form-control'}),
            'ud_number': forms.TextInput(attrs={'class': 'form-control'}),
            'is_archive': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control col-1 row-1',
                'placeholder': 'Enter remarks here...',
                'rows': 1,   # row=1
                'cols': 1,   # col=1
            }),
            "bl_documents": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "invoice_number_bill_of_exchange": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "ic_doc": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "co_gsp": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "final_packing_list": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "bill_of_export": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "bill_of_exchange": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['destination_port'].empty_label = "--SELECT--"
        self.fields['destination_country'].empty_label = "--SELECT--"
        self.fields['forworder_name'].empty_label = "--SELECT--"
        self.fields['ex_factory'].empty_label = "--SELECT--"
        self.fields['forworder_name'].widget.attrs.update({'class': 'form-control'})




class CommercialExportSizewiseQuantityForm(forms.ModelForm):
    class Meta:
        model = export_request_models.ExportSizewiseQuantity
        fields = ['com_qty', 'com_value','com_ctn','com_sku','com_hs_code']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['com_value'].widget.attrs['readonly'] = True
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'


class CommercialInvoiceSizewiseQuantityForm(forms.ModelForm):
    class Meta:
        model = export_request_models.ExportSizewiseQuantity
        fields = ['com_qty', 'com_value','com_ctn','com_sku','com_hs_code']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['com_value'].widget.attrs['readonly'] = True
        self.fields['com_qty'].required = False
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'


class CommercialInvoiceSizewiseQuantityForms(forms.ModelForm):
    class Meta:
        model = export_request_models.ExportSizewiseQuantity
        fields = ['com_qty', 'com_value','com_ctn','com_sku','com_hs_code']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['com_value'].widget.attrs['readonly'] = True
        self.fields['com_qty'].required = False
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'


CommercialExportSizewiseQuantityFormSet = modelformset_factory(
    export_request_models.ExportSizewiseQuantity,
    form=CommercialInvoiceSizewiseQuantityForms,
    extra=0,  # No extra blank forms
    can_delete=False  # Disable row deletion
)
class CommercialInvoiceSizewiseQuantityUpadateForms(forms.ModelForm):
    class Meta:
        model = export_models.InvoiceSizewiseQuantity
        fields = ['com_qty', 'com_value','com_ctn','com_sku','com_hs_code']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['com_value'].widget.attrs['readonly'] = True
        self.fields['com_qty'].required = False
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'





class CommercialInvoiceExtarcostForms(forms.ModelForm):
    class Meta:
        model=export_request_models.CommercialExtraCostAdjustments
        fields = ['heading', 'cost','remarks']
        exclude=('export_request','documents')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['heading'].widget.attrs['readonly'] = True
        self.fields['remarks'].widget.attrs['readonly'] = True
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'

CommercialInvoiceExtarcostFormSet = modelformset_factory(
    export_request_models.CommercialExtraCostAdjustments,
    form=CommercialInvoiceExtarcostForms,
    extra=0,  # No extra blank forms
    can_delete=False  # Disable row deletion
)


class CommercialInvoiceExtarcostForms(forms.ModelForm):
    class Meta:
        model =export_request_models.CommercialExtraCostAdjustments
        fields = ['heading', 'cost']
        exclude = ('export_request', 'documents')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['heading'].widget.attrs['readonly'] = True
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'

# Formset
CommercialInvoiceExtarcostFormSet = modelformset_factory(
    export_request_models.CommercialExtraCostAdjustments,
    form=CommercialInvoiceExtarcostForms,
    extra=0,  # No extra blank forms
    can_delete=False
)



CommercialExportSizewiseQuantityUpdateFormSet = modelformset_factory(
    export_models.InvoiceSizewiseQuantity,
    form=CommercialInvoiceSizewiseQuantityForms,
    extra=0,  # No extra blank forms
    can_delete=False  # Disable row deletion
)



class CommercialExtraCostAdjustmentsForm(forms.ModelForm):
    class Meta:
        model = export_request_models.CommercialExtraCostAdjustments
        fields = ['heading', 'cost']
        widgets = {
            'heading': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter heading'}),
            'cost': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter cost'}),
        }

CommercialExtraCostAdjustmentsFormSetUpdate = modelformset_factory(
    export_request_models.CommercialExtraCostAdjustments,
    form=CommercialExtraCostAdjustmentsForm,
    extra=0,  # how many blank rows to show
    can_delete=True  # allow removing
)

class BudgetAlignComUserForm(forms.Form):
    commercial_employee = forms.ModelMultipleChoiceField(
        queryset=employee_models.Employees.objects.filter(department__id__in=[20,21,22,23,375], emplyment_status='running'),
        required=True,
        label="Commercial Employee"
    )

class ForwarderNameForm(forms.ModelForm):
    class Meta:
        model = export_models.ForwarderName
        fields = "__all__"
        labels = {
            'contact': "Contact No"
        }
        widgets = {
            'address': forms.TextInput(attrs={'rows': 1, 'cols': 1})
        }

class ExportRequestFormforCommercial(forms.ModelForm):
    class Meta:
        model = export_request_models.ExportRequests
        fields = ['buyer_bank']
        labels = {
            'buyer_bank': "Buyer Bank"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['buyer_bank'].empty_label = "--SELECT--"
        self.fields['buyer_bank'].widget.attrs.update({'class': 'form-control'})

class CommercialDocumentChecklistForm(forms.ModelForm):
    class Meta:
        model = export_models.CommercialDocumentChecklist
        fields = "__all__"
        exclude = ['export_request', 'com_export_request']
        widgets = {
            'forwarding_letter': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'commercial_invoice': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'packing_list': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'details_packing_list': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'exp': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'bill_of_export': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'bl': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'co': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'others': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }


class BackToMerchantForm(forms.ModelForm):
    class Meta:
        model = export_request_models.ExportRequests
        fields = ('commercial_comment',)
        labels = {
            'commercial_comment': "Remarks"
        }
        widgets = {
            'commercial_comment': forms.Textarea(attrs=({'rows': 1, 'cols': 1}))
        }

class InvoiceExtraCostForm(forms.ModelForm):
    class Meta:
        model = export_models.InvoiceExtraCost
        fields = "__all__"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})

InvoiceExtraCostFormset = modelformset_factory(
    export_models.InvoiceExtraCost,
    form=InvoiceExtraCostForm,
    extra=1,
    can_delete=True

)

class InvoiceFilterForm(forms.Form):
    file = forms.ModelMultipleChoiceField(queryset=files_models.Files.objects.all().order_by('-id'),required=False,label="File")
    order=forms.ModelMultipleChoiceField(queryset=files_models.BacklogBudgets.objects.none(),required=False,label="Order")

