from django import forms
from sample_app.models import sample_models, sample_size_quantity_models, fabric_samples_models, accessory_samples_models, wash_sample_models,print_sample_models, embroidery_sample_models
from django.forms import formset_factory
from merchant_app.models import style_models, fabric_unit_models, accessory_unit_models, accessory_models, wash_models, print_models, embroidery_models,supplier_models
from .. models import fabric_models
import math
class DateInput(forms.DateInput):
    input_type = 'date'

class SampleCreateForm(forms.ModelForm):    
    req_submission_date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    actual_submission_date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    # last_date_of_buyer_comment = forms.DateField(widget=DateInput(attrs={'type':'date'}))

    class Meta:
        model = sample_models.Samples
        fields = ('style','sample_quantity','req_submission_date', 'actual_submission_date', 'last_date_of_buyer_comment','sample_category','special_notes_merchant')
        widgets = {
            'special_notes_merchant': forms.Textarea(attrs={'rows':1, 'cols':1}),
            
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['style'].empty_label = "--SELECT--"
        self.fields['sample_category'].empty_label = "--SELECT--"
        self.fields['special_notes_merchant'].label = "Instruction To Sample Section"
        self.fields['sample_quantity'].label = "Sample Quantity"
        self.fields['req_submission_date'].label = "Expected Receiving Date"
        self.fields['actual_submission_date'].label = "Buyer Submission Date"
        self.fields['last_date_of_buyer_comment'].label = "Last Date Of Buyer Comment"
        self.fields['sample_category'].label = "Sample Category"
        self.fields['special_notes_merchant'].label = "Special Notes Merchant"
        
        # self.fields['last_date_of_buyer_comment'].required = False


class SampleSizeScaleCreateForm(forms.ModelForm):
    
    class Meta:
        model = sample_size_quantity_models.SampleSizes
        fields = ('color', 'size', 'quantity')
        widgets = {
            'quantity': forms.NumberInput(attrs={'min': '1'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control'})
        self.fields['color'].required = True
        self.fields['size'].required = True
        self.fields['quantity'].required = True

SampleSizeScaleFormset = formset_factory(SampleSizeScaleCreateForm)

class StyleSpecSheetFoldingMethodForm(forms.ModelForm):

    class Meta:
        model = style_models.Styles
        fields = ('spec_sheet','folding_method', 'techpack')
        labels = {
            'spec_sheet': 'Spec Sheet',
            'folding_method': 'Folding Method',
            'techpack': 'Techpack',
        }
        widgets = {
            'techpack': forms.ClearableFileInput(),
        }

class SampleBuyerFeedbackForm(forms.ModelForm):    
    extention_date = forms.DateField(widget=DateInput(attrs={'type':'date','class': 'form-control'}))
    courier_date = forms.DateField(widget=DateInput(attrs={'type':'date','class': 'form-control'}))
    update_techack = forms.BooleanField(label='Update Techack')

    class Meta:
        model = sample_models.Samples
        fields = ('extention_date','courier_date','courier_details', 'buyer_status', 'buyer_comment','buyer_approved_qty','buyer_rejected_qty','remarks','supportive_documents','reprogram_reason',)
        exclude=('style','sample_quantity','req_submission_date', 'actual_submission_date', 'last_date_of_buyer_comment','sample_category','special_notes_merchant','sample_status',)
        widgets = {
            'buyer_comment': forms.Textarea(attrs={'rows':1, 'cols':2,'class': 'form-control'}),
            'buyer_status': forms.Select(attrs={'class': 'form-control'}),
            'courier_details': forms.Textarea(attrs={'rows':1, 'cols':2,'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'rows':1, 'cols':2,'class': 'form-control'}),
            'reprogram_reason':  forms.Select(attrs={'class': 'form-control'}),
            'buyer_approved_qty': forms.NumberInput(attrs={'min': '0','class': 'form-control'}),
            'buyer_rejected_qty': forms.NumberInput(attrs={'min': '0','class': 'form-control'}),
            'extention_date': forms.DateInput(attrs={'class': 'form-control'}),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['buyer_status'].empty_label = "--SELECT--"
        self.fields['extention_date'].required = False
        self.fields['reprogram_reason'].required = True
        self.fields['update_techack'].required = False
        self.fields['extention_date'].label = "Extension Date"
        self.fields['courier_details'].label = "Courier Details"
        self.fields['courier_date'].label = "Courier Date"
        self.fields['buyer_status'].label = "Buyer Status"
        self.fields['reprogram_reason'].label = "Reprogram Reason"
        self.fields['reprogram_reason'].empty_label = "--SELECT--"
        self.fields['buyer_comment'].label = "Buyer Comment"
        self.fields['buyer_approved_qty'].label = "Buyer Approved Qty"
        self.fields['buyer_rejected_qty'].label = "Buyer Rejected Qty"
        self.fields['supportive_documents'].label = "Supportive Documents"
        self.fields['courier_details'].required = False
        self.fields['courier_date'].required = True
        self.fields['buyer_status'].required = True
        self.fields['buyer_comment'].required =True
        self.fields['buyer_approved_qty'].required =True
        self.fields['buyer_rejected_qty'].required =False


class FabricSampleForm(forms.ModelForm):

    class Meta:
        model = fabric_samples_models.FabricSamples
        fields = ('deliverable_quantity_merchant', 'unit_merchant')
        widgets = {
            'deliverable_quantity_merchant': forms.NumberInput(attrs={'min': '0','step': '0.01',}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['unit_merchant'].empty_label = "--SELECT--"
        self.fields['deliverable_quantity_merchant'].required = True
        self.fields['unit_merchant'].required = True
        self.fields['unit_merchant'].queryset = fabric_unit_models.FabricUnits.objects.all()

class AccessorySampleForm(forms.ModelForm):

    class Meta:
        model = accessory_samples_models.AccessorySamples
        fields = ('accessory_deliverable_quantity_merchant', 'accessory_unit_merchant')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['accessory_unit_merchant'].empty_label = "--SELECT--"
        self.fields['accessory_unit_merchant'].queryset = accessory_unit_models.AccessoryUnits.objects.all()
        self.fields['accessory_unit_merchant'].required = True
        self.fields['accessory_deliverable_quantity_merchant'].required = True

material_quality=(
    ('original','Original'),
    ('available','Available')
)
class FabricSampleForm(forms.ModelForm):
    edd = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=True)
    # required_qty =  forms.FloatField()
    deliverable_qty =  forms.FloatField(required=True)

    material_quality = forms.ChoiceField(choices=material_quality)
    fabric_composition=forms.CharField(widget=forms.Textarea(attrs={'rows': 2, 'cols': 60,'class':'form-control',}),)
    # fabric_category=forms.CharField(widget=forms.Textarea(attrs={'rows': 2, 'cols': 50,'class':'form-control',}),)
    fabric_category = forms.ModelChoiceField(queryset=fabric_models.FabricCategories.objects.all(),required = False)
    class Meta:
        model = fabric_models.FabricMaterials
        fields = ('id','fabric_application_model')
        widgets = {

            'deliverable_qty': forms.NumberInput(attrs={'min': '0','step': '0.01',}),
       
        }
    def __init__(self, *args, **kwargs):
        super(FabricSampleForm, self).__init__(*args, **kwargs)
        self.fields['fabric_category'].empty_label = "--SELECT--"
        self.fields['edd'].required = True
    #     # Set fields to readonly
    #     # self.fields['fabric_application'].widget.attrs['readonly'] = True
    #     self.fields['fabric'].widget.attrs['readonly'] = True
    #     self.fields['wastage'].widget.attrs['readonly'] = True
    #     self.fields['consumption'].widget.attrs['readonly'] = True
    #     # self.fields['fabric_application'].widget.attrs['disabled'] = 'disabled'
    #     self.fields['fabric'].widget.attrs['disabled'] = 'disabled'


        if self.instance and self.instance.pk:
            # self.fields['required_qty'].initial = self.instance.total_uses
            self.fields['deliverable_qty'].initial = math.ceil(self.instance.total_uses)
            self.fields['fabric_composition'].initial = self.instance.fabric.composition
            self.fields['fabric_category'].initial = self.instance.fabric.fabric_category
    #         self.fields['required_qty'].widget.attrs['readonly'] = True
            # self.fields['required_qty'].widget.attrs['disabled'] = 'disabled'

class AccessorySampleForm(forms.ModelForm):
    edd = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=True)
    # required_qty =  forms.FloatField()
    deliverable_qty =  forms.FloatField(required=True)
    material_quality =  forms.ChoiceField(choices=material_quality)
    class Meta:
        model =  accessory_models.AccesoriesMaterials
        fields = ('id','material_description',)
        widgets = {
            'material_description': forms.TextInput(attrs={'class': 'form-control'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    #     # Set fields to readonly
    #     # self.fields['fabric_application'].widget.attrs['readonly'] = True
    #     self.fields['fabric'].widget.attrs['readonly'] = True
    #     self.fields['wastage'].widget.attrs['readonly'] = True
    #     self.fields['consumption'].widget.attrs['readonly'] = True
    #     # self.fields['fabric_application'].widget.attrs['disabled'] = 'disabled'
    #     self.fields['fabric'].widget.attrs['disabled'] = 'disabled'


        if self.instance and self.instance.pk:
            # self.fields['required_qty'].initial = self.instance.total_uses
            self.fields['deliverable_qty'].initial = math.ceil(self.instance.total_uses)
    #         self.fields['required_qty'].widget.attrs['readonly'] = True
            # self.fields['required_qty'].widget.attrs['disabled'] = 'disabled'

class WashSampleForm(forms.ModelForm):
    wash_material_adjustment = forms.ChoiceField(choices=(('no','NO'),('yes','YES')),)
    name =forms.ModelChoiceField(supplier_models.Suppliers.objects.filter(supplier_type='wash')|supplier_models.Suppliers.objects.filter(supplier_type='all'))
    class Meta:
        model = wash_models.Washings
        fields = ('process_details','supportive_documents','name',)
        widgets = {
            'process_details': forms.Textarea(attrs={'rows':1, 'cols':2}),
            
        }
    def clean(self):
        cleaned_data = super().clean()
        name = cleaned_data.get("name")
        process_details = cleaned_data.get("process_details")

        # If name is not None and process_details is empty, raise a validation error
        if name and not process_details:
            self.add_error('process_details', 'This field is required if name is provided.')

        return cleaned_data
    def __init__(self, *args, **kwargs):
        super(WashSampleForm, self).__init__(*args, **kwargs)
    #     # Set fields to readonly
        self.fields['process_details'].required = False
        self.fields['supportive_documents'].required = False
        self.fields['name'].required = False
        self.fields['name'].label= "Plant Name"
        self.fields['process_details'].label= "Process Details"
        self.fields['supportive_documents'].label= "Supportive Documents"
        self.fields['wash_material_adjustment'].label= "Material Adjustment"
        self.fields['wash_material_adjustment'].required = False
        # self.fields['plant_type'].required = False
        # self.fields['plant_origin'].required = False

class EmbroiderySampleForm(forms.ModelForm):
    material_adjustment = forms.ChoiceField(choices=(('no','NO'),('yes','YES')))
    class Meta:
        model = embroidery_models.Embroideries
        fields = ('name','process_details','supportive_documents',)
        widgets = {
            'process_details': forms.Textarea(attrs={'rows':1, 'cols':1}),
            
        }

    def __init__(self, *args, **kwargs):
        super(EmbroiderySampleForm, self).__init__(*args, **kwargs)
    #     # Set fields to readonly
    #     # self.fields['fabric_application'].widget.attrs['readonly'] = True
        self.fields['name'].required = False
        self.fields['process_details'].required = False
        self.fields['supportive_documents'].required = False
        self.fields['name'].label= "Name"
        self.fields['process_details'].label= "Process Details"
        self.fields['supportive_documents'].label= "Supportive Documents"
        self.fields['material_adjustment'].label= "Material Adjustment"



    

class PrintSampleForm(forms.ModelForm):
    material_adjustment = forms.ChoiceField(choices=(('no','NO'),('yes','YES')))
    class Meta:
        model = print_models.Prints
        fields = ('name','process_details','supportive_documents',)
        widgets = {
            'process_details': forms.Textarea(attrs={'rows':1, 'cols':1}),
            
        }
    def __init__(self, *args, **kwargs):
        super(PrintSampleForm, self).__init__(*args, **kwargs)
    #     # Set fields to readonly
    #     # self.fields['fabric_application'].widget.attrs['readonly'] = True
        self.fields['name'].required = False
        self.fields['process_details'].required = False
        self.fields['supportive_documents'].required = False
        self.fields['name'].label= "Name"
        self.fields['process_details'].label= "Process Details"
        self.fields['supportive_documents'].label= "Supportive Documents"
        self.fields['material_adjustment'].label= "Material Adjustment"


class SampleFabricCombinedDelivery(forms.Form):
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 1, 'cols': 1}), required=True)
    edd = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=True,label='EDD')

class SampleAccessoryCombinedDelivery(forms.Form):
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 1, 'cols': 11}), required=True)
    edd = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=True,label='EDD')


class SizeScaleCreateForm(forms.ModelForm):
    class Meta:
        model = sample_size_quantity_models.SampleSizes
        fields=('color', 'size', 'quantity',)
        widgets = {
            'quantity': forms.NumberInput(attrs={'min': '1'}),
        }
        
class SampleFabricItemForm(forms.ModelForm):
    material_adjustment_fabric_item = forms.ChoiceField(choices=(('no','NO'),('yes','YES')))
    class Meta:
        model = fabric_samples_models.FabricSamples
        fields =('fabric_application','deliverable_quantity_merchant','unit_merchant','quality_used','edd','consumption','wastage','fabric_category','fabric_composition',) 

        widgets = {
            'quality_used': forms.Textarea(attrs={'rows':1, 'cols':1}),
            'fabric_composition': forms.Textarea(attrs={'rows':1, 'cols':1}),
            'edd': DateInput(attrs={'type':'date'}),
            'consumption': forms.NumberInput(attrs={'min': '0.01'}),
            'wastage': forms.NumberInput(attrs={'min': '0.00'}),
            'deliverable_quantity_merchant': forms.NumberInput(attrs={'min': '0.01'}),
        }
   
    def __init__(self, *args, **kwargs):
        super(SampleFabricItemForm, self).__init__(*args, **kwargs)

        # self.fields['fabric'].empty_label = "--SELECT--"
        self.fields['unit_merchant'].required = True
        self.fields['deliverable_quantity_merchant'].required = True
        self.fields['quality_used'].required = True
        self.fields['wastage'].label = "Wastage (%)"
        self.fields['fabric_application'].label = "Fabric Application"
        self.fields['unit_merchant'].label = "Unit Merchant"
        self.fields['deliverable_quantity_merchant'].label = "Deliverable Quantity Merchant"
        self.fields['quality_used'].label = "Quality Used"
        self.fields['edd'].label = "EDD"
        self.fields['edd'].required = True
        self.fields['material_adjustment_fabric_item'].label = "Material Adjustment Fabric Item"
    
class SampleAccessoryItemForm(forms.ModelForm):
    material_adjustment_accessory_item = forms.ChoiceField(choices=(('no','NO'),('yes','YES')))

    class Meta:
        model = accessory_samples_models.AccessorySamples
        exclude = ('accessory_required_quantity_sample','accessory_unit_sample','sample')
        widgets = {
            'accessory_quality_used': forms.Textarea(attrs={'rows':1, 'cols':1}),
            'edd': DateInput(attrs={'type':'date'}),
            'consumption': forms.NumberInput(attrs={'min': '0.01'}),
            'accessory_deliverable_quantity_merchant': forms.NumberInput(attrs={'min': '0.01'}),
            'wastage': forms.NumberInput(attrs={'min': '0.00'}),

        }
    def __init__(self, *args, **kwargs):
        super(SampleAccessoryItemForm, self).__init__(*args, **kwargs)
        self.fields['wastage'].label = "Wastage (%)"

        self.fields['accessory_description'].label = "Accessory Description"
        self.fields['accessory_unit_merchant'].label = "Accessory Unit Merchant"
        self.fields['accessory_deliverable_quantity_merchant'].label = "Accessory Deliverable Quantity Merchant"
        self.fields['accessory_deliverable_quantity_merchant'].required = True
        self.fields['accessory_quality_used'].label = "Accessory Quality Used"
        self.fields['accessory_quality_used'].required = True
        self.fields['edd'].label = "EDD"
        self.fields['material_adjustment_accessory_item'].label = "Material Adjustment Accessory Item"




class WashDetailSampleForm(forms.ModelForm):
    name =forms.ModelChoiceField(supplier_models.Suppliers.objects.filter(supplier_type='wash')|supplier_models.Suppliers.objects.filter(supplier_type='all'))
    material_adjustment_wash_item = forms.ChoiceField(choices=(('no','NO'),('yes','YES')))
    class Meta:
        model = wash_sample_models.WashSamples
        exclude = ('sample','updated_by_user','create_by_user','name',)
        widgets = {
            'process_details': forms.Textarea(attrs={'rows':1, 'cols':2}),
            
        }  
        labels = {
            'plant_type': 'Plant Type',
            'plant_origin': 'Plant Origin',
            'process_details': 'Process Details',
            'supportive_documents': 'Supportive Documents',
        }
    def __init__(self, *args, **kwargs):
        super(WashDetailSampleForm, self).__init__(*args, **kwargs)
        self.fields['material_adjustment_wash_item'].label = "Material Adjustment Wash Item"

class PrintDetailSampleForm(forms.ModelForm):
    material_adjustment_print_item = forms.ChoiceField(choices=(('no','NO'),('yes','YES')))
    class Meta:
        model = print_sample_models.PrintSamples
        exclude = ('sample','updated_by_user','create_by_user')
        widgets = {
            'process_details': forms.Textarea(attrs={'rows':1, 'cols':2}),
            
        }  
        labels = {
            'process_details': 'Process Details',
            'supportive_documents': 'Supportive Documents',
        }

    def __init__(self, *args, **kwargs):
        super(PrintDetailSampleForm, self).__init__(*args, **kwargs)
        self.fields['material_adjustment_print_item'].label = "Material Adjustment Print Item"
class EmbroideryDetailSampleForm(forms.ModelForm):
    material_adjustment = forms.ChoiceField(choices=(('no','NO'),('yes','YES')))
    class Meta:
        model = embroidery_sample_models.EmbroiderySamples
        exclude = ('sample','updated_by_user','create_by_user')
        widgets = {
            'process_details': forms.Textarea(attrs={'rows':1, 'cols':2}),
        }
        labels = {
            'process_details': 'Process Details',
            'supportive_documents': 'Supportive Documents',
            'material_adjustment': 'Material Adjustment',
        }
    def __init__(self, *args, **kwargs):
        super(EmbroideryDetailSampleForm, self).__init__(*args, **kwargs)
        self.fields['material_adjustment'].label = "Material Adjustment"