from django import forms
from merchant_app.models import wash_models, supplier_models

class WashForm(forms.ModelForm):
    
    class Meta:
        model = wash_models.Washings
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style')
        
        labels = {
            'name': 'Plant name',
        }
        
        widgets = {
          'process_details': forms.Textarea(attrs={'rows':'row_number'}),
        }
    
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)        
        self.fields['plant_type'].required = False
        self.fields['plant_origin'].required = False
        self.fields['plant_type'].label = "Supplier Selection Process"
        self.fields['name'].queryset = supplier_models.Suppliers.objects.filter(supplier_type='wash')
        self.fields['name'].empty_label = '--SELECT--'

class ConsolidatedWashBudgetsForm(forms.ModelForm):
    class Meta:
        model = wash_models.ConsolidatedWashBudgets
        # exclude = ['consolidated_base_wash']  # exclude this field
        fields = '__all__'
        widgets = {
            'process_details': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Process Details'}),
            'process_cost': forms.NumberInput(attrs={'placeholder': 'Process Cost'}),
            'd_crinkle': forms.NumberInput(attrs={'placeholder': 'D Crinkle'}),
            'whisker': forms.NumberInput(attrs={'placeholder': 'Whisker'}),
            'tagging': forms.NumberInput(attrs={'placeholder': 'Tagging'}),
            'destroy': forms.NumberInput(attrs={'placeholder': 'Destroy'}),
            'over_dye': forms.NumberInput(attrs={'placeholder': 'Over Dye'}),
            'sand_blasting': forms.NumberInput(attrs={'placeholder': 'Sand Blasting'}),
            'pp_spray': forms.NumberInput(attrs={'placeholder': 'PP Spray'}),
            'other': forms.NumberInput(attrs={'placeholder': 'Other'}),
        }

    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)        
        self.fields['consolidated_base_wash'].empty_label = '--SELECT--'
        self.fields['consolidated_base_wash'].disabled=True
        # self.fields['plant_origin'].required = False
    #     self.helper = FormHelper()
    #     self.helper.form_show_labels = False



class ConsolidatedWashBudgetsNewForm(forms.ModelForm):
    class Meta:
        model = wash_models.ConsolidatedWashBudgets
        # exclude = ['consolidated_base_wash']  # exclude this field
        fields = '__all__'
        widgets = {
            'process_details': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Process Details'}),
            'process_cost': forms.NumberInput(attrs={'placeholder': 'Process Cost'}),
            'd_crinkle': forms.NumberInput(attrs={'placeholder': 'D Crinkle'}),
            'whisker': forms.NumberInput(attrs={'placeholder': 'Whisker'}),
            'tagging': forms.NumberInput(attrs={'placeholder': 'Tagging'}),
            'destroy': forms.NumberInput(attrs={'placeholder': 'Destroy'}),
            'over_dye': forms.NumberInput(attrs={'placeholder': 'Over Dye'}),
            'sand_blasting': forms.NumberInput(attrs={'placeholder': 'Sand Blasting'}),
            'pp_spray': forms.NumberInput(attrs={'placeholder': 'PP Spray'}),
            'other': forms.NumberInput(attrs={'placeholder': 'Other'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['consolidated_base_wash'].empty_label = '--SELECT--'
        self.fields['consolidated_base_wash'].label = 'Wash'
        self.fields['process_details'].label = 'Process Details'
        self.fields['process_cost'].label = 'Process Cost'
        self.fields['d_crinkle'].label = 'D Crinkle'
        self.fields['over_dye'].label = 'Over Dye'
        self.fields['sand_blasting'].label = 'Sand Blasting'
        self.fields['pp_spray'].label = 'PP Spray'
        self.fields['plant_type'].label = 'Plant Type'
        self.fields['plant'].empty_label = '--SELECT--'