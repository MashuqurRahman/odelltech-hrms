from django import forms
from merchant_app.models import accessory_models, accessory_unit_models,choices
from django.forms import modelformset_factory,formset_factory
from django.core.exceptions import ValidationError
class GlobalAccessoryForm(forms.ModelForm):
    # unit_category=forms.ChoiceField(choices =choices.unit_categary)
    class Meta:
        model = accessory_models.Accesories
        fields = ('name','reference','unit_type')
        exclude =('created_date','description')
    
    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.fields['unit_type'].empty_label = "--SELECT--"
    #     self.fields['description'].required = False
class GlobalAccessoryCreateForm(forms.ModelForm):
    unit_category=forms.ChoiceField(choices =choices.unit_categary)
    class Meta:
        model = accessory_models.Accesories
        fields = ('name','reference','category','types',)
        exclude =('created_date','description')
    
    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.fields['unit_type'].empty_label = "--SELECT--"
    #     self.fields['description'].required = False

class AccessoryMaterialForm(forms.ModelForm):
    
    class Meta:
        model = accessory_models.AccesoriesMaterials
        fields = '__all__'
        
        labels = {
            'wastage': 'Wastage %',
            'accesory' : 'Accessories',
            'material_description':'Description'
        }
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style', 'total_uses')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['accesory'].empty_label = "--SELECT--"
        self.fields['unit'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"  
        self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.none()

        if 'accesory' in self.data:
            
            try:
                accessory_id = self.data.get('accesory')
                accessory = accessory_models.Accesories.objects.get(id = int(accessory_id))
                self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type__id = accessory.unit_type.id)
            
            except (ValueError, TypeError):
                pass
        
        elif self.instance.pk:
                self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.all()


class GlobalAccessoryUnitForm(forms.ModelForm):
    from_unit = forms.ModelChoiceField(queryset=accessory_unit_models.GlobalUnits.objects.all(),required = False)
    to_unit = forms.ModelChoiceField(queryset=accessory_unit_models.GlobalUnits.objects.all(),required = False)
    class Meta:
        model = accessory_unit_models.AccessoryUnitConversions
        
        fields = ('co_efficient_multiply_factor',)
        exclude = ('type',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['from_unit'].empty_label = "--SELECT--"
        self.fields['to_unit'].empty_label = "--SELECT--"  
        self.fields['from_unit'].required = False
        self.fields['to_unit'].required = False


GlobalAccessoryUnitConversionsFormset = formset_factory(GlobalAccessoryUnitForm)



class AccessoryMaterialBudgetForm(forms.ModelForm):
    
    class Meta:
        model = accessory_models.ConsolidatedAccessoryBudgets
        fields = '__all__'
        exclude = ('cmptw_item',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['base_accessory'].disabled = True
        self.fields['booking_quantity'].widget.attrs['readonly'] = True
class AccessoryBudgetForm(forms.ModelForm):
    
    class Meta:
        model = accessory_models.ConsolidatedAccessoryBudgets
        fields = '__all__'
        exclude = ('cmptw_item',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['supplier_type'].empty_label = "--SELECT--"
        self.fields['supplier_type'].label = "Supplier Type"
        self.fields['base_accessory'].empty_label = "--SELECT--"
        self.fields['base_accessory'].label = "Accessory"
        self.fields['converted_unit'].empty_label = "--SELECT--"
        self.fields['converted_unit'].label = "Converted Unit"
        self.fields['cost_per_unit'].label = "Cost Per Unit"
        self.fields['booking_quantity'].label = "Booking Quantity"
        # self.fields['converted_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.none()
                # Make converted_unit and booking_quantity readonly
        # self.fields['converted_unit'].widget.attrs['readonly'] = True
        self.fields['booking_quantity'].widget.attrs['readonly'] = True


class MergeAccessoryFilter(forms.Form):
    type=forms.ModelChoiceField(queryset=accessory_models.Accesories.objects.all(),required=False,empty_label="--SELECT--")