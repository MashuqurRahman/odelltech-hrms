from django import forms
from merchant_app.models import purchase_order_models, finance_companies_models, style_models, merchant_team_user_models, merchant_team_models, fabric_models, fabric_unit_models, accessory_models, accessory_unit_models,supplier_models,commercial_and_other_models,choices, budget_models, choices,wash_models,material_test_models,buyer_info_models, lot_number_models
from django.forms import ModelForm, Textarea
from django.forms import formset_factory
from django.core.validators import MinValueValidator, MaxValueValidator


approval_is_cost_submit_status = (
    ('','--SELECT--'),
    ('not_submit', 'Submit Again'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
    ('change_with_tracking', ' Change With Tracking'),
)
approval_budget_is_cost_submit_status = (
    ('','--SELECT--'),
    ('not_submit', 'Submit Again'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
)

#validator class for Positive Numnber

class PositiveFloatField(forms.FloatField):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.validators.append(MinValueValidator(0))



class EBudgetCreateForm(forms.Form):
    purchase_order=forms.ModelMultipleChoiceField(queryset=purchase_order_models.PurchaseOrders.objects.all())    
    finance_company = forms.ModelChoiceField(queryset= finance_companies_models.FinanceCompanies.objects.all(), label="Beneficiary Company") 
    mode_of_price = forms.ChoiceField(choices=choices.budget_mode_of_price_choices, label="Mode of Price")
    mode_of_order =  forms.ChoiceField(choices=choices.budget_mode_of_order_choices, label='Mode of Order')
    name=forms.CharField()
    buyer_name = forms.ModelChoiceField(queryset=buyer_info_models.Buyers.objects.all())
    buyer_email = forms.EmailField()
    buyer_contact_no = forms.CharField(max_length=150)
    agent=forms.ModelChoiceField(queryset=buyer_info_models.BuyerAgents.objects.all(),required=False)
    contact_information = forms.CharField(
        label="Buyer Contact Info",
        widget=forms.Textarea(attrs={
            'rows': 1,  
            'cols': 1,  # Set the number of columns to 1
              # Optional placeholder
        })
    )
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)

        if self.user.is_superuser == True:
            
            queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved')

        elif self.user.marchant_user_type == 'merchant_mother_admin':
            queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', mother_organization__id = self.user.mother_organization.id)

        elif self.user.marchant_user_type == 'merchant_sister_admin':
            queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', sister_organization__id = self.user.sister_organization.id)

        else:
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = self.user).values_list('team', flat= True)
            queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', team__id__in=list(teams))

        super().__init__(*args, **kwargs)
        self.fields['style']=forms.ModelMultipleChoiceField(queryset = queryset)
        self.fields['purchase_order'].queryset = purchase_order_models.PurchaseOrders.objects.none()
        self.fields['finance_company'].empty_label = "--SELECT--"
        self.fields['buyer_name'].empty_label = "--SELECT--"
        self.fields['finance_company'].label = "Beneficiary Company"
        self.fields['buyer_name'].label = "Buyer Name"
        self.fields['buyer_email'].label = "Buyer Email"
        self.fields['buyer_contact_no'].label = "Buyer Contact No"
        self.fields['purchase_order'].label = "Purchase Order"

        
        
        if 'style' in self.data:

            try:
                style_id = (self.data.getlist('style'))
                self.fields['purchase_order'].queryset = purchase_order_models.PurchaseOrders.objects.filter(style__id__in=list(style_id))          
            
            except (ValueError, TypeError):
                print("The value is invalid")
class EBudgetPOCreateForm(forms.Form):
    purchase_order=forms.ModelMultipleChoiceField(queryset=purchase_order_models.PurchaseOrders.objects.all())    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)

        if self.user.is_superuser == True:
            
            queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved')

        elif self.user.marchant_user_type == 'merchant_mother_admin':
            queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', mother_organization__id = self.user.mother_organization.id)

        elif self.user.marchant_user_type == 'merchant_sister_admin':
            queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', sister_organization__id = self.user.sister_organization.id)

        else:
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = self.user).values_list('team', flat= True)
            queryset =style_models.Styles.objects.filter(is_cost_submit_status='Approved', team__id__in=list(teams))

        super().__init__(*args, **kwargs)
        self.fields['style']=forms.ModelMultipleChoiceField(queryset = queryset)
        self.fields['purchase_order'].queryset = purchase_order_models.PurchaseOrders.objects.none()
        self.fields['purchase_order'].label = "Purchase Order"
        
        
        if 'style' in self.data:

            try:
                style_id = (self.data.getlist('style'))
                self.fields['purchase_order'].queryset = purchase_order_models.PurchaseOrders.objects.filter(style__id__in=list(style_id))          
            
            except (ValueError, TypeError):
                print("The value is invalid")

class TeamInputForm(forms.Form):
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)

        if self.user.is_superuser == True:
            queryset = merchant_team_models.MerchantTeams.objects.all()

        elif self.user.marchant_user_type == 'merchant_mother_admin':
            queryset = merchant_team_models.MerchantTeams.objects.filter(mother_organization__id = self.user.mother_organization.id)

        elif self.user.marchant_user_type == 'merchant_sister_admin':
            queryset =merchant_team_models.MerchantTeams.objects.filter(sister_organization__id = self.user.sister_organization.id)

        else:
            teams = list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = self.user).values_list('team', flat= True))
            queryset = merchant_team_models.MerchantTeams.objects.filter(id__in=list(teams))

        super().__init__(*args, **kwargs)
        self.fields['team']=forms.ModelChoiceField(queryset = queryset) 
        self.fields['team'].empty_label = "--SELECT--"

        if self.user.is_superuser == True:
            self.fields['team'].required = False




class BudgetUpdateForm(forms.ModelForm):
    class Meta:
        model = budget_models.BudgetNames
        fields = ('name','mode_of_price','finance_company','team','mode_of_order','buyer_name','buyer_email','buyer_contact_no','contact_information','agent')
        exclude = ('management_budget_submit_status', 'budget_submit_status',)

        labels = {
            'finance_company' : "Beneficiary Company",
            'mode_of_price': "Mode of Price",
            'mode_of_order': "Mode of Order",
            'buyer_name': "Buyer Name",
            'buyer_email': "Buyer Email",
            'buyer_contact_no': "Buyer Contact No",
            'contact_information': "Contact Information",
        }
        widgets = {
            'contact_information': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
        }
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)

        if self.user.is_superuser == True:
            queryset = merchant_team_models.MerchantTeams.objects.all()

        elif self.user.marchant_user_type == 'merchant_mother_admin':
            queryset = merchant_team_models.MerchantTeams.objects.filter(mother_organization__id = self.user.mother_organization.id)

        elif self.user.marchant_user_type == 'merchant_sister_admin':
            queryset =merchant_team_models.MerchantTeams.objects.filter(sister_organization__id = self.user.sister_organization.id)

        else:
            teams = list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = self.user).values_list('team', flat= True))
            queryset = merchant_team_models.MerchantTeams.objects.filter(id__in=list(teams))

        super().__init__(*args, **kwargs)
        self.fields['team']=forms.ModelChoiceField(queryset = queryset) 
        self.fields['team'].empty_label = "--SELECT--"

        if self.user.is_superuser == True:
            self.fields['team'].required = False
class SupperUserBudgetUpdateForm(forms.ModelForm):
    class Meta:
        model = budget_models.BudgetNames
        fields = ('name','mode_of_price','finance_company','team','mode_of_order','buyer_name','buyer_email','buyer_contact_no','contact_information','fnb_active','buyer_name_old','agent',)
        exclude = ('management_budget_submit_status', 'budget_submit_status',)

        labels = {
            'finance_company' : "Beneficiary Company",
            'mode_of_price': "Mode of Price",
            'mode_of_order': "Mode of Order",
            'buyer_name': "Buyer Name",
            'buyer_email': "Buyer Email",
            'buyer_contact_no': "Buyer Contact No",
            'contact_information': "Contact Information",
            'fnb_active': "FnB Active",
        }
        widgets = {
            'contact_information': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
        }
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)

        if self.user.is_superuser == True:
            queryset = merchant_team_models.MerchantTeams.objects.all()

        elif self.user.marchant_user_type == 'merchant_mother_admin':
            queryset = merchant_team_models.MerchantTeams.objects.filter(mother_organization__id = self.user.mother_organization.id)

        elif self.user.marchant_user_type == 'merchant_sister_admin':
            queryset =merchant_team_models.MerchantTeams.objects.filter(sister_organization__id = self.user.sister_organization.id)

        else:
            teams = list(merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = self.user).values_list('team', flat= True))
            queryset = merchant_team_models.MerchantTeams.objects.filter(id__in=list(teams))

        super().__init__(*args, **kwargs)
        self.fields['team']=forms.ModelChoiceField(queryset = queryset) 
        self.fields['team'].empty_label = "--SELECT--"

        if self.user.is_superuser == True:
            self.fields['team'].required = False

class SuperUserCreateFabricForm(forms.ModelForm):
    
    class Meta:
        model = fabric_models.FabricMaterials
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style','fabric',)

        labels = {
            # 'fabric' : "Fabric Name",
            'shrinkage_width' : "Shrinkage width %",
            'wastage': "Wastage %"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['fabric'].empty_label = "--SELECT--"
        self.fields['fabric_application_model'].empty_label = "--SELECT--"
        self.fields['fabric_application_model'].label = "Fabric Application"
        self.fields['fabric_application_model'].required = True
        self.fields['mill_type'].initial = "--SELECT--"
        self.fields['mill_origin'].initial = "--SELECT--"
        self.fields['unit'].empty_label = "--SELECT--"
        self.fields['mill_name'].empty_label = "--SELECT--"

class FabricMaterialCostForm(forms.ModelForm):
    costing_unit = forms.ModelChoiceField(queryset=fabric_unit_models.FabricUnits.objects.all())
    
    class Meta:
        model = fabric_models.FabricsCostings
        fields = ('cost_per_unit',)        
        widgets = {'fabric': forms.HiddenInput()}
    
    def __init__(self, *args, **kwargs):
        super(FabricMaterialCostForm, self).__init__(*args, **kwargs)
        self.fields['cost_per_unit'].required = True
        self.fields['costing_unit'].empty_label = "--SELECT--"
        self.fields['costing_unit'].required = True

class SuperUserFabricAddForm(forms.ModelForm):
    
    class Meta:
        model = fabric_models.Fabrics
        fields = ('fabric_category','reference','composition','construction','before_wash_weight','after_wash_weight','shrinkage_length','shrinkage_width','dye_process','finishing','origin','width')
        exclude =('created_date',)
        
        labels = {
            'before_wash_weight' : "Weight-BW",
            'after_wash_weight' : "Weight-AW",
            'shrinkage_width' : "Shrinkage-width %",
            'shrinkage_length' :"Shrinkage-length %",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fabric_category'].empty_label = "--SELECT--"
        self.fields['fabric_category'].required = True
class SuperUserCreateAccessoryForm(forms.ModelForm):
    
    class Meta:
        model = accessory_models.AccesoriesMaterials
        fields = '__all__'
        
        labels = {
            'wastage': 'Wastage %',
            'accesory' : 'Accessory'
        }
        
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style', 'total_uses')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['accesory'].empty_label = "--SELECT--"
        self.fields['unit'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"  
        self.fields['material_description'].label = "Description"  
        self.fields['accesory'].label = "Item"  
        self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.none()
        self.fields['supplier'].queryset = supplier_models.Suppliers.objects.filter(supplier_type = 'accessories') 
      



        if  'accesory' in self.data:
            
            try:
                accessory_id = self.data.get('accesory')
                accessory = accessory_models.Accesories.objects.get(id = int(accessory_id))
                self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type__id = accessory.unit_type.id)
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.all()

class AccesoriesCostForm(forms.ModelForm):
    costing_unit = forms.ModelChoiceField(queryset=accessory_unit_models.AccessoryUnits.objects.all())
    
    class Meta:
        model = accessory_models.AccessoryCostings
        fields = ('cost_per_unit','accessory',)
        widgets = {'accessory': forms.HiddenInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cost_per_unit'].required = True
        self.fields['costing_unit'].empty_label = "--SELECT--"
        self.fields['costing_unit'].required = True
        self.fields['accessory'].required = False
        self.fields['accessory'].label = "Item"


class SuperUserAccessoryAddForm(forms.ModelForm):
    
    class Meta:
        model = accessory_models.Accesories
        fields = ('name','description','reference', 'unit_type')
        exclude =('created_date',)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['unit_type'].empty_label = "--SELECT--"
        self.fields['description'].required = False   

class AccessoryMaterialDescriptionUpdateForm(forms.ModelForm):
    
    class Meta:
        model = accessory_models.AccesoriesMaterials
        fields = ('material_description',)

    

class UserBudgetCostNotSubmissionForm(forms.Form):
    budget_submit_status=forms.CharField(widget=forms.HiddenInput(attrs={'value': 'Not Submit'}))

    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)
        self.fields['budget_submit_status'].label = False
        self.fields['budget_submit_status'].required = False





class UserBudgetCostApprovalStatusForm(forms.Form):
    approval_is_budget_submit_status=forms.ChoiceField(choices=approval_budget_is_cost_submit_status,initial='--SELECT--')
    
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)
        self.fields['approval_is_budget_submit_status'].required = False
        self.fields['approval_is_budget_submit_status'].label = False
class ManagementUserBudgetCostApprovalStatusForm(forms.Form):
    management_submit_status=forms.ChoiceField(choices=approval_is_cost_submit_status,initial='--SELECT--')
    
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)
        self.fields['management_submit_status'].required = False
        self.fields['management_submit_status'].label = False

class BudgetCostingCommentForm(forms.ModelForm):
    
    class Meta:
        model = style_models.Styles
        fields = ('costing_rejection_comment',)
        labels = {
            'costing_rejection_comment' : "Remarks"
        }
        widgets = {
            'costing_rejection_comment': Textarea(attrs={'cols': 2, 'rows': 1}),
        }
    def __init__(self, *args, **kwargs):
        super(BudgetCostingCommentForm, self).__init__(*args, **kwargs)
        self.fields['costing_rejection_comment'].required = False
class ManagementBudgetCostingCommentForm(forms.ModelForm):
    
    class Meta:
        model = budget_models.BudgetNames
        fields = ('management_comment',)
        labels = {
            'management_comment' : "Remarks"
        }
        widgets = {
            'management_comment': Textarea(attrs={'cols': 2, 'rows': 1}),
        }
    def __init__(self, *args, **kwargs):
        super(ManagementBudgetCostingCommentForm, self).__init__(*args, **kwargs)
        self.fields['management_comment'].required = False
#  reason = forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 3, 'cols': 15}))
class CommercialBudgetUpdateForm(forms.ModelForm):
    class Meta:
        model = commercial_and_other_models.ConsolidatedCommercialBudgets
        fields = '__all__'
        exclude =('created_by_user','created_by_employee','budget_style',)
        
class BackToNotSubmitForm(forms.Form):
    submission_status = forms.CharField(widget=forms.HiddenInput, initial='submit_again')



class CMPTW_CM_Form(forms.Form):
    price = PositiveFloatField(required=False)
    object_id = forms.CharField(widget=forms.HiddenInput())

class CMPTW_Materials_Form(forms.ModelForm):
    class Meta:
        model = budget_models.CMPTW_Materials
        exclude = ('budget','created_date',)
        widgets = {
            'description': Textarea(attrs={'rows': 1}),
        }

    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)
        self.fields['supplier'].empty_label = '--SELECT--'
        self.fields['payment_term'].empty_label = '--SELECT--'
        self.fields['supplier'].queryset = supplier_models.Suppliers.objects.all()
        self.fields['price'].label = 'Total PX'
        



class CMPTWFabricBudget(forms.Form):
    item = forms.ModelChoiceField(queryset=budget_models.CMPTW_Materials.objects.all())
    fabric_application = forms.ChoiceField(choices=choices.fabric_type)
    fabric = forms.ModelChoiceField(queryset=fabric_models.Fabrics.objects.all())
    # cost_per_unit = forms.FloatField()
    # costing_unit = forms.ModelChoiceField(fabric_unit_models.FabricUnits.objects.all())
    cuttable_width = forms.CharField(max_length=150)
    # booking_qty = forms.FloatField()

class CMPTWStylewiseFabricBudegtForm(forms.Form):
    style = forms.ModelChoiceField(style_models.Styles.objects.all(),required=True)
    consumption = forms.FloatField(required=True,validators=[MinValueValidator(0)])
    unit = forms.ModelChoiceField(fabric_unit_models.FabricUnits.objects.all(),required=True)
    wastage = forms.FloatField(required=True,validators=[MinValueValidator(0),MaxValueValidator(100.0)])

StyleWiseBudgetFormset = formset_factory(CMPTWStylewiseFabricBudegtForm, extra=1)

class CMPTWAccessoriesBudget(forms.Form):
    item = forms.ModelChoiceField(queryset=budget_models.CMPTW_Materials.objects.all())

    accessory = forms.ModelChoiceField(queryset=accessory_models.Accesories.objects.all())
    # cost_per_unit = forms.FloatField()
    # costing_unit = forms.ModelChoiceField(accessory_unit_models.AccessoryUnits.objects.all())
    description = forms.CharField(max_length=200)
    
    # booking_qty = forms.FloatField()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['accessory'].empty_label = "--SELECT--"
        # self.fields['costing_unit'].empty_label = "--SELECT--"
        
        # self.fields['costing_unit'].queryset = accessory_unit_models.AccessoryUnits.objects.none()

        if 'accessory' in self.data:
            
            try:
                accessory_id = self.data.get('accesory')
                accessory = accessory_models.Accesories.objects.get(id = int(accessory_id))
                self.fields['unit'].queryset = accessory_unit_models.AccessoryUnits.objects.filter(type__id = accessory.unit_type.id)
            
            except (ValueError, TypeError):
                pass
        
  

class TestBudgetForm(forms.ModelForm):
    object_id = forms.CharField(widget=forms.HiddenInput)
    class Meta:
        model = material_test_models.ConsolidatedTestBudget
        exclude = ('created_by_employee','create_by_user','total_cost_per_gmts','base_test')
        widgets = {
        
            'fabric_test_description': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'trim_test_description': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'wash_test_description': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'embroidery_test_description': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'thread_test_description': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'print_test_description': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            
        }






class CMPTWStylewiseAccessoriesBudegtForm(forms.Form):
    style = forms.ModelChoiceField(style_models.Styles.objects.all(),required=True)
    consumption = forms.FloatField(required=True)
    unit = forms.ModelChoiceField(accessory_unit_models.AccessoryUnits.objects.all(),required=True)
    wastage = forms.FloatField(required=True)

StyleWiseAccessoriesBudgetFormset = formset_factory(CMPTWStylewiseAccessoriesBudegtForm, extra=1)


class CMPTWEmbroideryForm(forms.Form):
    style = forms.ModelMultipleChoiceField(queryset = style_models.Styles.objects.all())
    name =  forms.CharField(max_length=150)
    process_details = forms.CharField(max_length=150)
    embroidery_item = forms.ModelChoiceField(queryset=budget_models.CMPTW_Materials.objects.filter(type='embroidery'))
    # cost_per_gmt = forms.FloatField()

    def __init__(self, *args, **kwargs):
        budget = kwargs.pop('budget', None)
        
        super(CMPTWEmbroideryForm, self).__init__(*args, **kwargs)
        self.fields['embroidery_item'] = forms.ModelChoiceField(budget_models.CMPTW_Materials.objects.filter(type='embroidery',budget=budget))
       


class CMPTWPrintForm(forms.Form):
    style = forms.ModelMultipleChoiceField(queryset = style_models.Styles.objects.all())
    name =  forms.CharField(max_length=150)
    process_details = forms.CharField(max_length=150)
    print_item = forms.ModelChoiceField(queryset=budget_models.CMPTW_Materials.objects.filter(type='print'))
    def __init__(self, *args, **kwargs):
        budget = kwargs.pop('budget', None)
        
        super(CMPTWPrintForm, self).__init__(*args, **kwargs)
        self.fields['print_item'] = forms.ModelChoiceField(budget_models.CMPTW_Materials.objects.filter(type='print',budget=budget))
       

class CMPTWTestForm(forms.Form):
   
    test_item = forms.ModelChoiceField(queryset=budget_models.CMPTW_Materials.objects.filter(type='test'))

    def __init__(self, *args, **kwargs):
        budget = kwargs.pop('budget', None)
        
        super(CMPTWTestForm, self).__init__(*args, **kwargs)
        self.fields['test_item'] = forms.ModelChoiceField(budget_models.CMPTW_Materials.objects.filter(type='test',budget=budget))
       
    # class Meta:
    #     model = material_test_models.MaterialTestCosts
    #     exclude =("style", 'created_by_employee' ,'create_by_user','updated_bye_employee','updated_by_user','entry_provider_user','department','mother_organization','sister_organization','branch','fabric_test_cost','trim_test_cost','thread_test_cost','wash_test_cost','embroidery_test_cost','print_test_cost',)











class CMPTWStyleForm(forms.Form):
    style = forms.ModelMultipleChoiceField(queryset = style_models.Styles.objects.all())
    
class CMPTWWashMaterialForm(forms.ModelForm):
    wash_item = forms.ModelChoiceField(queryset=budget_models.CMPTW_Materials.objects.all())

    class Meta: 
        model=wash_models.Washings
        exclude = ('style','created_by_employee' ,'create_by_user','updated_bye_employee','updated_by_user','entry_provider_user','department','mother_organization','sister_organization','branch',)
        widgets = {
            'process_details': Textarea(attrs={'cols': 3, 'rows': 2}),
        }
        labels = {
            'name' : "Washing Plant",
            
        }

    def __init__(self, *args, **kwargs):
        budget = kwargs.pop('budget', None)
        
        super(CMPTWWashMaterialForm, self).__init__(*args, **kwargs)
        self.fields['wash_item'] = forms.ModelChoiceField(budget_models.CMPTW_Materials.objects.filter(type='wash',budget=budget))
        self.fields['name'] = forms.ModelChoiceField(supplier_models.Suppliers.objects.filter(supplier_type='wash'))
        self.fields['name'].label = "Washing Plant"
        

class CMPTWWashCostingForm(forms.ModelForm):
    class Meta:
        model : wash_models.WashingCosts
        exclude =('created_by_employee' ,'create_by_user','updated_bye_employee','updated_by_user','entry_provider_user','department','mother_organization','sister_organization','branch',)


class CMPTWFabricFinalBudgetForm(forms.ModelForm):
    object_id = forms.CharField(widget=forms.HiddenInput())
    class Meta:
        model = fabric_models.ConsolidatedFabricBudgets
        fields = '__all__'



class CMPTW_StylewisePricesForm(forms.ModelForm):
    class Meta:
        model = budget_models.CMPTWStylewisePrices
        fields = ['style', 'total_quoted_price', 'price_mode','total_price','agent_commission','commercial','profit_margin','other']

    def __init__(self, *args, **kwargs):
        super(CMPTW_StylewisePricesForm, self).__init__(*args, **kwargs)
        # Make the 'style' field readonly by hiding it from the user but including in the form data
        

        # Make the 'price' field optional
        self.fields['total_price'].required = False
        self.fields['total_quoted_price'].required = False
        self.fields['style'].required = False
        self.fields['price_mode'].required = False
        self.fields['agent_commission'].required = False
        self.fields['commercial'].required = False
        self.fields['profit_margin'].required = False
        self.fields['other'].required = False
        
        self.fields['price_mode'].initial = 'fob'
budget_choices_status = (
    ('', '--SELECT--'),
    ('not_submit', 'Submit Again'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
    ('change_with_tracking', ' Change With Tracking'),
)

class BudgetFilterForm(forms.Form):
    status = forms.ChoiceField(choices=budget_choices_status, label='', widget=forms.Select(attrs={'class': 'form-control d-none-label'}))

class BudgetStyleAliasForm(forms.ModelForm):
    class Meta:
        model = budget_models.BudgetStyleAlias
        fields = "__all__"
        exclude = ('budget',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['style'].empty_label = "--SELECT--"

class BudgetPosForm(forms.ModelForm):
    class Meta:
        model = purchase_order_models.PurchaseOrders
        fields = ('style', 'purchase_order_number','po_receive_date','confirm_unit_price')
        labels = {
            'confirm_unit_price': 'Confirm Price/GMT',
            'purchase_order_number': 'Purchase Order Number',
            'po_receive_date': 'PO Receive Date',
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['style'].empty_label = "--SELECT--"
        self.fields['confirm_unit_price'].required = True
        self.fields['style'].required = True


class budgetPosLotDivisionForm(forms.ModelForm):
    prev_lot_no = forms.CharField(disabled=True, required=False, label="Lot No")
    prev_fri_date = forms.CharField(disabled=True, required=False, label="FRI Date")
    prev_shipment_date = forms.CharField(disabled=True, required=False, label="Shipment Date")
    prev_quantity = forms.CharField(disabled=True, required=False, label="Quantity")
    remaining_balnace = forms.CharField(disabled=True, required=False, label="Remaining Balance")
    style = forms.ModelChoiceField(queryset=style_models.Styles.objects.all(), required=False)
    lot_no = forms.ModelChoiceField(queryset=lot_number_models.LotNumbers.objects.all(), label = "Lot Number")
    new_po = forms.ModelChoiceField(queryset=purchase_order_models.PurchaseOrders.objects.all(), label="New PO", empty_label="--SELECT--", required=False)
    #budget = forms.ModelChoiceField(queryset=budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved"), required=False)
    class Meta:
        model = lot_number_models.LotNumbers
        fields = ('purchase_number', 'shipment_date', 'fri_date', 'lot_number', 'quantity',)
        labels = {
            'purchase_number': "PO",
            'shipment_date': "New Shipment Date",
            'fri_date': "New FRI Date",
            'lot_number': "New Lot Number",
            'quantity': "New Quantity"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lot_no'].empty_label = "--SELECT--"
        self.fields['purchase_number'].empty_label = "--SELECT--"
        #self.fields['budget'].empty_label = "--SELECT--"
        self.fields['style'].empty_label = "--SELECT--"
        

        if 'budget' in self.data or 'style' in self.data or 'purchase_number' in self.data:
            try:
                budget_id = int(self.data.get('budget'))
                style_id = int(self.data.get('style'))
                po_id = int(self.data.get('purchase_number'))
                style_ids = budget_models.Budgets.objects.filter(budget_name__id=budget_id).values_list('style', flat=True)
                #self.fields['budget'].queryset = budget_models.BudgetNames.objects.all()
                self.fields['style'].queryset = style_models.Styles.objects.filter(id__in=style_ids)
                self.fields['purchase_number'].queryset = purchase_order_models.PurchaseOrders.objects.filter(style__id=style_id)
                self.fields['lot_no'].queryset = lot_number_models.LotNumbers.objects.filter(purchase_number=po_id)
            except (ValueError, TypeError):
                pass

    def clean(self):
        cleaned_data = super().clean()
        fri_date = cleaned_data.get('fri_date')
        shipment_date = cleaned_data.get('shipment_date')
        purchase_number = cleaned_data.get('purchase_number')
        lot_number = cleaned_data.get('lot_number')

        if purchase_number and lot_number:
            if lot_number_models.LotNumbers.objects.filter(purchase_number=purchase_number, lot_number=lot_number).exists():
                self.add_error('lot_number', "This Lot number is already exist for this po")

        if fri_date and shipment_date:
            if fri_date > shipment_date:
                self.add_error('fri_date', "New FRI Date must be less than New Shipment Date")
            elif fri_date == shipment_date:
                self.add_error('fri_date', "New FRI Date and New Shipment Date should not be same")
        return cleaned_data

