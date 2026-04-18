from django import forms
from ..models import accessory_unit_models,accessory_models

class AccessoryUnitConversionCreateForm(forms.ModelForm):
    
    class Meta:
        model = accessory_unit_models.AccessoryUnitConversions
        fields ='__all__'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['type'].empty_label = "--SELECT--"
        self.fields['from_unit'].empty_label = "--SELECT--"
        self.fields['to_unit'].empty_label = "--SELECT--"
        self.fields['from_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.none()
        self.fields['to_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.none()

        if 'type' in self.data:
            
            try:
                type_id = int(self.data.get('type'))   
                self.fields['from_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type_id = type_id)
                self.fields['to_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type_id = type_id)
                
            except (ValueError, TypeError):
                pass
        
        elif self.instance.pk:
            self.fields['from_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.all()
            self.fields['to_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.all()

class AccessoryBaseUnitUpdateForm(forms.ModelForm):
    class Meta:
        model = accessory_unit_models.AccessoryUnitTypes
        fields =('base_unit',)

class AccessoryNameUpdateForm(forms.ModelForm):
    class Meta:
        model = accessory_models.Accesories
        fields =('name','category','types',)

class AccessoryUnitConversionUpdateForm(forms.ModelForm):
    
    class Meta:
        model = accessory_unit_models.AccessoryUnitConversions
        fields = ('from_unit','to_unit','co_efficient_multiply_factor')



class AccessoryUnitConversionCreateForm(forms.Form):
    
    from_unit = forms.ModelChoiceField(queryset=accessory_unit_models.GlobalUnits.objects.all())
    to_unit = forms.ModelChoiceField(queryset=accessory_unit_models.GlobalUnits.objects.all())
    co_efficient_multiply_factor = forms.FloatField()
