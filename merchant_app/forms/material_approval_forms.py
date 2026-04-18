from merchant_app.models import material_approvals_models, style_models, fabric_models, accessory_models
from django import forms
from django.forms import formset_factory

class DateInput(forms.DateInput):
    input_type = 'date'

class StyleFilterForm(forms.Form):
    style = forms.ModelChoiceField(queryset=style_models.Styles.objects.all())
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['style'].empty_label = "--SELECT--"

class FabricMaterialApprovalForm(forms.ModelForm):
    
    class Meta:
        model = material_approvals_models.FabricOrderCheckLists
        fields = ('style', 'item')
        
        labels = {
            'item' : 'Fabric Item'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['style'].empty_label = "--SELECT--"
        self.fields['item'].empty_label = "--SELECT--"        
        self.fields['style'].queryset = style_models.Styles.objects.all()
        self.fields['item'].queryset = fabric_models.FabricMaterials.objects.none()

        if 'style' in self.data:
            
            try:
                style_id = self.data.get('style')
                self.fields['item'].queryset = fabric_models.FabricMaterials.objects.filter(style__id = int(style_id), fabric_order_check_lists_fabric_materials__isnull=True)
            
            except (ValueError, TypeError):
                pass
        
        elif self.instance.pk:
            self.fields['item'].queryset = fabric_models.FabricMaterials.objects.all()

class FabricMaterialApprovalMultipleForm(forms.ModelForm):
    buyer_feedback_date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    tentative_feedback_date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    
    class Meta:
        model = material_approvals_models.FabricOrderCheckLists
        fields = ('color', 'development_status', 'buyer_status', 'buyer_feedback', 'buyer_feedback_date', 'tentative_feedback_date')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['development_status'].empty_label = "--SELECT--"
        self.fields['buyer_status'].empty_label = "--SELECT--"
        self.fields['color'].required = True
        self.fields['development_status'].required = True
        self.fields['buyer_status'].required = True
        self.fields['buyer_feedback'].required = False
        self.fields['buyer_feedback_date'].required = False
        self.fields['tentative_feedback_date'].required = True

FabricMaterialApprovalFormSet = formset_factory(FabricMaterialApprovalMultipleForm)

class AccessoryMaterialApprovalForm(forms.ModelForm):
    
    class Meta:
        model = material_approvals_models.AccessoryOrderCheckLists
        fields = ('style', 'item')
        
        labels = {
            'item' : 'Accessory Item'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['style'].empty_label = "--SELECT--"
        self.fields['item'].empty_label = "--SELECT--"        
        self.fields['style'].queryset = style_models.Styles.objects.all()
        self.fields['item'].queryset = accessory_models.AccesoriesMaterials.objects.none()

        if 'style' in self.data:
            
            try:
                style_id = self.data.get('style')
                self.fields['item'].queryset = accessory_models.AccesoriesMaterials.objects.filter(style__id = int(style_id), accessory_order_check_lists_accessory_materials__isnull=True)
            
            except (ValueError, TypeError):
                pass
        
        elif self.instance.pk:
            self.fields['item'].queryset = accessory_models.AccesoriesMaterials.objects.all()

class AccessoryMaterialApprovalMultipleForm(forms.ModelForm):
    buyer_feedback_date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    tentative_feedback_date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    
    class Meta:
        model = material_approvals_models.AccessoryOrderCheckLists
        fields = ('color', 'development_status', 'buyer_status', 'buyer_feedback', 'buyer_feedback_date', 'tentative_feedback_date')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['development_status'].empty_label = "--SELECT--"
        self.fields['buyer_status'].empty_label = "--SELECT--"
        self.fields['color'].required = True
        self.fields['development_status'].required = True
        self.fields['buyer_status'].required = True
        self.fields['buyer_feedback'].required = True
        self.fields['buyer_feedback_date'].required = True
        self.fields['tentative_feedback_date'].required = True

AccessoryMaterialApprovalFormSet = formset_factory(AccessoryMaterialApprovalMultipleForm)