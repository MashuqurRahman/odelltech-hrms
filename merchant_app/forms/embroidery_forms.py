from django import forms
from merchant_app.models import embroidery_models

class EmbroideryForm(forms.ModelForm):
    
    class Meta:
        model = embroidery_models.Embroideries
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style')
        
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)        
        self.fields['process_details'].required = False


class ConsolidatedEmbroideryBudgetsForm(forms.ModelForm):
    class Meta:
        model = embroidery_models.ConsolidatedEmbroideryBudgets
        fields = '__all__'
        widgets = {
            'embroidery_cost': forms.NumberInput(attrs={'placeholder': 'Cost per piece'}),
            'supplier_type': forms.Select(attrs={'class': 'form-select'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['consolidated_base_embroidery'].empty_label = '--SELECT--'
        self.fields['consolidated_base_embroidery'].label = 'Embroidery'
        self.fields['embroidery_cost'].required = True
        self.fields['embroidery_cost'].label = 'Embroidery Cost'
        self.fields['supplier_type'].label = "Supplier Type"
        
class ConsolidatedEmbroideryBudgetsUpdateForm(forms.ModelForm):
    class Meta:
        model = embroidery_models.ConsolidatedEmbroideryBudgets
        fields = '__all__'
        widgets = {
            'embroidery_cost': forms.NumberInput(attrs={'placeholder': 'Cost per piece'}),
            'supplier_type': forms.Select(attrs={'class': 'form-select'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['consolidated_base_embroidery'].empty_label = '--SELECT--'
        self.fields['consolidated_base_embroidery'].disabled=True
        self.fields['embroidery_cost'].required = True
        self.fields['consolidated_base_embroidery'].label = 'Embroidery'
        self.fields['embroidery_cost'].label = 'Embroidery Cost'
        self.fields['supplier_type'].label = "Supplier Type"