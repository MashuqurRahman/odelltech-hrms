from django.forms import formset_factory
from django import forms
from merchant_app.models import size_scale_models,budget_models, style_models, purchase_order_models, lot_number_models

class SuperUserCreateStylesizewise_quantityForm(forms.ModelForm):
    class Meta:
        model = size_scale_models.SizeScales
        fields = ('style_number', 'lot_number', 'inseam', 'sku_no',)
        labels = {
            'style_number': "Style Number",
            'lot_number': "Lot Number",
            'sku_no': "SKU"
        }    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['style_number'].empty_label = "--SELECT--"
        self.fields['lot_number'].empty_label = "--SELECT--"
        self.fields['lot_number'].required = True
        self.fields['lot_number'].queryset = lot_number_models.LotNumbers.objects.none()
        if 'style_number' in self.data and 'lot_number' in self.data:
            try:
                style_id = int(self.data.get('style_number'))
                lot_number_id = int(self.data.get('lot_number'))
                self.fields['lot_number'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number__style__id = style_id)
            except(ValueError, TypeError):
                pass

class ExcelImportForm(forms.Form):
    excel_file = forms.FileField(label='Excel File', required=True)

class Stylesizewise_quantityForms(forms.ModelForm):
    class Meta:
        model = size_scale_models.SizeScales
        fields = ('color', 'size', 'quantity', 'unit_price', 'sku_no', 'inseam',)

style_sizewise_quantity_form_set = formset_factory(Stylesizewise_quantityForms)


class SuperUserUpdateStylesizewise_quantityForm(forms.ModelForm):
    class Meta:
        model = size_scale_models.SizeScales
        fields = ('style_number', 'lot_number')
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields['style_number'].empty_label = "--SELECT--"
            self.fields['lot_number'].empty_label = "--SELECT--"
            self.fields['lot_number'].queryset = lot_number_models.LotNumbers.objects.none()
            if 'style_number' in self.data and 'lot_number' in self.data:
                try:
                    style_id = int(self.data.get('style_number'))
                    lot_number_id = int(self.data.get('lot_number'))
                    self.fields['lot_number'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number__style__id = style_id)
                except(ValueError, TypeError):
                    pass

class Stylesizewise_quantityUpdateForms(forms.ModelForm):
    class Meta:
        model = size_scale_models.SizeScales
        fields = ('color', 'size', 'quantity', 'unit_price', 'inseam','sku_no',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['color'].required = True
        self.fields['size'].required = True
        self.fields['quantity'].required = True
        self.fields['unit_price'].required = True

class SizewiseQuantityFilterForm(forms.Form):
    budget = forms.ModelChoiceField(queryset=budget_models.BudgetNames.objects.all(), empty_label="--SELECT--")
