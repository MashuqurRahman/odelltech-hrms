from django import forms
from django.forms import formset_factory
from merchant_app.models import lot_number_models, style_models



class SalesForecastingReportForm(forms.Form):
    Lot_Number=forms.ModelChoiceField(queryset=lot_number_models.LotNumbers.objects.all())    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['Lot_Number'].empty_label = "--SELECT--"
        self.fields['Lot_Number'].queryset = lot_number_models.LotNumbers.objects.all()
        
        
class DxlStyleForm(forms.Form):
    style = forms.ModelChoiceField(queryset=style_models.Styles.objects.all(), empty_label="--SELECT--")