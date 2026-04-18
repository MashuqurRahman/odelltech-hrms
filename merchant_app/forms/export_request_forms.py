from django import forms
from f_nd_b_app.models import files_models
from merchant_app.models import budget_models,export_request_models,style_models,lot_number_models,size_scale_models, sales_contract_models
from django.forms import ClearableFileInput
from django.forms import modelformset_factory
from django.forms import inlineformset_factory
class FileBudgetForm(forms.Form):
    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all(),
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    budget = forms.ModelChoiceField(
        queryset=budget_models.BudgetNames.objects.none(),
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'file' in self.data:
            # For example, filter budgets based on selected file or just load all budgets
            self.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(
                file_budget_merchant_app__isnull=False,
                management_budget_submit_status='Approved'
            )



class ExportRequestCreate(forms.ModelForm):
    style = forms.ModelMultipleChoiceField(
        queryset=style_models.Styles.objects.none(),
        required=False,
    )

    lot_number = forms.ModelMultipleChoiceField(
        queryset=lot_number_models.LotNumbers.objects.none(),
        required=False,
        label = "Lot Number"
    )
    packing_list = forms.FileField(
        label="Packing List",
        required=False,
        widget=ClearableFileInput(attrs={'multiple': True})
    )
    delivery_terms = forms.CharField(disabled=True, required=False, label="Delivery Terms")
    payment_terms = forms.CharField(disabled=True, required=False, label="Payment Terms")
    lc_ship_date = forms.CharField(disabled=True, required=False, label="LC Shipment Date")
    lc_experty_date = forms.CharField(disabled=True, required=False, label="LC Expire Date")
    sales_contract_no = forms.CharField(disabled=True, required=False, label="Sales Contract No")
    buyer_name = forms.CharField(disabled=True, required=False, label="Buyer Name")

    class Meta:
        model = export_request_models.ExportRequests
        exclude = ['sc_lc_number','shipment_date','inspection_date']
        labels = {
            'mode_of_shipment': "Mode of Shipment",
            'destination_country': "Destination Country",
            'destination_port': "Destination Port",
            # 'shipment_date': "Shipment Date",
            'cut_of_date': "Cut of Date",
            'ex_factory': "Ex-Factory",
            # 'inspection_date': "Inspection Date",
            'ex_factory_date': "Ex-Factory Date",
            'carton_qty': "Carton Quantity",
            'cbm': "CBM",
            'dise_freight': "Dise Freight",
            'com_submission': "Submit To Commercial",
            'fri_date': "FRI Date",
            'buyer_bank': "Buyer Bank"
        }
        widgets = {
            # 'shipment_date': forms.DateInput(attrs={'type': 'date'}),
            'cut_of_date': forms.DateInput(attrs={'type': 'date'}),
            # 'inspection_date': forms.DateInput(attrs={'type': 'date'}),
            'ex_factory_date': forms.DateInput(attrs={'type': 'date'}),
            'fri_date': forms.DateInput(attrs={'type': 'date'}),
            'remarks': forms.TextInput(attrs={'rows': 1, 'cols': 1, 'class': 'form-control'})
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['destination_country'].empty_label = "--SELECT--"
        self.fields['destination_port'].empty_label = "--SELECT--"
        self.fields['ex_factory'].empty_label = "--SELECT--"
        self.fields['buyer_bank'].empty_label = "--SELECT--"
        self.fields['buyer_bank'].required = True
        self.fields['cbm'].required = True
        if 'budget' in self.data and 'style' in self.data:
            self.fields['style'].queryset=style_models.Styles.objects.all()
            self.fields['lot_number'].queryset=lot_number_models.LotNumbers.objects.all()

    # def clean(self):
    #     cleaned_data = super().clean()
    #     shipment_date = cleaned_data.get('shipment_date')
    #     ex_factory_date = cleaned_data.get('ex_factory_date')
    #     inspection_date = cleaned_data.get('inspection_date')

    #     if shipment_date and ex_factory_date:
    #         if shipment_date < ex_factory_date or shipment_date == ex_factory_date:
    #             self.add_error('shipment_date', "Shipment date must be greater than Ex-Factory date")

    #     if shipment_date and inspection_date:
    #         if shipment_date < inspection_date or shipment_date == inspection_date:
    #             self.add_error('shipment_date', "Shipment date must be greater than Inspection date")

    #     if ex_factory_date and inspection_date:
    #         if ex_factory_date < inspection_date or ex_factory_date == inspection_date:
    #             self.add_error('ex_factory_date', "Ex-Factory date must be greater than Inspection date")



class SizeScalesForm(forms.ModelForm):
    export_qty = forms.FloatField(required=False)
    export_value = forms.FloatField(required=False)
    export_ctn = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    # export_sku = forms.CharField(
    #     required=False,
    #     widget=forms.TextInput(attrs={'class': 'form-control'})
    # )
    export_hs_code = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = size_scale_models.SizeScales
        fields = [
            'color',
            'size',
            'quantity',
            'unit_price',
            'export_qty',
            'export_value',
            'export_ctn',
            'sku_no',
        ]
        widgets = {

            'color': forms.TextInput(attrs={'readonly': 'readonly', 'class': 'form-control'}),
            'size': forms.TextInput(attrs={'readonly': 'readonly', 'class': 'form-control'}),
            'sku_no': forms.TextInput(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'readonly': 'readonly', 'class': 'form-control'}),
            'unit_price': forms.NumberInput(attrs={'readonly': 'readonly', 'class': 'form-control'}),
            'export_value': forms.NumberInput(attrs={'readonly': 'readonly', 'class': 'form-control'}),
            'export_qty': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Mark reference fields as not required because they will not be changed
        for field in [ 'color', 'size', 'quantity', 'unit_price']:
            self.fields[field].required = False

        if not self.is_bound and self.instance and self.instance.pk:
            self.fields['export_qty'].initial = self.instance.balance



SizeScalesFormSet = modelformset_factory(
    size_scale_models.SizeScales,
    form=SizeScalesForm,
    extra=0,  # or any number of empty forms you want to show
)




class ExportRequestUpdateForms(forms.ModelForm):
    packing_list = forms.FileField(
        label="Packing List",
        required=False,
        widget=ClearableFileInput(attrs={'multiple': True})
    )
    class Meta:
        model = export_request_models.ExportRequests
        exclude = ['sc_lc_number','budget','inspection_date', 'shipment_date']
        widgets = {
            # 'shipment_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'cut_of_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            # 'inspection_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'ex_factory_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fri_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'remarks': forms.TextInput(attrs={'rows': 1, 'cols': 1, 'class': 'form-control'})
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['destination_country'].empty_label = "--SELECT--"
        self.fields['destination_port'].empty_label = "--SELECT--"
        self.fields['ex_factory'].empty_label = "--SELECT--"
        self.fields['buyer_bank'].empty_label = "--SELECT--"
        self.fields['com_submission'].empty_label = "--SELECT--"
        self.fields['cbm'].required = True
        for field_name, field in self.fields.items():
            if field.widget.attrs.get('class') is None:
                field.widget.attrs['class'] = 'form-control'


    

class ExportSizewiseQuantityForm(forms.ModelForm):
    class Meta:
        model = export_request_models.ExportSizewiseQuantity
        fields = ['export_qty', 'export_value', 'export_ctn','export_sku', 'export_hs_code']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['export_sku'].required = False
        self.fields['export_hs_code'].required = False
        self.fields['export_qty'].required = False

        # Make com_qty and com_value readonly

        # Optional: Add Bootstrap classes
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'

ExportSizewiseQuantityFormSet = modelformset_factory(
    export_request_models.ExportSizewiseQuantity,
    form=ExportSizewiseQuantityForm,
    extra=0,  # No extra blank forms
    can_delete=False  # Disable row deletion
)

lastExportSizewiseQuantityFormSet = inlineformset_factory(
    export_request_models.ExportRequests,
    export_request_models.ExportSizewiseQuantity,
    form=ExportSizewiseQuantityForm,
    extra=0,
    can_delete=True
)



class ExportAddStyleForm(forms.Form):
    style = forms.ModelMultipleChoiceField(
        queryset=style_models.Styles.objects.all()
    )

    lot_number = forms.ModelMultipleChoiceField(
        queryset=lot_number_models.LotNumbers.objects.all(),
        label = "Lot Number"
    )



class CommercialExtraCostAdjustmentsForm(forms.ModelForm):
    class Meta:
        model = export_request_models.CommercialExtraCostAdjustments
        fields = ['heading', 'cost', 'documents','remarks',]
        widgets = {
            'heading': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Extra Cost Heading'}),
            'cost': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Cost'}),
            'documents': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 1,
                'cols': 3,
                'placeholder': 'Remarks'
            }),
        }

# Formset
CommercialExtraCostAdjustmentsFormSet = modelformset_factory(
    export_request_models.CommercialExtraCostAdjustments,
    form=CommercialExtraCostAdjustmentsForm,
    extra=1,  # how many blank rows to show
    can_delete=True  # allow removing
)
CommercialExtraCostAdjustmentsFormSetUpdate = modelformset_factory(
    export_request_models.CommercialExtraCostAdjustments,
    form=CommercialExtraCostAdjustmentsForm,
    extra=0,  # how many blank rows to show
    can_delete=True  # allow removing
)