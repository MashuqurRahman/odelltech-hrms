from django import forms
from merchant_app.models import fabric_unit_models, accessory_unit_models

class FabricUnitForm(forms.ModelForm):
    
    class Meta:
        model = fabric_unit_models.FabricUnits
        fields = ('name', 'is_base_unit')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].required = True
        self.fields['is_base_unit'].required = False

class FabricUnitConversionForm(forms.ModelForm):

    class Meta:
        model = fabric_unit_models.FabricUnitConversion
        fields = ('from_unit', 'to_unit', 'measurement')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['measurement'].required = True
        self.fields['to_unit'].required = True
        self.fields['from_unit'].required = True
        self.fields['to_unit'].empty_label = "--SELECT--"
        self.fields['from_unit'].empty_label = "--SELECT--"

class AccessoryUnitTypeForm(forms.ModelForm):

    class Meta:
        model = accessory_unit_models.AccessoryUnitTypes
        fields = ('type', 'base_unit')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['type'].required = True
        self.fields['base_unit'].required = False
        self.fields['base_unit'].empty_label = "--SELECT--"

class AccessoryUnitForm(forms.ModelForm):

    class Meta:
        model = accessory_unit_models.AccessoryUnits
        fields = ('type', 'name')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['type'].required = True
        self.fields['name'].required = True
        self.fields['type'].empty_label = "--SELECT--"



class GlobalUnitForm(forms.ModelForm):
    class Meta:
        model = accessory_unit_models.GlobalUnits
        
        fields = '__all__'
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        # self.fields['from_unit'].empty_label = "--SELECT--"
        # self.fields['to_unit'].empty_label = "--SELECT--"  
        # self.fields['from_unit'].required = False
        # self.fields['to_unit'].required = False




class GlobalUnitConversionForm(forms.ModelForm):
    class Meta:
        model = accessory_unit_models.GlobalConversion
        
        fields = '__all__'
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['from_unit'].empty_label = "--SELECT--"
        self.fields['to_unit'].empty_label = "--SELECT--"  
        

class UnitConversionForm(forms.Form):
    unit_type=forms.ModelChoiceField(queryset=accessory_unit_models.AccessoryUnitTypes.objects.all())    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['unit_type'].empty_label = "--SELECT--"



    


class UnitConversionCreateForm(forms.ModelForm):
    class Meta:
        model = accessory_unit_models.AccessoryUnitConversions
        fields =('from_unit','to_unit','co_efficient_multiply_factor')
        exculde= ('type',)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['from_unit'].empty_label = "--SELECT--"
        self.fields['to_unit'].empty_label = "--SELECT--"
        # self.fields['from_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.none()
        # self.fields['to_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.none()

      