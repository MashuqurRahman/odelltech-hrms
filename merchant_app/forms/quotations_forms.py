from django import forms
from merchant_app.models import proforma_invoice_models, lot_number_models,finance_companies_models,style_models,quotations_models,supplier_models,terms_condition_models
from django.forms import modelformset_factory,formset_factory
from django.core.exceptions import ValidationError

costing_adjustment_approval_status = (
    
)
# widget=forms.Textarea(attrs={'rows': 3, 'cols': 15})
class DateInput(forms.DateInput):
    input_type = 'date'

    
class QuotationCreateForm(forms.ModelForm): 
    style = forms.ModelMultipleChoiceField(queryset=style_models.Styles.objects.all()) 
    buyer_address = forms.CharField(widget=forms.Textarea(attrs={'rows': 1, 'cols': 11}))


    class Meta:
        model = quotations_models.Quotations        
        # fields = ('style',)
        exclude = ('mother_organization','sister_organization','branch','team','quotation_number','created_by')
        widgets = {'submission_date': forms.DateInput(attrs={'type': 'date'}),
                   'validity':forms.DateInput(attrs={'type': 'date','format': '%d-%m-%Y'}),
                   
                   
                   }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['style'].empty_label = "--SELECT--"

class QuotationFabricUpdateForm(forms.ModelForm):
    class Meta:
        model = quotations_models.QuotationFabrics
        exclude = ('style', 'mother_organization','sister_organization','branch','created_by_employee','create_by_user','updated_by_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department')



class QuotationFabricCreateForm(forms.ModelForm):
    class Meta:
        model = quotations_models.QuotationFabrics
        exclude = ('style', 'mother_organization','sister_organization','branch','created_by_employee','create_by_user','updated_by_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fabric'].empty_label = "--SELECT--"
        self.fields['mill_name'].empty_label = "--SELECT--"
        self.fields['unit'].empty_label = "--SELECT--"

class QuotationAccessoryUpdateForm(forms.ModelForm):
    class Meta:
        model = quotations_models.QuotationAccesories
        exclude = ('style', 'mother_organization','sister_organization','branch','created_by_employee','create_by_user','updated_by_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department')

class QuotationAccessoryCreateForm(forms.ModelForm):
    class Meta:
        model = quotations_models.QuotationAccesories
        exclude = ('style', 'mother_organization','accessory_material','sister_organization','branch','created_by_employee','create_by_user','updated_by_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department')
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['accesory'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['unit'].empty_label = "--SELECT--"
        
class QuotationWashUpdateForm(forms.ModelForm):
    name= forms.ModelChoiceField(supplier_models.Suppliers.objects.filter(supplier_type='wash'))

    class Meta:
        model = quotations_models.QuotationWashings
        exclude = ('style', 'mother_organization','sister_organization','branch','created_by_employee','create_by_user','updated_by_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department')
        widgets = {
            'process_details': forms.TextInput(attrs={'row':1, 'col':1}),
            # Add more fields and widgets as needed
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')
        self.fields['name'].empty_label = '--SELECT--'

class QuotationWashCreateForm(forms.ModelForm):
    name= forms.ModelChoiceField(supplier_models.Suppliers.objects.filter(supplier_type='wash'))

    class Meta:
        model = quotations_models.QuotationWashings
        exclude = ('style', 'mother_organization','sister_organization','branch','created_by_employee','create_by_user','updated_by_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department',)
        widgets = {
            'process_details': forms.TextInput(attrs={'row':1, 'col':1}),
            # Add more fields and widgets as needed
        }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        
        self.fields['name'].empty_label = '--SELECT--'
           


class QuotationCreatePrintCostForm(forms.ModelForm):
    
    class Meta:
        model = quotations_models.QuotationPrints
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style',)
        widgets = {
            'process_details': forms.TextInput(attrs={'row':1, 'col':1}),
            # Add more fields and widgets as needed
        }


class QuotationCreateCMCostForm(forms.ModelForm):
    
    class Meta:
        model = quotations_models.QuotationCM
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style', 'total_cost_per_gmts')
        
        labels = {
                'efficiency' : 'Efficiency (%)',
                'machine_cost_per_minute': 'Machine cost per minute ($)',
                'target_production_per_minute': 'Target Production per Minute ($)'                
            }
        
class QuotationCreateCommercialAndOtherCostForm(forms.ModelForm):
    
    class Meta:
        model = quotations_models.QuotationCommercialAndOther
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style')

        widgets = {
          'remarks': forms.Textarea(attrs={'rows':'row_number'}),
        }
    
    def __init__(self, *args, **kwargs):
        super(QuotationCreateCommercialAndOtherCostForm, self).__init__(*args, **kwargs)
        self.fields['remarks'].required = False

class QuotationEmbroideryUpdateForm(forms.ModelForm):
    class Meta:
        model = quotations_models.QuotationEmbroideries
        exclude = ('style', 'mother_organization','sister_organization','branch','created_by_employee','create_by_user','updated_bye_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department')
        
        # def __init__(self, *args, **kwargs):
        #     super().__init__(*args, **kwargs)
        #     self.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')

class QuotationEmbroideryCreateForm(forms.ModelForm):
    class Meta:
        model = quotations_models.QuotationEmbroideries
        exclude = ('style', 'mother_organization','sister_organization','branch','created_by_employee','create_by_user','updated_bye_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department')
        










class QuotationCommercialAndOtherUpdateForm(forms.ModelForm):
    class Meta:
        model = quotations_models.QuotationCommercialAndOther
        exclude = ('style', 'mother_organization','sister_organization','branch','created_by_employee','create_by_user','updated_bye_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department',)
        
        # def __init__(self, *args, **kwargs):
        #     super().__init__(*args, **kwargs)
        #     self.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')

class QuotationMaterialTestUpdateForm(forms.ModelForm):
    class Meta:
        model = quotations_models.QuotationMaterialTests
        exclude = ('style', 'mother_organization','sister_organization','branch','created_by_employee','create_by_user','updated_bye_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department','total_cost_per_gmts')
        
        # def __init__(self, *args, **kwargs):
        #     super().__init__(*args, **kwargs)
        #     self.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')

class QuotationCMUpdateForm(forms.ModelForm):
    class Meta:
        model = quotations_models.QuotationCM
        exclude = ('style', 'mother_organization','sister_organization','branch','created_by_employee','create_by_user','updated_bye_employee','updated_by_user','entry_provider_user','entry_provider_user','employee','department','total_cost_per_gmts')
        
        # def __init__(self, *args, **kwargs):
        #     super().__init__(*args, **kwargs)
        #     self.fields['name'].queyset = supplier_models.Suppliers.objects.filter(supplier_type='wash')




class QuotationSubmissionForm(forms.Form):

    
    quotation_adjustment_submit_status = forms.BooleanField(widget=forms.HiddenInput(), initial='Pending')



class QuotationAdjutmentApprovalForm(forms.Form):

    
    quotation_adjustment_approval_status = forms.ChoiceField(choices=costing_adjustment_approval_status)
    quotation_approval_rejection_comment = forms.CharField(widget=forms.Textarea(attrs={'rows': 1, 'cols': 11}), required=False)

    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.fields['quotation_adjustment_approval_status '].empty_label= '--SELECT--'

    # def clean(self):
    #     cleaned_data = super().clean()
    #     quotation_adjustment_approval_status= cleaned_data.get('quotation_adjustment_approval_status')
    #     quotation_approval_rejection_comment = cleaned_data.get('quotation_approval_rejection_comment')

    #     # Check the condition and raise a ValidationError if not met
    #     if quotation_adjustment_approval_status == 'Rejected' and not quotation_approval_rejection_comment:
    #         raise ValidationError("Comment is must at the time of rejection")

    #     return cleaned_data




class QuotationTermsConditionsCreateForm(forms.ModelForm):
    
    class Meta:
        model = terms_condition_models.QuotationTermsConditions
        fields = '__all__'
        exclude = ('quotation',)
        widgets = {
            # 'condition': forms.TextInput(attrs={'row':2, 'col':1}),
            # Add more fields and widgets as needed
        }

        
    
class QuotationStyleUpdateForm(forms.ModelForm):
    ex_factory = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    inquiry_recevie_date=forms.DateField(widget=DateInput(attrs={'type':'date'}))

    class Meta:
        model = quotations_models.QuotationStyles
        fields = ('style_number','mode_of_price',"style_description",'season','brand','buyer','ex_factory','inquiry_recevie_date','buyer_target_price','factory','remarks','agent','approx_quantity','moq')

    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.fields['unit_merchant'].empty_label = "--SELECT--"
    #     self.fields['required_quantity_merchant'].required = True
    #     self.fields['unit_merchant'].required = True
    #     self.fields['unit_merchant'].queryset = fabric_unit_models.FabricUnits.objects.all()


