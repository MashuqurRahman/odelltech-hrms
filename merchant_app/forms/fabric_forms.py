from django import forms
from merchant_app.models import fabric_models

class GlobalFabricCreate(forms.ModelForm):
    
    class Meta:
        model = fabric_models.Fabrics
        fields = ('fabric_category','reference','composition','construction','before_wash_weight','after_wash_weight','shrinkage_length','shrinkage_width','dye_process','finishing','origin','width','remarks',)
        exclude =('created_date','fabric_name',)
        
        labels = {
            'before_wash_weight' : "Weight-BW",
            'after_wash_weight' : "Weight-AW",
            'shrinkage_width' : "Shrinkage-Width %",
            'shrinkage_length' :"Shrinkage-Length %",
        }
        widgets = {
            'composition': forms.Textarea(attrs={'rows':1, 'cols':2,'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'rows':1, 'cols':2,'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fabric_category'].empty_label = "--SELECT--"
        self.fields['fabric_category'].label = "Fabric Category"
        self.fields['dye_process'].label = "Dye Process"
        self.fields['fabric_category'].required = True
class FabricMaterialForm(forms.ModelForm):
    
    class Meta:
        model = fabric_models.FabricMaterials
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style','fabric',)

        labels = {
            'shrinkage_width' : "Shrinkage Width %",
            'wastage': "Wastage %"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fabric_application_model'].empty_label = "--SELECT--"
        self.fields['fabric_application_model'].label = "Fabric Application"
        self.fields['cuttable_width'].label = "Cuttable Width"
        self.fields['mill_type'].label = "Mill Type"
        self.fields['mill_origin'].label = "Mill Origin"
        self.fields['mill_name'].label = "Mill Name"
        self.fields['fabric_type'].label = "Fabric Type"
        self.fields['fabric_application_model'].required = True
        self.fields['mill_type'].initial = "--SELECT--"
        self.fields['mill_origin'].initial = "--SELECT--"
        self.fields['unit'].empty_label = "--SELECT--"
        self.fields['mill_name'].empty_label = "--SELECT--"



class FabricMaterialBudgetForm(forms.ModelForm):
    
    class Meta:
        model = fabric_models.ConsolidatedFabricBudgets
        fields = '__all__'
        exclude = ('cmptw_item',)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['base_fabric'].disabled = True
        self.fields['booking_quantity'].widget.attrs['readonly'] = True
        self.fields['supplier_type'].label = "Supplier Type"
        # self.fields['supplier_type'].label = "Supplier Type"
    #     labels = {
    #         'shrinkage_width' : "Shrinkage width %",
    #         'wastage': "Wastage %"
    #     }

    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.fields['fabric_application_model'].empty_label = "--SELECT--"
    #     self.fields['fabric_application_model'].label = "Fabric Application"
    #     self.fields['fabric_application_model'].required = True
    #     self.fields['mill_type'].initial = "--SELECT--"
    #     self.fields['mill_origin'].initial = "--SELECT--"
    #     self.fields['unit'].empty_label = "--SELECT--"
    #     self.fields['mill_name'].empty_label = "--SELECT--"



class FabricBudgetForm(forms.ModelForm):
    
    class Meta:
        model = fabric_models.ConsolidatedFabricBudgets
        fields = '__all__'
        exclude = ('cmptw_item',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['supplier_type'].empty_label = "--SELECT--"
        self.fields['base_fabric'].empty_label = "--SELECT--"
        self.fields['base_fabric'].label = "Fabric"
        self.fields['converted_unit'].empty_label = "--SELECT--"
        self.fields['booking_quantity'].widget.attrs['readonly'] = True
        self.fields['supplier_type'].label = "Supplier Type"
        self.fields['cost_per_unit'].label = "Cost Per Unit"
        self.fields['converted_unit'].label = "Converted Unit"
        self.fields['booking_quantity'].label = "Booking Quantity"