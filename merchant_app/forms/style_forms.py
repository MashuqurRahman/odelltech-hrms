from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from ..models import registered_department_models,merchant_team_models,style_models,merchant_team_user_models,fabric_models,accessory_models,accessory_unit_models,wash_models,supplier_models,embroidery_models,print_models,cm_models,commercial_and_other_models,material_test_models
from ..models import choices
class DateInput(forms.DateInput):
    input_type = 'date'



class DecimalPointForm(forms.Form):
    DECIMAL_CHOICES = [(i, f"{i} Decimal Place{'s' if i > 1 else ''}") for i in range(11)]
    
    decimal_places = forms.ChoiceField(
        choices=DECIMAL_CHOICES,
        widget=forms.Select(attrs={'id': 'decimal-dropdown'}),  # Add ID for JavaScript
        initial=4  # Default to 2 decimal places
    )
class StyleCreateForm(forms.ModelForm):
    ex_factory = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    inquiry_recevie_date=forms.DateField(widget=DateInput(attrs={'type':'date'}))
    
    class Meta:
        model = style_models.Styles
        fields = ('style_number', 'style_description', 'buyer', 'agent', 'season', 'ex_factory', 'factory', 'brand','remarks', 'consumption', 'minimarker', 'techpack', 'team','department', 'production_factory', 'approx_quantity','inquiry_recevie_date','buyer_target_price','original_sample_recevied_status','moq', 'spec_sheet', 'folding_method','mode_of_price','destination','sub_contract_factroy','sketch','mode_of_order')

        widgets = {
          'remarks': forms.Textarea(attrs={'rows':1}),
          'sketch': forms.ClearableFileInput(attrs={'id': 'imageInput', 'accept': 'image/*',}),
        }
        
        labels = {
                'is_user_lock' : 'User Lock',
                'inquiry_recevie_date':'Inquiry Received Date',
                'buyer_target_price':'Buyer Target Price',
                'moq':'MOQ',
                'original_sample_recevied_status':"Original Sample Received Status",
                'techpack':'',
                'consumption':'',
                'minimarker':'',
                'spec_sheet':'',
                'sketch':'',
            }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['team'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['factory'].empty_label = "--SELECT--"
        self.fields['mode_of_order'].empty_label = "--SELECT--"
        
        self.fields['style_number'].required = True
        self.fields['department'].required = False
        self.fields['team'].required = True
        self.fields['style_description'].required = True
        self.fields['buyer'].required = True
        self.fields['season'].required = False
        self.fields['agent'].required = False
        self.fields['factory'].required = False
        self.fields['ex_factory'].required = False
        self.fields['factory'].label = "Beneficiary Factory"             
        self.fields['inquiry_recevie_date'].label = "Inquiry Receive Date"             
        # self.fields['department'].queryset = registered_department_models.MerchantDepartments.objects.all()
        self.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.all()
        
        # if 'department' in self.data:
            
        #     try:
        #         department_id = int(self.data.get('department'))  
        #         self.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(department__id=department_id).order_by('-id')
            
        #     except (ValueError, TypeError):
        #         pass
        
        # elif self.instance.pk:
        #     self.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.all()

class StyleCopyForm(forms.Form):
    inquiry_receive_date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    season = forms.CharField()
    style = forms.CharField()

class FabricMaterialCostingForm(forms.ModelForm):
    fabric_category = forms.ModelChoiceField(queryset=fabric_models.FabricCategories.objects.all(),required=False)
    reference = forms.CharField(max_length=200, required=False)
    composition = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 1, 'placeholder': ''}), required=False )
    cost_per_unit = forms.FloatField(required=False)
    total_usages = forms.CharField(max_length=100,widget=forms.TextInput(attrs={'readonly': 'readonly'}))
    total_cost = forms.CharField(max_length=100,widget=forms.TextInput(attrs={'readonly': 'readonly'}), required=False)
    
    
    class Meta:
        model = fabric_models.FabricMaterials
        fields=('fabric_type','fabric_application_model','mill_name','mill_type','mill_origin','consumption','unit','wastage')
        
    def __init__(self, *args, **kwargs):
         
        super().__init__(*args, **kwargs)
        
        self.fields['fabric_type'].required = False
        self.fields['fabric_application_model'].required = False
        self.fields['mill_name'].required = False
        self.fields['mill_type'].required = False
        self.fields['mill_origin'].required = False
        self.fields['consumption'].required = False
        self.fields['unit'].required = False
        self.fields['wastage'].required = False
        self.fields['fabric_category'].empty_label = "--SELECT--"
        self.fields['fabric_application_model'].empty_label = "--SELECT--"
        self.fields['unit'].empty_label = "--SELECT--"
        self.fields['mill_name'].empty_label = "--SELECT--"
        self.fields['mill_name'].queryset = supplier_models.Suppliers.objects.filter(supplier_type='fabrics')|supplier_models.Suppliers.objects.filter(supplier_type='all')
        
      
        
        
class AccessoryMaterialCostingForm(forms.ModelForm):
   
    cost_per_unit = forms.FloatField(required=False)
    total_usages = forms.CharField(max_length=100,widget=forms.TextInput(attrs={'readonly': 'readonly'}),required=False)
    total_cost = forms.CharField(max_length=100,widget=forms.TextInput(attrs={'readonly': 'readonly'}),required=False)
    
    
    class Meta:
        model = accessory_models.AccesoriesMaterials
        fields=('accesory','material_description','supplier','supplier_type','supplier_origin','consumption','unit','wastage')
        
    def __init__(self, *args, **kwargs):
         
        super().__init__(*args, **kwargs)
        
        self.fields['accesory'].required = False
        self.fields['accesory'].empty_label = "--SELECT--"
        self.fields['material_description'].required = False
        self.fields['supplier'].required = False
        self.fields['supplier_type'].required = False
        self.fields['supplier_origin'].required = False
        self.fields['consumption'].required = False
        self.fields['unit'].required = False
        self.fields['wastage'].required = False
        self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.none()
        self.fields['unit'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['supplier'].queryset = supplier_models.Suppliers.objects.filter(supplier_type='accessories')|supplier_models.Suppliers.objects.filter(supplier_type='all')
        
        
        
        if  self.data:
           
            self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.all()
             

class AccessoryMaterialCostingUpdateForm(forms.ModelForm):
   
    cost_per_unit = forms.FloatField()
    total_usages = forms.CharField(max_length=100,widget=forms.TextInput(attrs={'readonly': 'readonly'}),required=False)
    total_cost = forms.CharField(max_length=100,widget=forms.TextInput(attrs={'readonly': 'readonly'}),required=False)
    
    
    class Meta:
        model = accessory_models.AccesoriesMaterials
        fields=('accesory','material_description','supplier','supplier_type','supplier_origin','consumption','unit','wastage')
        
    def __init__(self, *args, **kwargs):
         
        super().__init__(*args, **kwargs)
        
        # self.fields['accesory'].required = False
        self.fields['accesory'].empty_label = "--SELECT--"
        # self.fields['material_description'].required = False
        # self.fields['supplier'].required = False
        # self.fields['supplier_type'].required = False
        # self.fields['supplier_origin'].required = False
        # self.fields['consumption'].required = False
        # self.fields['unit'].required = False
        # self.fields['wastage'].required = False
        # self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.none()
        self.fields['unit'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['supplier'].queryset = supplier_models.Suppliers.objects.filter(supplier_type='accessories')|supplier_models.Suppliers.objects.filter(supplier_type='all')
        
        
        if  self.data:
           
            self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.all()




class WashMaterialCostingForm(forms.ModelForm):
    supplier = forms.ModelChoiceField(queryset=(supplier_models.Suppliers.objects.filter(supplier_type='wash')|supplier_models.Suppliers.objects.filter(supplier_type='all')),required=False)
    plant_type = forms.ChoiceField(choices=choices.washing_plant_type,required=False)
    plant_origin = forms.ChoiceField(choices=choices.washing_plant_origin,required=False)
    process_details = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 1, 'placeholder': ''}), required=False )
    supportive_documents = forms.FileField( required=False ) 
    
    class Meta:
        model = wash_models.WashingCosts
        fields = ('process_cost','d_crinkle','whisker','destroy','sand_blasting','pp_spray','tagging','other','over_dye',)

class EmbroideryMaterialCostingForm(forms.ModelForm):
    cost_per_unit = forms.FloatField(required=False)
    process_details = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 1, 'placeholder': ''}), required=False )
    
    class Meta:
        model = embroidery_models.Embroideries
        fields = "__all__"
        exclude=('style',)
        
    def __init__(self, *args, **kwargs):
        # self.fields['name'].required = False
        super().__init__(*args, **kwargs)
        self.fields['name'].required = False
        
        
class PrintMaterialCostingForm(forms.ModelForm):
    cost_per_unit = forms.FloatField(required=False)
    process_details = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 1, 'placeholder': ''}), required=False )
    
    class Meta:
        model = print_models.Prints
        fields = "__all__"
        exclude=('style',)
        
    def __init__(self, *args, **kwargs):
        

        super().__init__(*args, **kwargs)
        self.fields['name'].required = False
        
class MaterialTestCostForm(forms.ModelForm):
   
    
    class Meta:
        model = material_test_models.MaterialTestCosts
        fields = "__all__"
        exclude=('style',)
        
        widgets = {
          
            'fabric_test_description': forms.Textarea(attrs={ 'rows': 1}),
            'trim_test_description': forms.Textarea(attrs={ 'rows': 1}),
            'thread_test_description': forms.Textarea(attrs={ 'rows': 1}),
            'wash_test_description': forms.Textarea(attrs={ 'rows': 1}),
            'embroidery_test_description': forms.Textarea(attrs={'rows': 1}),
            'print_test_description': forms.Textarea(attrs={ 'rows': 1}),
            
        }
        
    def __init__(self, *args, **kwargs):
        

        super().__init__(*args, **kwargs)


        
class CMCostForm(forms.ModelForm):
       
    
    class Meta:
        model = cm_models.CMCosts
        fields = "__all__"
        exclude=('style',)
        
        
    def __init__(self, *args, **kwargs):
        

        super().__init__(*args, **kwargs)
        
class CommercialCostForm(forms.ModelForm):
       
    
    class Meta:
        model = commercial_and_other_models.CommercialAndOtherCostings
        fields = "__all__"
        exclude=('style',)
        widgets = {
          
            'remarks': forms.Textarea(attrs={ 'rows': 1}),
            
            
        }
        
        
    def __init__(self, *args, **kwargs):
        

        super().__init__(*args, **kwargs)
 