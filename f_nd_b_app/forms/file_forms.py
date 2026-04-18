from django import forms
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models, f_nb_b_teams_models
from merchant_app.models import budget_models,finance_companies_models,btb_opening_request_models
from django.core.exceptions import ValidationError
from django.forms.widgets import DateInput
from merchant_app.models import sales_contract_models
from django.forms import formset_factory
from django.forms import modelformset_factory

f_nd_b_submission_choices = (
    ('', '--SELECT--'),
    ('back_to_merchant', 'Back To Merchant'),
    ('back_to_f_nd_b', 'Back To FnB'),
)
class CodeForm(forms.Form):
    code = forms.CharField(max_length=4,widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password'}))
    is_masterkey = forms.BooleanField(required=False)
    
class SuperUserFileCreateForm(forms.ModelForm):
    class Meta:
        model = files_models.Files
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization',)
        labels = {
            
            'bank_branch' : "Bank Branch",
            'bank' : "Bank Name",
            'name' : "File Name",
            'value' : "File Value",
            'reserve_value' : "Reserve Value",
            'beneficiary_company': "Beneficiary Company",
            'bank_sl_no': "Bank SL No",
            'bank_lien_date': "Date of Lien",

        }
        widgets = {
            'bank_lien_date': forms.DateInput(attrs={'type':'date'}),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),

        }

    def clean_value(self):
        value = self.cleaned_data.get('value')
        if value == 0:
            raise forms.ValidationError("File value must be greater than 0")
        return value
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['bank'].empty_label = "--SELECT--"
        self.fields['beneficiary_company'].empty_label = "--SELECT--"
        self.fields['bank_branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['team'].empty_label = "--SELECT--"
   
    

        self.fields['bank'].queryset = organization_models.Banks.objects.all()
        self.fields['bank_branch'].queryset = organization_models.BankBranches.objects.none()
        
        if  'bank' in self.data:
            try:
                
                bank_id = int(self.data.get('bank'))
                self.fields['bank_branch'].queryset = organization_models.BankBranches.objects.filter(bank__id=bank_id)
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.all()


# Dept Admin File Form

class DeptAdminFileCreateForm(forms.ModelForm):
    class Meta:
        model = files_models.Files
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization','department')
        labels = {
            'name': "File Name",
            'value': "File Value",
            'bank': "Bank Name",
            'bank_branch': "Bank Branch",
            'beneficiary_company': "Beneficiary Company",
            'reserve_value': "Reserve Value",
            'bank_sl_no': "Bank SL No",
            'bank_lien_date': "Date of Lien",
        }
        widgets = {
            'bank_lien_date': forms.DateInput(attrs={'type':'date'}),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),

        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['bank'].empty_label = "--SELECT--"
        self.fields['bank_branch'].empty_label = "--SELECT--"
        self.fields['beneficiary_company'].empty_label = "--SELECT--"
        self.fields['team'].empty_label = "--SELECT--"
        
        
        self.fields['bank'].queryset = organization_models.Banks.objects.all()
        self.fields['bank_branch'].queryset = organization_models.BankBranches.objects.none()

        if 'bank' in self.data:
            try:
                bank_id = int(self.data.get('bank'))
                self.fields['bank_branch'].queryset = organization_models.BankBranches.objects.filter(bank__id=bank_id)
            
            except (ValueError, TypeError):
                pass


class DeptAdminFileUpdateForm(forms.ModelForm):
    class Meta:
        model = files_models.Files
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization','department',)
        labels = {
            'name': "File Name",
            'value': "File Value",
            'bank': "Bank Name",
            'bank_branch': "Bank Branch",
            'beneficiary_company': "Beneficiary Company",
            'reserve_value': "Reserve Value",
            'bank_sl_no': "Bank SL No",
            'bank_lien_date': "Date of Lien",
        }
        widgets = {
            'bank_lien_date': forms.DateInput(attrs={'type':'date'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['bank'].empty_label = "--SELECT--"
        self.fields['bank_branch'].empty_label = "--SELECT--"
        self.fields['beneficiary_company'].empty_label = "--SELECT--"
        self.fields['team'].empty_label = "--SELECT--"
        # self.fields['department'].empty_label = "--SELECT--"





class SuperUserFileUpdateForm(forms.ModelForm):
    class Meta:
        model = files_models.Files
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization','branch')
        labels = {
            'mother_organization' : "Mother Organization",
            'sister_organization' : "Sister Organization",
            'bank_branch' : "Bank Branch",
            'bank' : "Bank Name",
            'name' : "File Name",
            'value' : "File Value",
            'bank_sl_no': "Bank SL No",
            'bank_lien_date': "Date of Lien",
            # 'user_type' : "User Type",
        }
        widgets = {
            'bank_lien_date': forms.DateInput(attrs={'type':'date'}),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),

        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['bank'].empty_label = "--SELECT--"
        self.fields['beneficiary_company'].empty_label = "--SELECT--"
        self.fields['bank_branch'].empty_label = "--SELECT--"
     
        if 'bank' in self.data:
            try:
                bank_id = int(self.data.get('bank'))
                self.fields['bank_branch'].queryset = organization_models.BankBranches.objects.filter(bank__id=bank_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.all()
      
        # self.fields['mother_organization'].queryset = organization_models.Accounts_MotherOrganizations.objects.all()
        # self.fields['sister_organization'].queryset = organization_models.Accounts_SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = organization_models.Accounts_Branches.objects.none()
        # self.fields['bank'].queryset = organization_models.Banks.objects.all()
        # self.fields['bank_branch'].queryset = organization_models.BankBranches.objects.none()
        
        

class SuperUserFileBudgetCreateForm(forms.ModelForm):
    # budget=forms.ModelMultipleChoiceField(queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True))
    beneficiary_company=forms.ModelChoiceField(queryset=finance_companies_models.FinanceCompanies.objects.all())
    replaced_sales_contracts = forms.ModelMultipleChoiceField(queryset=files_models.FilesSalesContracts.objects.all(),label="Replaced Sales Contracts", )
    mdr_sales_contracts = forms.ModelMultipleChoiceField(queryset=sales_contract_models.BuyerSalesContracts.objects.all(), label="MDR Sales Contracts")
    class Meta:
        model = files_models.FileBudgets
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization','branch',)
        labels = {
            'bank_branch' : "Bank Branch",
            'beneficiary_company':"Projected Beneficiary Company (For Search Only)",
            'order_no': "Order No",
            'budget': "Budget Name",
            'sub_order':"Sub Order No",
            'replacement_date': "Replacement Date",
            'contract_date': "Contract Date"
            # 'user_type' : "User Type",
        }
        widgets = {
            'replacement_date': forms.DateInput(attrs={'type':'date'}),
            'contract_date': forms.DateInput(attrs={'type': 'date'})
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        print("TEST")
        
        self.fields['beneficiary_company'].label = 'Projected Beneficiary Company (For Search Only)'
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['sub_order'].empty_label = "--SELECT--"
 
        self.fields['beneficiary_company'].empty_label = "--SELECT--"
        self.fields['beneficiary_company'].required = False
        self.fields['replacement_date'].required = True
        self.fields['contract_date'].required = True
        self.fields['replaced_sales_contracts'].queryset = files_models.FilesSalesContracts.objects.none()

        if 'file' in self.data:
            self.fields['replaced_sales_contracts'].queryset = files_models.FilesSalesContracts.objects.all()
class SuperUserFileBudgetForwardCreateForm(forms.ModelForm):
    # budget=forms.ModelMultipleChoiceField(queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True))
    class Meta:
        model = files_models.FileBudgets
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization','branch','sub_order','type')
        labels = {
            'order_no': "Order No",
            'budget': "Budget Name",

            'replacement_date': "Replacement Date",
            'contract_date': "Contract Date"
            # 'user_type' : "User Type",
        }
        widgets = {
            'replacement_date': forms.DateInput(attrs={'type':'date'}),
            'contract_date': forms.DateInput(attrs={'type': 'date'})
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['replacement_date'].required = True
        self.fields['contract_date'].required = True
    def clean(self):
        cleaned_data = super().clean()
        file = cleaned_data.get('file')
        order_no = cleaned_data.get('order_no')

        if file and order_no:
            qs = files_models.FileBudgets.objects.filter(file=file, order_no=order_no)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('order_no', "A record with this file and order number already exists.")

        return cleaned_data
class SuperUserFileBudgetTransferForm(forms.ModelForm):
    # budget=forms.ModelMultipleChoiceField(queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True))
    class Meta:
        model = files_models.FileBudgets
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization','branch','sub_order','type','budget','replacement_date','contract_date')
        labels = {
            'order_no': "Order No",
            # 'user_type' : "User Type",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['file'].empty_label = "--SELECT--"
    def clean(self):
        cleaned_data = super().clean()
        file = cleaned_data.get('file')
        order_no = cleaned_data.get('order_no')

        if file and order_no:
            qs = files_models.FileBudgets.objects.filter(file=file, order_no=order_no)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('order_no', "A record with this file and order number already exists.")

        return cleaned_data
class SuperUserFileBudgetForwardUpdateForm(forms.ModelForm):
    # budget=forms.ModelMultipleChoiceField(queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_budget_merchant_app__isnull=True))
    class Meta:
        model = files_models.FileBudgets
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization','branch','sub_order','type')
        labels = {
            'order_no': "Order No",
            'budget': "Budget Name",

            'replacement_date': "Replacement Date",
            'contract_date': "Contract Date"
            # 'user_type' : "User Type",
        }
        widgets = {
            'replacement_date': forms.DateInput(attrs={'type':'date'}),
            'contract_date': forms.DateInput(attrs={'type': 'date'})
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['replacement_date'].required = True
        self.fields['contract_date'].required = True
        
    def clean(self):
        cleaned_data = super().clean()
        file = cleaned_data.get('file')
        order_no = cleaned_data.get('order_no')

        if file and order_no:
            qs = files_models.FileBudgets.objects.filter(file=file, order_no=order_no)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('order_no', "A record with this file and order number already exists.")

        return cleaned_data
class CombinedSalesContractsForm(forms.ModelForm):
    class Meta:
        model = files_models.MDRSalesContracts
        fields = ['sales_contract', 'mdr_sales_contract', 'replaced_value', 'document']
        widgets = {
            'sales_contract': forms.Select(attrs={'class': 'form-control'}),
            'mdr_sales_contract': forms.Select(attrs={'class': 'form-control'}),
            'replaced_value': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'document': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
    def __init__(self, *args, **kwargs):
        file_id = kwargs.pop('file_id', None)
        mdr_sales_obj = kwargs.pop('mdr_sales_obj', None)
        super().__init__(*args, **kwargs)
        self.fields['sales_contract'].required = True
        self.fields['sales_contract'].empty_label = "--SELECT--"
        self.fields['mdr_sales_contract'].required = True
        self.fields['mdr_sales_contract'].empty_label = "--SELECT--"
        self.fields['replaced_value'].required = True
        self.fields['document'].required = False
        if file_id:
            self.fields['sales_contract'].queryset = files_models.FilesSalesContracts.objects.filter(file=file_id)
        if mdr_sales_obj:
            self.fields['mdr_sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.filter(id__in=mdr_sales_obj)
        else:
            self.fields['mdr_sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.none()
CombinedSalesContractsFormSet = modelformset_factory(
    files_models.MDRSalesContracts,
    form=CombinedSalesContractsForm,
    extra=1,
    can_delete=True ,
    validate_min=True,
    min_num=1
)

class DeptAdminFileBudgetCreateForm(forms.ModelForm):
    # budget=forms.ModelMultipleChoiceField(queryset = budget_models.BudgetNames.objects.all())
    beneficiary_company=forms.ModelChoiceField(queryset=finance_companies_models.FinanceCompanies.objects.all())
    replaced_sales_contracts = forms.ModelMultipleChoiceField(queryset=files_models.FilesSalesContracts.objects.all(),label="Replaced Sales Contracts", )
    mdr_sales_contracts = forms.ModelMultipleChoiceField(queryset=sales_contract_models.BuyerSalesContracts.objects.all(), label="MDR Sales Contracts")
    class Meta:
        model = files_models.FileBudgets
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization','branch',)
        labels = {
            'bank_branch' : "Bank Branch",
            'beneficiary_company':"Projected Beneficiary Company (For Search Only)",
            'order_no': "Order No",
            'budget': "Budget Name",
            'sub_order':"Sub Order No",
            'replacement_date': "Replacement Date",
            'contract_date': "Contract Date"
            # 'user_type' : "User Type",
        }
        widgets = {
            'replacement_date': forms.DateInput(attrs={'type': 'date'}),
            'contract_date': forms.DateInput(attrs={'type': 'date'})
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        print("Self User: ", self.user)
        super().__init__(*args, **kwargs)
        self.fields['beneficiary_company'].label = 'Projected Beneficiary Company(For Search Only)'
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['sub_order'].empty_label = "--SELECT--"
        self.fields['beneficiary_company'].empty_label = "--SELECT--"
        self.fields['beneficiary_company'].required = False

        self.fields['replacement_date'].required = True
        self.fields['contract_date'].required = True

        self.fields['budget'].queryset =budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved", file_budget_merchant_app__isnull=True)
        self.fields['replaced_sales_contracts'].queryset = files_models.FilesSalesContracts.objects.none()

        if 'file' in self.data:
            self.fields['replaced_sales_contracts'].queryset = files_models.FilesSalesContracts.objects.all()


  
# File Budgets Update Form

class FileBudgetsUpdateForm(forms.ModelForm):
    replaced_sales_contracts = forms.ModelMultipleChoiceField(queryset=files_models.FilesSalesContracts.objects.all(),label="Replaced Sales Contracts", )
    mdr_sales_contracts = forms.ModelMultipleChoiceField(queryset=sales_contract_models.BuyerSalesContracts.objects.all(), label="MDR Sales Contracts")
    class Meta:
        model = files_models.FileBudgets
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization','branch',)
        labels = {
            'bank_branch' : "Bank Branch",
            'beneficiary_company':"Projected Beneficiary Company(For Search Only)",
            'order_no': "Order No",
            'budget': "Budget Name",
            'sub_order':"Sub Order No",
            'replacement_date': "Replacement Date",
            'contract_date': "Contract Date"

        }
        widgets = {
            'replacement_date': forms.DateInput(attrs={'type': 'date'}),
            'contract_date': forms.DateInput(attrs={'type': 'date'})
        }
    
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        print("Self User: ", self.user)
        super().__init__(*args, **kwargs)
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['sub_order'].empty_label = "--SELECT--"

        self.fields['replacement_date'].required = True
        self.fields['contract_date'].required = True
       
        # self.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status='Approved',file_budget_merchant_app__isnull=True)
        self.fields['budget'].label_from_instance = self.get_custom_label


    def get_custom_label(self, obj):
    
        return('Beneficiary : {}, Budget {}'.format(obj.finance_company,obj.name))


# Dept Admin File Budget Create Form
class DeptAdminFileBudgetUpdateForm(forms.ModelForm):
    replaced_sales_contracts = forms.ModelMultipleChoiceField(queryset=files_models.FilesSalesContracts.objects.all(),label="Replaced Sales Contracts", )
    mdr_sales_contracts = forms.ModelMultipleChoiceField(queryset=sales_contract_models.BuyerSalesContracts.objects.all(), label="MDR Sales Contracts")
    class Meta:
        model = files_models.FileBudgets
        fields = ('file', 'budget', 'order_no','sub_order','contract_date','replacement_date',)
        labels = {
            'order_no': "Order NO",
            'sub_order':"Sub Order No",
            'contract_date': "Contract Date",
            'replacement_date': "Replacement Date",

        }
        widgets = {
            'contract_date': forms.DateInput(attrs={'type':'date'}),
            'replacement_date': forms.DateInput(attrs={'type':'date'})
        }

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)
        self.current_user = kwargs.pop('current_user', None)
        super().__init__(*args, **kwargs)
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['sub_order'].empty_label = "--SELECT--"

        self.fields['contract_date'].required = True
        self.fields['replacement_date'].required = True
        self.fields['budget'].label_from_instance = self.get_custom_label


    def get_custom_label(self, obj):
    
        return('Beneficiary : {}, Budget {}'.format(obj.finance_company,obj.name))

        # if self.user_obj.user_type == 'dept_admin':
        #     self.fields['file'].queryset = files_models.Files.objects.filter(department=self.user_obj.department)
        #     self.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved")

# Dept Admin File Budget Create Form
class DeptAdminFileSalesContractForm(forms.ModelForm):
    
    class Meta:
        model = files_models.FilesSalesContracts
        exclude=('file',)
        labels = {
            'order_type': "Oder Type",
            'order_qty': "Oder Quantity"
        }
        
    def clean_order_qty(self):
        order_qty = self.cleaned_data.get('order_qty')
        if order_qty < 0:
            raise forms.ValidationError("Please enter a positive value")
        elif order_qty == 0:
            raise forms.ValidationError("Value must be greater than 0")
        
        return order_qty
        
    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)
        self.current_user = kwargs.pop('current_user', None)
        super().__init__(*args, **kwargs)
        self.fields['sales_contract_number'].label = "Sales Contract Number"

        self.fields['shipment_date'].required=True
        self.fields['shipment_date'].label = "Shipment Date"
        self.fields['expiry_date'].required=True
        self.fields['expiry_date'].label = "Expiry Date"

        self.fields['sales_contract_date'].required=True
        self.fields['sales_contract_date'].label = "Sales Contract Date"
        self.fields['sales_contract_date'].widget = DateInput(
            attrs={
                'type': 'date',  # HTML5 date picker
                'class': 'form-control',  # Add your custom class
            })

        self.fields['shipment_date'].widget = DateInput(
            attrs={
                'type': 'date',  # HTML5 date picker
                'class': 'form-control',  # Add your custom class
            }
        )
        self.fields['expiry_date'].widget = DateInput(
            attrs={
                'type': 'date',  # HTML5 date picker
                'class': 'form-control',  # Add your custom class
            }
        )      

            

# Dept Admin File Budget Create Form
class SuperUserFileSalesContractForm(forms.ModelForm):
    class Meta:
        model = files_models.FilesSalesContracts
        exclude=('file',)
        labels = {
            'order_type': "Order Type",
            'order_qty': "Order Quantity"
        }
        

    def clean_order_qty(self):
        order_qty = self.cleaned_data.get('order_qty')
        if order_qty < 0:
            raise forms.ValidationError("Please enter a positive value")
        elif order_qty == 0:
            raise forms.ValidationError("Value must be greater than 0")
        
        return order_qty
        
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sales_contract_date'].required=True

        self.fields['shipment_date'].required=True
        self.fields['shipment_date'].label = "Shipment Date"
        self.fields['expiry_date'].required=True
        self.fields['expiry_date'].label = "Expiry Date"

        self.fields['sales_contract_date'].label = "Sales Contract Date"
        self.fields['sales_contract_number'].label = "Sales Contract Number"
        self.fields['order_type'].widget.attrs.update({'class': 'form-control order-type-select'})
        self.fields['sales_contract_date'].widget = DateInput(
            attrs={
                'type': 'date',  # HTML5 date picker
                'class': 'form-control',  # Add your custom class
            }
        )

        self.fields['shipment_date'].widget = DateInput(
            attrs={
                'type': 'date',  # HTML5 date picker
                'class': 'form-control',  # Add your custom class
            }
        )
        self.fields['expiry_date'].widget = DateInput(
            attrs={
                'type': 'date',  # HTML5 date picker
                'class': 'form-control',  # Add your custom class
            }
        )


        
class SuperUserFileSalesContractRevisedForm(forms.ModelForm):
    
    class Meta:
        model = files_models.FilesSalesContractsRevised
        exclude=('sales_contract',)
        

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['remarks'].widget = forms.Textarea(attrs={
            'rows': 1, 'cols': 15,  
        })
        self.fields['revised_date'].widget = DateInput(
            attrs={
                'type': 'date',  # HTML5 date picker
                'class': 'form-control',  # Add your custom class
            }
        )
        self.fields['revised_number'].label = "Revise Number"
        self.fields['revised_value'].label = "Revise Value"
        self.fields['revised_qty'].label = "Revise Quantity"


       



class BacklogBudgetsForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogBudgets
        fields = "__all__"
        widgets = {
            'remarks': forms.Textarea(attrs={
                'rows': 1,  # Single row
                'cols': 1,  # Single column
                'class': 'form-control',  # Bootstrap styling
                'placeholder': 'Enter remarks here...',
            }),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['sub_order'].empty_label = "--SELECT--"
        for field_name, field in self.fields.items():
            field.label = field.label.title()  # Capitalize each word
        self.fields['cm_cost'].label = "CM Cost"
        self.fields['gmt_qty'].label = "GMT QTY"
class BacklogPIForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogPI
        fields = ('parent_file', 'supplier', 'parent_order', 'payment_type', 'tenor', 'material_type', 'pi_no', 'pi_rcv_date', 'remarks', 'file', 'order_no',)
        excludes = ('f_nd_b_submission')
        labels = {
            'parent_file': "Parent File",
            'goods_description': "Goods Description",
            'costing_value': "Costing Value",
            'btb_lc': "BTB LC",
            'file': "Finance File",
            'order_no': "Finance Order",
            'pi_no': "PI No",
            'parent_order': "Parent Order",
            'f_nd_b_submission': "FNB Submission Status",
            'pi_rcv_date': "PI Receive Date",
            'payment_type': "Payment Type",
            'material_type': "Material Type",
            'costing_adjustment': "Costing Adjustment"
        }
        widgets = {
            'remarks': forms.Textarea(attrs={
                'rows': 1,
                'cols': 1,
                'class': 'form-control',
                'placeholder': 'Enter remarks here...',
            }),
            'pi_rcv_date': forms.DateInput(attrs={
                'type': 'date', 
                
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['file'].required = True
        self.fields['order_no'].required = True
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['parent_order'].empty_label = "--SELECT--"
        self.fields['tenor'].empty_label = "--SELECT--"

    def clean_pi_value(request):
        pi_value = request.cleaned_data.get('pi_value')
        if pi_value < 0:
            raise forms.ValidationError("Please enter positive value")
        elif pi_value == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return pi_value

    
    def clean_pi_no(self):
        pi_no = self.cleaned_data.get('pi_no')
        parent_file = self.cleaned_data.get('parent_file')
        if files_models.BacklogPI.objects.filter(pi_no=pi_no,parent_file=parent_file).exists():
            raise forms.ValidationError("This PI No Already Exists")
        return pi_no
    
class FnbNewBacklogPIForm(forms.ModelForm):
    document = forms.FileField(
        widget=forms.ClearableFileInput(attrs={'multiple': True}),
        required=False
    )
    class Meta:
        model = files_models.BacklogPI
        fields = ( 'supplier', 'payment_type', 'tenor', 'material_type', 'pi_no', 'pi_rcv_date', 'remarks', 'file', 'order_no', 'is_uploaded',)
        excludes = ('f_nd_b_submission')
        labels = {
            'parent_file': "Parent File",
            'goods_description': "Goods Description",
            'costing_value': "Costing Value",
            'btb_lc': "BTB LC",
            'file': "Finance File",
            'order_no': "Finance Order",
            'pi_no': "PI No",
            'parent_order': "Parent Order",
            'f_nd_b_submission': "FNB Submission Status",
            'pi_rcv_date': "PI Receive Date",
            'payment_type': "Payment Type",
            'material_type': "Material Type",
            'costing_adjustment': "Costing Adjustment",
            'is_uploaded': "Hide PI from Merchant"
        }
        widgets = {
            'remarks': forms.Textarea(attrs={
                'rows': 1,
                'cols': 1,
                'class': 'form-control',
                'placeholder': 'Enter remarks here...',
            }),
            'pi_rcv_date': forms.DateInput(attrs={
                'type': 'date', 
                
            }),
            'is_uploaded': forms.CheckboxInput()
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['file'].required = True
        self.fields['order_no'].required = True
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        # self.fields['parent_order'].empty_label = "--SELECT--"
        self.fields['tenor'].empty_label = "--SELECT--"

    def clean_pi_value(request):
        pi_value = request.cleaned_data.get('pi_value')
        if pi_value < 0:
            raise forms.ValidationError("Please enter positive value")
        elif pi_value == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return pi_value

    
    def clean_pi_no(self):
        pi_no = self.cleaned_data.get('pi_no')
        parent_file = self.cleaned_data.get('parent_file')
        if files_models.BacklogPI.objects.filter(pi_no=pi_no,parent_file=parent_file).exists():
            raise forms.ValidationError("This PI No Already Exists")
        return pi_no
    
class OldBacklogPIUpdateForm(forms.ModelForm):
    document = forms.FileField(
        widget=forms.ClearableFileInput(attrs={'multiple': True}),
        required=False
    )
    class Meta:
        model = files_models.BacklogPI
        fields = ('parent_file', 'supplier', 'parent_order', 'payment_type', 'tenor', 'material_type', 'pi_no', 'pi_rcv_date', 'remarks','file', 'order_no','is_uploaded',)
        excludes = ('f_nd_b_submission')
        labels = {
            'parent_file': "Parent File",
            'goods_description': "Goods Description",
            'costing_value': "Costing Value",
            'btb_lc': "BTB LC",
            'file': "Finance File",
            'order_no': "Finance Order",
            'pi_no': "PI No",
            'parent_order': "Parent Order",
            'f_nd_b_submission': "FNB Submission Status",
            'pi_rcv_date': "PI Receive Date",
            'payment_type': "Payment Type",
            'material_type': "Material Type",
            'costing_adjustment': "Costing Adjustment",
            'is_uploaded': "Hide PI from Merchant"
        }
        widgets = {
            'pi_rcv_date': forms.DateInput(attrs=({'type':'date'})),
            'remarks': forms.Textarea(attrs={
                'rows': 1,  
                'cols': 1, 
                'class': 'form-control',
                'placeholder': 'Enter remarks here...',
            }),
            'is_uploaded': forms.CheckboxInput(),
            'parent_file': forms.HiddenInput(),
            'parent_order': forms.HiddenInput(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['file'].required = True
        self.fields['order_no'].required = True
        self.fields['parent_file'].required = False
        self.fields['parent_order'].required = False
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['parent_order'].empty_label = "--SELECT--"
        self.fields['tenor'].empty_label = "--SELECT--"


    def clean_pi_value(request):
        pi_value = request.cleaned_data.get('pi_value')
        if pi_value < 0:
            raise forms.ValidationError("Please enter positive value")
        elif pi_value == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return pi_value

    # def clean_btb_lc(self):
    #     btb_lc = self.cleaned_data.get('btb_lc')
    #     if files_models.BacklogPI.objects.filter(btb_lc=btb_lc).exists():
    #         raise forms.ValidationError("This BTB LC Already Exists")
    #     return btb_lc
    
    # def clean_pi_no(self):
    #     pi_no = self.cleaned_data.get('pi_no')
    #     parent_file = self.cleaned_data.get('parent_file')
    #     if files_models.BacklogPI.objects.filter(pi_no=pi_no,parent_file=parent_file).exists():
    #         raise forms.ValidationError("This PI No Already Exists")
    #     return pi_no

# Backlog Budget Costing
class BacklogBudgetCostingForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogBudgetCosting
        fields = '__all__'
        labels = {
            'parent_file': "Parent File",
            'order_no': "Order No",
            'good_description': "Goods Description",
            'costing_value': "Costing Value",
            'material_type': "Material Type",
            'cost_per_unit': "Total Value"
        }
        
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['booking_quantity'].required=False
    
    # def clean_order_no(request):
    #     order_no = request.cleaned_data.get('order_no')
    #     if files_models.BacklogBudgetCosting.objects.filter(order_no=order_no).exists():
    #         raise forms.ValidationError("Order no already exists!!!")
    #     return order_no
    
class UpdateBacklogBudgetCostingForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogBudgetCosting
        fields = '__all__'
        labels = {
            'parent_file': "Parent File",
            'order_no': "Order No",
            'good_description': "Goods Description",
            'costing_value': "Costing Value",
            'material_type': "Material Type",
            'cost_per_unit': "Total Value"
        }
        
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['booking_quantity'].required=False
        # editable_fields = ['good_description', 'cost_per_unit']
        # for field_name, field in self.fields.items():
        #     if field_name not in editable_fields:
        #         if isinstance(field.widget, forms.Select):  
        #             # For ForeignKey dropdowns
        #             field.disabled = True
        #         else:
        #             # For normal input fields
        #             field.widget.attrs['readonly'] = True
        #             field.widget.attrs['style'] = 'background-color:#f5f5f5;'
class FnbCreateBacklogBudgetCostingForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogBudgetCosting
        exclude=('parent_file','order_no')
        labels = {
     
            'good_description': "Goods Description",
            'costing_value': "Costing Value",
            'material_type': "Material Type",
            'cost_per_unit': "Total Value"
        }
        
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['booking_quantity'].required=False
       

class FnbCreateBacklogBudgetextraCostingForm(forms.ModelForm):
    class Meta:
        model = files_models.BudgetExtraInfo
        exclude=('order',)

class BacklogBudgetCostingUpdateForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogBudgetCosting
        fields = '__all__'
        labels = {
            'parent_file': "Parent File",
            'order_no': "Order No",
            'good_description': "Goods Description",
            'costing_value': "Costing Value",
            'material_type': "Material Type",
            'cost_per_unit': "Total Value"
        }
        
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['booking_quantity'].required=False

class OldBudgetReplaceCostingForm(forms.ModelForm):
    root_costing = forms.ModelChoiceField(
        queryset=files_models.BacklogBudgetCosting.objects.all(),
        required=True,
        empty_label="--SELECT--",
        label="Root Costing"
    )
    replace_costing = forms.ModelMultipleChoiceField(
        queryset=files_models.BacklogBudgetCosting.objects.all(),
        required=True,
        label="Replace Costing"
    )

    class Meta:
        model = files_models.BacklogBudgetCosting
        fields = ('parent_file', 'order_no')
        labels = {
            'order_no': "Order No",
            'parent_file': "File",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['order_no'].empty_label = "--SELECT--"



class BudgetRevisionForm(forms.Form):
    file=forms.ModelChoiceField(queryset=files_models.Files.objects.all(),required=False,empty_label="--SELECT--",)
    budget = forms.ModelChoiceField(
        queryset=budget_models.BudgetNames.objects.filter(
            management_budget_submit_status="Approved",unlock_status=True
        ).order_by('-id'),
        label="Budget Revision ",
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

#financing file form

class FinancingForm(forms.ModelForm):

    tentative_lc_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        required=True,
        label="Tentative Lc Date"
    )

    class Meta:
        model = files_models.BacklogPI
        fields = ('file', 'order_no', 'f_nd_b_remarks','tentative_lc_date')
        labels = {
            'order_no': "Order No",
            'f_nd_b_remarks': ""
        }
        widgets = {
            'f_nd_b_remarks': forms.TextInput(attrs={
                'rows': 1,
                'cols': 1,
                'placeholder': "Remarks..."
            }),
            
           
            
            
       
        }

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['file'].required=True
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['order_no'].required=True
        # if 'file' in self.data:
        #     file_id = int(self.data.get('file'))
        #     self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=file_id)
        # else:
        #     self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.none()
        
class FinancingManagementForm(forms.ModelForm):
    tentative_lc_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        required=True,
        label="Tentative Lc Date"
    )

    class Meta:
        model = files_models.BacklogPI
        fields = ('file', 'order_no', 'management_remarks','tentative_lc_date')
        labels = {
            'order_no': "Order No",
            'management_remarks': ""
        }
        widgets = {
            'management_remarks': forms.TextInput(attrs={
                'rows': 1,
                'cols': 1,
                'placeholder': "Remarks..."
            })
        }

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['file'].required=True
        self.fields['order_no'].empty_label = "--SELECT--"
        self.fields['order_no'].required=True
        if 'file' in self.data:
            file_id = int(self.data.get('file'))
            self.fields['order_no'].queryset = files_models.BacklogBudgets.objects.filter(file=file_id)
       
class BackToMerchantForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogPI
        fields = ('f_nd_b_comment',)
        labels = {
            'f_nd_b_comment': "Remarks"
        }
        widgets = {
            'f_nd_b_comment': forms.Textarea(attrs=({'rows': 1, 'cols': 1}))
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['f_nd_b_comment'].required = True
        self.fields['f_nd_b_comment'].label = ''
        self.fields['f_nd_b_comment'].widget = forms.Textarea(attrs=({'rows': 1, 'cols': 1, 'class': 'form-control d-none-label'}))
class PaymentBackToMerchantForm(forms.ModelForm):
    class Meta:
        model = btb_opening_request_models.BtbPaymentRequests
        fields = ('rejection_comment',)
        labels = {
            'rejection_comment': "Remarks"
        }
        widgets = {
            'rejection_comment': forms.Textarea(attrs=({'rows': 1, 'cols': 1}))
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['rejection_comment'].required = True
        self.fields['rejection_comment'].label = ''
        self.fields['rejection_comment'].widget = forms.Textarea(attrs=({'rows': 1, 'cols': 1, 'class': 'form-control d-none-label'}))




class PaymentBackToMerchantApprovalsForm(forms.ModelForm):
    # ✅ Add choice field
    status = forms.ChoiceField(
        choices=f_nd_b_submission_choices,
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = btb_opening_request_models.BtbPaymentRequests
        fields = ('status', 'rejection_comment')  # include new field
        labels = {
            'rejection_comment': "Remarks"
        }
        widgets = {
            'rejection_comment': forms.Textarea(attrs={'rows': 1, 'cols': 1})
        }

    def __init__(self, *args, **kwargs):
        f_nd_b_created_obj = kwargs.pop('f_nd_b_created_obj', None)
        print("obj", f_nd_b_created_obj)
        super().__init__(*args, **kwargs)
        self.fields['rejection_comment'].required = True
        self.fields['status'].required = True
        self.fields['rejection_comment'].label = ''
        self.fields['rejection_comment'].widget = forms.Textarea(
            attrs={'rows': 1, 'cols': 1, 'class': 'form-control d-none-label'}
        )
        if f_nd_b_created_obj:
            self.fields['status'].choices = [('back_to_f_nd_b', 'Back To FnB')]
        else:
            self.fields['status'].choices = f_nd_b_submission_choices


class MDRSalesContractsForm(forms.ModelForm):
    class Meta:
        model = files_models.MDRSalesContracts
        exclude=('budget',)
        labels = {
            'mdr_sales_contract': "MDR Sales Contract",
            'sales_contract': "Sales Contract",
            'replaced_value': "Replaced Value",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mdr_sales_contract'].empty_label = "--SELECT--"
        self.fields['sales_contract'].empty_label = "--SELECT--"
        self.fields['document'].required=False

    def clean_replaced_value(self):
        value = self.cleaned_data.get('replaced_value')
        if value is None or value <= 0:
            raise ValidationError("Replaced value must be greater than 0.")
        return value
    


class FnBBTBPaymentDocumentChecklistForm(forms.ModelForm):
    class Meta:
        model = btb_opening_request_models.BTBPaymentDocumentChecklists
        exclude = [
            'payment_request',
            'mdr_bill_of_exchange',
            'mdr_delivery_challan',
            'mdr_mushak',
            'mdr_pi',
            'mdr_btb'
        ]
        widgets = {
            'fnb_bill_of_exchange': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'fnb_delivery_challan': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'fnb_mushak': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'fnb_pi': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'fnb_btb': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class ChangeSuplierBacklogPIUpdateForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogPI
        fields = ('supplier', 'original_supplier')

        labels = {
            'supplier': 'BTB Supplier',
            'original_supplier': 'Original Supplier',
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['original_supplier'].empty_label = "--SELECT--"
        self.fields['original_supplier'].required=True

# # Backlog Budget Costing
# class ChangeSuplierBacklogPIUpdateForm(forms.ModelForm):
#     document = forms.FileField(
#         widget=forms.ClearableFileInput(attrs={'multiple': True}),
#         required=False
#     )
#     class Meta:
#         model = files_models.BacklogPI
#         fields = ('parent_file', 'supplier', 'parent_order', 'payment_type', 'tenor', 'material_type', 'pi_no', 'pi_rcv_date', 'remarks','file', 'order_no','is_uploaded',)
#         excludes = ('f_nd_b_submission')
#         labels = {
#             'parent_file': "Parent File",
#             'goods_description': "Goods Description",
#             'costing_value': "Costing Value",
#             'btb_lc': "BTB LC",
#             'file': "Finance File",
#             'order_no': "Finance Order",
#             'pi_no': "PI No",
#             'parent_order': "Parent Order",
#             'f_nd_b_submission': "FNB Submission Status",
#             'pi_rcv_date': "PI Receive Date",
#             'payment_type': "Payment Type",
#             'material_type': "Material Type",
#             'costing_adjustment': "Costing Adjustment",
#             'is_uploaded': "Hide PI from Merchant"
#         }
#         widgets = {
#             'pi_rcv_date': forms.DateInput(attrs=({'type':'date'})),
#             'remarks': forms.Textarea(attrs={
#                 'rows': 1,  
#                 'cols': 1, 
#                 'class': 'form-control',
#                 'placeholder': 'Enter remarks here...',
#             }),
#             'is_uploaded': forms.CheckboxInput(),
#             'parent_file': forms.HiddenInput(),
#             'parent_order': forms.HiddenInput(),
#         }
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields['parent_file'].empty_label = "--SELECT--"
#         self.fields['file'].empty_label = "--SELECT--"
#         self.fields['file'].required = False
#         self.fields['order_no'].required = False
#         self.fields['parent_file'].required = False
#         self.fields['parent_order'].required = False
#         self.fields['order_no'].empty_label = "--SELECT--"
#         self.fields['supplier'].empty_label = "--SELECT--"
#         self.fields['parent_order'].empty_label = "--SELECT--"
#         self.fields['tenor'].empty_label = "--SELECT--"


#     def clean_pi_value(request):
#         pi_value = request.cleaned_data.get('pi_value')
#         if pi_value < 0:
#             raise forms.ValidationError("Please enter positive value")
#         elif pi_value == 0:
#             raise forms.ValidationError("Value must be greater than 0")
#         return pi_value

#     # def clean_btb_lc(self):
#     #     btb_lc = self.cleaned_data.get('btb_lc')
#     #     if files_models.BacklogPI.objects.filter(btb_lc=btb_lc).exists():
#     #         raise forms.ValidationError("This BTB LC Already Exists")
#     #     return btb_lc
    
#     # def clean_pi_no(self):
#     #     pi_no = self.cleaned_data.get('pi_no')
#     #     parent_file = self.cleaned_data.get('parent_file')
#     #     if files_models.BacklogPI.objects.filter(pi_no=pi_no,parent_file=parent_file).exists():
#     #         raise forms.ValidationError("This PI No Already Exists")
#     #     return pi_no