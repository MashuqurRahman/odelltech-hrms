from django import forms
from sample_app.models import sample_models, fabric_samples_models, accessory_samples_models, wash_sample_models, print_sample_models, embroidery_sample_models,sample_size_quantity_models

class SampleDepartmentAssignmentForm(forms.ModelForm):
    
    class Meta:
        model = sample_models.Samples        
        fields = ('sample_assigned_to',)
 
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)        
        self.fields['sample_assigned_to'].required = True
        self.fields['sample_assigned_to'].empty_label = "--SELECT--"

class DateInput(forms.DateInput):
    input_type = 'date'




class SamplePlanningCreateForm(forms.ModelForm):    

    class Meta:
        model = sample_models.Samples
        fields = ('sample_section','planned_pattern_date','planned_sewing_date','planned_wash_date','planned_print_date','planned_embroidery_date','planned_submission_date',)
        exclude=('style','sample_quantity','req_submission_date', 'actual_submission_date', 'last_date_of_buyer_comment','sample_category','special_notes_merchant',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sample_section'].empty_label = "--SELECT--"
        self.fields['sample_section'].required = True
        self.fields['sample_section'].label = "Sample Section"
        self.fields['planned_pattern_date'].label = "Planned Pattern Date"
        self.fields['planned_submission_date'].label = "Planned Submission Date"
        self.fields['planned_sewing_date'].label = "Planned Sewing Date"
        self.fields['planned_wash_date'].label = "Planned Wash Date"
        self.fields['planned_print_date'].label = "Planned Print Date"
        self.fields['planned_embroidery_date'].label = "Planned Embroidery Date"


class SampleProductionCreateForm(forms.ModelForm):    

    class Meta:
        model = sample_models.Samples
        fields = ('sample_status_sample_end','sample_end_actual_submission_date','actual_pattern_date','actual_sewing_date','actual_wash_date','actual_print_date','actual_embroidery_date','actual_cutting_date','pattern_difficultie','sewing_difficultie','wash_difficultie','print_difficultie','embroidery_difficultie','cutting_difficultie','test_sample','actual_finishing_date','finishing_difficultie','actual_packing_date','packing_difficultie','other_difficultie','test_difficultie',)
        exclude=('style','sample_quantity','req_submission_date','last_date_of_buyer_comment','sample_category','special_notes_merchant','merchant_team','actual_submission_date')
        widgets = {
            'sample_end_actual_submission_date': forms.TextInput(attrs={'class': 'form-control'}),
            'actual_pattern_date': forms.TextInput(attrs={'class': 'form-control'}),
            'actual_sewing_date': forms.TextInput(attrs={'class': 'form-control'}),
            'actual_wash_date': forms.TextInput(attrs={'class': 'form-control'}),
            'actual_print_date': forms.TextInput(attrs={'class': 'form-control'}),
            'actual_embroidery_date': forms.TextInput(attrs={'class': 'form-control'}),
            'actual_cutting_date': forms.TextInput(attrs={'class': 'form-control','type':'date'}),
            'actual_finishing_date': forms.TextInput(attrs={'class': 'form-control','type':'date'}),
            'actual_packing_date': forms.TextInput(attrs={'class': 'form-control','type':'date'}),
            'pattern_difficultie':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),
            'sewing_difficultie':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),
            'wash_difficultie':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),
            'print_difficultie':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),
            'embroidery_difficultie':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),
            'cutting_difficultie':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),
            'finishing_difficultie':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),
            'packing_difficultie':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),
            'other_difficultie':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),
            'test_difficultie':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),

    
        }
    def __init__(self, *args, **kwargs):
        super(SampleProductionCreateForm, self).__init__(*args, **kwargs)
        self.fields['sample_status_sample_end'].label = "Current Status"
        self.fields['sample_status_sample_end'].required = True
        self.fields['sample_end_actual_submission_date'].label = "Actual Submission Date"
        self.fields['sample_end_actual_submission_date'].required = True
        self.fields['actual_pattern_date'].label = "Actual Pattern Date"
        self.fields['actual_sewing_date'].label = "Actual Sewing Date"
        self.fields['actual_wash_date'].label = "Actual Wash Date"
        self.fields['actual_print_date'].label = "Actual Print Date"
        self.fields['actual_embroidery_date'].label = "Actual Embroidery Date"
        # self.fields['planned_submission_date'].label = "Planned Submission Date"
        # self.fields['planned_sewing_date'].label = "Planned Sewing Date"
        # self.fields['planned_wash_date'].label = "Planned Wash Date"
        # self.fields['planned_print_date'].label = "Planned Print Date"
        # self.fields['planned_embroidery_date'].label = "Planned Embroidery Date"
class SampleSubmissonCreateForm(forms.ModelForm):    

    class Meta:
        model = sample_models.Samples
        fields = ('sample_deliver_employee','sample_submission_date','delivery_to',)
        exclude=('style','sample_quantity','req_submission_date','last_date_of_buyer_comment','sample_category','special_notes_merchant',)
        widgets = {

            'delivery_to':forms.Textarea(attrs={'rows':1, 'cols':15,'class': 'form-control'}),
          
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sample_deliver_employee'].label = "Sample Deliver To"
        self.fields['delivery_to'].label = "Delivery To (Buyer/Agent)"
        self.fields['sample_deliver_employee'].empty_label = "--SELECT--"
        self.fields['sample_deliver_employee'].required = True
        self.fields['sample_submission_date'].label = "Submission Date"
        self.fields['sample_submission_date'].required = True

class SampleSizeCreateForm(forms.ModelForm):    

    class Meta:
        model = sample_size_quantity_models.SampleSizes
        fields=('submission_quantity',)
        exclude=('sample','color','size','quantity',)
        widgets = {
            'submission_quantity': forms.NumberInput(attrs={'class': 'form-control','min': '1'}),
        }
    # def __init__(self, *args, **kwargs):
    #     # Capture the instance to access its `quantity` value
    #     super(SampleSizeCreateForm, self).__init__(*args, **kwargs)
    #     if self.instance and self.instance.quantity:
    #         # Dynamically set the max value to the instance's quantity
    #         self.fields['submission_quantity'].widget.attrs['max'] = self.instance.quantity
class SampleSubmissonSpecialCommentCreateForm(forms.ModelForm):    
    class Meta:
        model = sample_models.Samples
        fields = ('smooth_production_remarks','better_workmanship_remarks','increasing_output_remarks','iron_section_remarks','finishing_section_remarks')
        exclude=('style','sample_quantity','req_submission_date','last_date_of_buyer_comment','sample_category','special_notes_merchant',)
        widgets = {
            'smooth_production_remarks': forms.TextInput(attrs={
                'data-row': '1',
                'data-column': '1',
                'class': 'form-control'
            }),
            'better_workmanship_remarks': forms.TextInput(attrs={
                'data-row': '1',
                'data-column': '1',
                'class': 'form-control'
            }),
            'increasing_output_remarks': forms.TextInput(attrs={
                'data-row': '1',
                'data-column': '1',
                'class': 'form-control'
            }),
            'iron_section_remarks': forms.TextInput(attrs={
                'data-row': '1',
                'data-column': '1',
                'class': 'form-control'
            }),
            'finishing_section_remarks': forms.TextInput(attrs={
                'data-row': '1',
                'data-column': '1',
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['smooth_production_remarks'].label = "Smooth Production"
        self.fields['better_workmanship_remarks'].label = "Better Workmanship"
        self.fields['increasing_output_remarks'].label = "Increasing Output"
        self.fields['iron_section_remarks'].label = "Iron Section"
        self.fields['finishing_section_remarks'].label = "Finishing Section"








CHOICES =( 
    ("", "--SELECT--"),
    ("yes", "YES"), 
    ("no", "NO"), 
) 
class TrimCardreceivingForm(forms.Form): 
    trim_card_receiving = forms.ChoiceField(choices = CHOICES,required=False) 
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['trim_card_receiving'].label = "Trim Card Receiving"


class SuperUserFabricReceivingFabricForm(forms.ModelForm):
    material_receive_date_sample_fabric=forms.DateField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'type': 'date',})
    )
    class Meta:
        model = sample_models.SampleCombinedMaterialDetails
        fields=('remarks',)
        widgets = {
            # 'material_receive_date_sample_fabric': forms.DateInput(attrs={'type': 'date','class': 'form-control'}),
            'remarks': forms.TextInput(attrs={'class': 'form-control'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['material_receive_date_sample_fabric'].required = False
class SuperUserReceivingAccessoryForm(forms.ModelForm):
    accessory_remarks = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 1,
            'class': 'form-control'
        }),
        required=False,
        initial="N/A"
    )
    class Meta:
        model = sample_models.SampleCombinedMaterialDetails
        fields=('material_receive_date_sample',)
        widgets = {
            'material_receive_date_sample': forms.DateInput(attrs={'type': 'date','class': 'form-control'}),
            # 'remarks': forms.TextInput(attrs={}),
        }

class SuperUserMaterialReceivingFabricForm(forms.ModelForm):

    class Meta:
        model = fabric_samples_models.FabricSamples
        fields=('deliverable_quantity_merchant','material_receive_date_sample','remarks')
        widgets = {
            'material_receive_date_sample': forms.DateInput(attrs={'type': 'date','class': 'form-control'}),
            'deliverable_quantity_merchant': forms.NumberInput(attrs={'class': 'form-control','min': '0'}),
            'remarks': forms.TextInput(attrs={'class': 'form-control'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deliverable_quantity_merchant'].required = True

    # def clean_deliverable_quantity_merchant(self):
    #     value = self.cleaned_data.get('deliverable_quantity_merchant')
    #     if value is None:
    #         raise forms.ValidationError("Deliverable quantity must be at least 1.")
    #     if value < 1:
    #         raise forms.ValidationError("Deliverable quantity must be at least 1.")
    #     return value
class SuperUserMaterialReceivingAccessoryForm(forms.ModelForm):

    class Meta:
        model = accessory_samples_models.AccessorySamples
        fields=('accessory_deliverable_quantity_merchant','material_receive_date_sample','remarks')
        widgets = {
            'material_receive_date_sample': forms.DateInput(attrs={'type': 'date','class': 'form-control'}),
            'accessory_deliverable_quantity_merchant': forms.NumberInput(attrs={'class': 'form-control','min': '0'}),
            'remarks': forms.TextInput(attrs={'class': 'form-control'}),

        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['accessory_deliverable_quantity_merchant'].required = True


class SampleActivityForm(forms.ModelForm):
    sample_activity_start_date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    sample_activity_end_date=forms.DateField(widget=DateInput(attrs={'type':'date'}))
    
    class Meta:
        model = sample_models.Samples
        fields = ('sample_activity_start_date', 'sample_activity_end_date')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sample_activity_start_date'].required = True
        self.fields['sample_activity_end_date'].required = True

class FabricSampleForm(forms.ModelForm):
    
    class Meta:
        model = fabric_samples_models.FabricSamples
        fields = ( 'unit_sample', 'received_quantity_sample', 'quality_used')
        exclude=('receiving_status',)
        labels = {
            'unit_sample' : "",
            'received_quantity_sample' : '',
            'quality_used' : ''
        }
    
    def __init__(self, *args, **kwargs):
        super(FabricSampleForm, self).__init__(*args, **kwargs)
        self.fields['unit_sample'].empty_label = "--SELECT--"
        self.fields['quality_used'].required = False
        self.fields['received_quantity_sample'].required = False
        self.fields['quality_used'].initial = 'Actual'
        self.fields['unit_sample'].required = False
        self.fields['quality_used'].widget.attrs['value'] = 'Actual'
        
        self.fields['quality_used'].widget.attrs.update({
            'rows': '1',  # Set the number of rows
            'cols': '1',  # Set the number of columns
        })
class FabricSampleReceivingStatusForm(forms.ModelForm):
    
    class Meta:
        model = fabric_samples_models.FabricSamples
        fields = ('receiving_status',)
        exclude=( 'unit_sample', 'received_quantity_sample', 'quality_used',)
        labels = {
            'receiving_status': ''
        }
    
    def __init__(self, *args, **kwargs):
        super(FabricSampleReceivingStatusForm, self).__init__(*args, **kwargs)
        self.fields['receiving_status'].empty_label = "--SELECT--"
        self.fields['receiving_status'].required = False

class AccessorySampleForm(forms.ModelForm):
    
    class Meta:
        model = accessory_samples_models.AccessorySamples
        fields = ( 'accessory_unit_sample', 'accessory_required_quantity_sample', 'accessory_quality_used')
        excilde=('accessory_receiving_status',)
        labels = {
            'accessory_unit_sample' : "",
            'accessory_required_quantity_sample' : '',
            'accessory_quality_used' : ''
        }
    
    def __init__(self, *args, **kwargs):
        super(AccessorySampleForm, self).__init__(*args, **kwargs)
        self.fields['accessory_unit_sample'].empty_label = "--SELECT--"
        self.fields['accessory_quality_used'].required = False
        self.fields['accessory_quality_used'].initial = 'Actual'
        self.fields['accessory_required_quantity_sample'].required = False
        self.fields['accessory_unit_sample'].required = False
        self.fields['accessory_quality_used'].widget.attrs['value'] = 'Actual'
        
        self.fields['accessory_quality_used'].widget.attrs.update({
            'rows': '1',  # Set the number of rows
            'cols': '1',  # Set the number of columns
        })
class AccessorySampleReceivingStatusForm(forms.ModelForm):
    
    class Meta:
        model = accessory_samples_models.AccessorySamples
        fields = ('accessory_receiving_status', )
        excilde=('accessory_unit_sample', 'accessory_required_quantity_sample', 'accessory_quality_used')
        labels = {
            'accessory_receiving_status': '',
        }
    
    def __init__(self, *args, **kwargs):
        super(AccessorySampleReceivingStatusForm, self).__init__(*args, **kwargs)
        self.fields['accessory_receiving_status'].empty_label = "--SELECT--"
        self.fields['accessory_receiving_status'].required = False
     





class SpecialCommentCreateForm(forms.ModelForm):

    class Meta:
        model = sample_models.Samples
        fields = ('smooth_production_remarks','better_workmanship_remarks', 'increasing_output_remarks', 'iron_section_remarks', 'finishing_section_remarks')
        
        widgets = {
            'smooth_production_remarks': forms.TextInput(attrs={
                'data-row': '1',
                'data-column': '1'
            }),
            'better_workmanship_remarks': forms.TextInput(attrs={
                'data-row': '1',
                'data-column': '1'
            }),
            'increasing_output_remarks': forms.TextInput(attrs={
                'data-row': '1',
                'data-column': '1'
            }),
            'iron_section_remarks': forms.TextInput(attrs={
                'data-row': '1',
                'data-column': '1'
            }),
            'finishing_section_remarks': forms.TextInput(attrs={
                'data-row': '1',
                'data-column': '1'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super(SpecialCommentCreateForm, self).__init__(*args, **kwargs)
        self.fields['smooth_production_remarks'].required = True
        self.fields['better_workmanship_remarks'].required = True
        self.fields['increasing_output_remarks'].required = True
        self.fields['iron_section_remarks'].required = True
        self.fields['finishing_section_remarks'].required = True