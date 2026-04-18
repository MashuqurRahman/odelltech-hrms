from django import forms
from django.forms import formset_factory, modelformset_factory
from merchant_app.models import lot_number_models, purchase_order_models, style_models, budget_models, size_scale_models

class DateInput(forms.DateInput):
    input_type = 'date'

class LotNumberForm(forms.ModelForm):
    shipment_date = forms.DateField(widget=DateInput(attrs={'type':'date'}), label="Shipment Date")
    fri_date = forms.DateField(widget=DateInput(attrs={'type':'date'}), label="FRI Date")
    class Meta:
        model = lot_number_models.LotNumbers
        exclude = ('value',)
        fields = ('lot_number', 'shipment_date', 'quantity','fri_date')
        labels = {
            'lot_number': "Lot Number"
        }

LotNumberFormSet = formset_factory(LotNumberForm)

class PurchaseOrderForm(forms.ModelForm):
    
    
    class Meta:
        model = purchase_order_models.PurchaseOrders
        fields = ('style', 'purchase_order_number','po_receive_date','confirm_unit_price')
        labels = {
            'confirm_unit_price': 'Confirm Price/GMT',
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['style'].empty_label = "--SELECT--"
        # self.fields['purchase_order_file'].required = False
        self.fields['confirm_unit_price'].required = True
        self.fields['style'].required = True

class PurchaseOrderFileForm(forms.Form):
    po_documents = forms.FileField(widget=forms.ClearableFileInput(attrs={'multiple': True}), required=False,label='PO Documents: Select multiple files at a time')


#LOT DIVISION

class LotDivisionForm(forms.ModelForm):
    prev_lot_no = forms.CharField(disabled=True, required=False, label="Lot No")
    prev_fri_date = forms.CharField(disabled=True, required=False, label="FRI Date")
    prev_shipment_date = forms.CharField(disabled=True, required=False, label="Shipment Date")
    prev_quantity = forms.CharField(disabled=True, required=False, label="Quantity")
    remaining_balnace = forms.CharField(disabled=True, required=False, label="Remaining Balance")
    style = forms.ModelChoiceField(queryset=style_models.Styles.objects.all(), required=False)
    lot_no = forms.ModelChoiceField(queryset=lot_number_models.LotNumbers.objects.all(), label = "Lot Number")
    budget = forms.ModelChoiceField(queryset=budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved"), required=False)
    class Meta:
        model = lot_number_models.LotNumbers
        fields = ('purchase_number', 'shipment_date', 'fri_date', 'lot_number', 'quantity',)
        labels = {
            'purchase_number': "PO",
            'shipment_date': "New Shipment Date",
            'fri_date': "New FRI Date",
            'lot_number': "New Lot Number",
            'quantity': "New Quantity"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lot_no'].empty_label = "--SELECT--"
        self.fields['purchase_number'].empty_label = "--SELECT--"
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['style'].empty_label = "--SELECT--"
        

        if 'budget' in self.data or 'style' in self.data or 'purchase_number' in self.data:
            try:
                budget_id = int(self.data.get('budget'))
                style_id = int(self.data.get('style'))
                po_id = int(self.data.get('purchase_number'))
                style_ids = budget_models.Budgets.objects.filter(budget_name__id=budget_id).values_list('style', flat=True)
                self.fields['budget'].queryset = budget_models.BudgetNames.objects.all()
                self.fields['style'].queryset = style_models.Styles.objects.filter(id__in=style_ids)
                self.fields['purchase_number'].queryset = purchase_order_models.PurchaseOrders.objects.filter(style__id=style_id)
                self.fields['lot_no'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number=po_id)
            except (ValueError, TypeError):
                pass

    def clean(self):
        cleaned_data = super().clean()
        fri_date = cleaned_data.get('fri_date')
        shipment_date = cleaned_data.get('shipment_date')
        purchase_number = cleaned_data.get('purchase_number')
        lot_number = cleaned_data.get('lot_number')

        if purchase_number and lot_number:
            if lot_number_models.LotNumbers.objects.filter(purchase_number=purchase_number, lot_number=lot_number).exists():
                self.add_error('lot_number', "This Lot number is already exist for this po")

        if fri_date and shipment_date:
            if fri_date > shipment_date:
                self.add_error('fri_date', "New FRI Date must be less than New Shipment Date")
            elif fri_date == shipment_date:
                self.add_error('fri_date', "New FRI Date and New Shipment Date should not be same")
        return cleaned_data
    


class LotDivisionSizeScaleForm(forms.ModelForm):
    new_quantity = forms.FloatField(required=False, label="New Quantity")
    class Meta:
        model = size_scale_models.SizeScales
        fields = ['new_quantity']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['new_quantity'].widget.attrs.update({'class': 'form-control'})

LotDivisionSizeScaleFormSet = modelformset_factory(
    size_scale_models.SizeScales,
    form=LotDivisionSizeScaleForm,
    extra=0
)     