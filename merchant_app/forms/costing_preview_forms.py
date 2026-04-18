from django import forms
from merchant_app.models import fabric_unit_models, fabric_models, accessory_unit_models, accessory_models, wash_models, embroidery_models, print_models, material_test_models, cm_models, commercial_and_other_models, style_models

class FabricMaterialCostFormDevelopment(forms.ModelForm):
    costing_unit = forms.ModelChoiceField(queryset=fabric_unit_models.FabricUnits.objects.all())
    
    class Meta:
        model = fabric_models.FabricsCostings
        fields = ('cost_per_unit','fabric',)
        
        labels = {
            'cost_per_unit' : "",
            'costing_unit' : ""
        }
        
        widgets = {'fabric': forms.HiddenInput()}
    
    def __init__(self, *args, **kwargs):
        super(FabricMaterialCostFormDevelopment, self).__init__(*args, **kwargs)
        self.fields['cost_per_unit'].required = False
        self.fields['costing_unit'].empty_label = "--SELECT--"
        self.fields['costing_unit'].required = False

class AccesoriesForm(forms.ModelForm):
    costing_unit = forms.ModelChoiceField(queryset=accessory_unit_models.AccessoryUnits.objects.all())

    class Meta:
        model = accessory_models.AccessoryCostings
        fields = ('cost_per_unit','accessory',)

        labels = {
            'cost_per_unit' : "",
            'costing_unit' : ""
        }

        widgets = {'accessory': forms.HiddenInput()}

    def __init__(self, *args, queryset=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cost_per_unit'].required = False
        self.fields['costing_unit'].empty_label = "--SELECT--"
        self.fields['costing_unit'].required = False
        
        if queryset:
            self.fields['costing_unit'].queryset = queryset

class SuperUserCreateWashingCostForm(forms.ModelForm):
    
    class Meta:
        model = wash_models.WashingCosts
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style', 'total_cost', 'washing')
        
        labels = {
                'd_crinkle' : '3D crinkle',
                'process_cost': 'Wet process cost'
            }
        
        widgets = {
          'process_details': forms.Textarea(attrs={'rows':'row_number'}),
        }

class SuperUserCreateEmbroideryCostForm(forms.ModelForm):
    
    class Meta:
        model = embroidery_models.EmbroideryCosts
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style', 'embroidery')

class SuperUserCreatePrintCostForm(forms.ModelForm):
    
    class Meta:
        model = print_models.PrintCosts
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style', 'print_object')

class SuperUserCreateMaterialTestCostForm(forms.ModelForm):

    class Meta:
        model = material_test_models.MaterialTestCosts
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style', 'total_cost_per_gmts')
        labels = {
                'trim_test_description' : 'Accessories',
                'trim_test_cost': 'Accessories test cost'
            }
        widgets = {
          'fabric_test_description': forms.Textarea(attrs={'rows':'row_number'}),
          'wash_test_description': forms.Textarea(attrs={'rows':'row_number'}),
          'thread_test_description': forms.Textarea(attrs={'rows':'row_number'}),
          'trim_test_description': forms.Textarea(attrs={'rows':'row_number'}),
          'embroidery_test_description': forms.Textarea(attrs={'rows':'row_number'}),
          'print_test_description': forms.Textarea(attrs={'rows':'row_number'}),
          
        }
class SuperUserCreateCMCostForm(forms.ModelForm):
    
    class Meta:
        model = cm_models.CMCosts
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style', 'total_cost_per_gmts')
        
        labels = {
                'efficiency' : 'Efficiency (%)',
                'machine_cost_per_minute': 'Machine cost per minute ($)',
                'target_production_per_minute': 'Target Production per Minute ($)'                
            }
        
class SuperUserCreateCommercialAndOtherCostForm(forms.ModelForm):
    
    class Meta:
        model = commercial_and_other_models.CommercialAndOtherCostings
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style')

        widgets = {
          'remarks': forms.Textarea(attrs={'rows':'row_number'}),
        }
    
    def __init__(self, *args, **kwargs):
        super(SuperUserCreateCommercialAndOtherCostForm, self).__init__(*args, **kwargs)
        self.fields['remarks'].required = False

class UserCostNotSubmissionForm(forms.Form):
    is_cost_submit_status=forms.CharField(widget=forms.HiddenInput(attrs={'value': 'Not Submit'}))

    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)
        self.fields['is_cost_submit_status'].label = False
        self.fields['is_cost_submit_status'].required = False

class UserCostSubmissionForm(forms.Form):
    is_cost_submit_status=forms.CharField(widget=forms.HiddenInput(attrs={'value': 'Pending'}))
    
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)
        self.fields['is_cost_submit_status'].label = False
        self.fields['is_cost_submit_status'].required = True

approval_is_cost_submit_status = (
    ('','--SELECT--'),
    ('Not Submit', 'Submit Again'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
)

class UserCostApprovalStatusForm(forms.Form):
    approval_is_cost_submit_status=forms.ChoiceField(choices=approval_is_cost_submit_status,initial='--SELECT--')
    
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)
        self.fields['approval_is_cost_submit_status'].required = False
        self.fields['approval_is_cost_submit_status'].label = False

class StyleCostingCommentForm(forms.ModelForm):
    
    class Meta:
        model = style_models.Styles
        fields = ('costing_rejection_comment',)
        labels = {
            'costing_rejection_comment' : "Remarks"
        }
    
    def __init__(self, *args, **kwargs):
        super(StyleCostingCommentForm, self).__init__(*args, **kwargs)
        self.fields['costing_rejection_comment'].required = False