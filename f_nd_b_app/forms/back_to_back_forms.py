from django import forms
from django.forms import widgets
from hr_app.models import department_models
from django.db.models import Sum
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models,back_to_back_models
from merchant_app.models import budget_models,supplier_models,style_models,procurement_models,purchase_order_models,btb_opening_request_models,pi_upload_models
from datetime import date,timedelta

opening_confirmation_choices=(
    ('', '--SELECT--'),
    ('applied_lc','Applied LC'),
    ('applied_amendment','Applied Amendment'),
    ('pending_applications','Pending Applications'),
    ('all_btb_lc','All BTB')
)

class BTBLCFilterForm(forms.Form):
    btb_lc = forms.ModelChoiceField(queryset=back_to_back_models.BTBLCs.objects.filter(opening_date__gte=date.today() - timedelta(days=730)).order_by('-id'), required=False,empty_label="--SELECT--")
    file = forms.ModelMultipleChoiceField(queryset=files_models.Files.objects.all().order_by("-id"),required=False)
    lc_type = forms.ChoiceField(choices=back_to_back_models.BTBLCs._meta.get_field('lc_type').choices,required=False)
    opening_confirmation = forms.ChoiceField(choices=opening_confirmation_choices,required=False)
    start_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    supplier = forms.ModelChoiceField(queryset=supplier_models.Suppliers.objects.all(),required=False,empty_label="--SELECT--")
    

class BTBLCsForms(forms.ModelForm):
    # opening_request = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
    # opening_request_ids = [obj.id for obj in opening_request if obj.file_name != 'No file' ]
    # pi = forms.ModelMultipleChoiceField(queryset= btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=opening_request_ids))
    # pi_value = forms.FloatField(label="PI Value", required=False, disabled=True)
    finance_file = forms.ModelMultipleChoiceField(
        queryset=files_models.Files.objects.all().order_by('-id'),
        required=True,
        label="PI File"
    )
    class Meta:
        model = back_to_back_models.BTBLCs
        fields = '__all__'
        exclude= ("created_date",'finance_file',) 
        widgets = {
            'opening_date': forms.DateInput(attrs={'type':'date'}),
            'product_delivery_date': forms.DateInput(attrs={'type':'date'})
        }
        labels = {
            'lc_no':"BTB LC NO",
            'finance_file':"PI File",
            'parent_file':"BTB File",
            'opening_date':"BTB LC Opening Date",
            'transfer_history':"Transfer History",
            'lc_type':'LC Type',
            'goods_type':'Goods Type',
            'btb_document': "BTB Document",
            'original_supplier': "Original Supplier",
            'file_sales_contract': "Sales Contract No"
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['original_supplier'].empty_label = "--SELECT--"
        self.fields['supplier'].required = True
        self.fields['tenor'].empty_label = "--SELECT--"
        self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['file_sales_contract'].empty_label = "--SELECT--"
        self.fields['finance_file'].queryset =files_models.Files.objects.all().order_by('-id')
        # self.fields['pi'].empty_label = "--SELECT--"
        self.fields['finance_file'].empty_label = "--SELECT--"
        self.fields['file_sales_contract'].disabled = True
        # self.fields['pi'].label = "PI"
       
        # self.fields['pi_value'].label = "PI Value"
        self.fields['product_delivery_date'].label = "Product Delivery Date"

        # self.fields['pi'].label_from_instance = self.get_custom_label
        #self.fields['supplier'].queryset = supplier_models.Suppliers.objects.all()

        opening_request = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
        
        # self.fields['pi'].queryset= btb_opening_request_models.BtbOpeningRequests.objects.none()

        #self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.none()

        # if 'supplier' in self.data:
        #     try:
        #         supplier_id = int(self.data.get('supplier'))
        #         opening_request_ids = [obj.id for obj in opening_request if obj.file_name != 'No file' ]
        #         self.fields['pi'].queryset= btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=opening_request_ids)
        #         # self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.filter(supplier__id=supplier_id)

               
        #     except (ValueError, TypeError):
        #         pass  # invalid input from the client; ignore and fallback to empty City queryset
        
    def get_custom_label(self, obj):
        
        return('File : {} Supplier Name : {} PI Number : {}'.format(obj.file_name,obj.supplier,obj.pi.pi_no))

###### Dept Admin ########

class DeptAdminBTBLCsCreateForm(forms.ModelForm):
    # pi = forms.ModelMultipleChoiceField(queryset= btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True))
    # pi_value = forms.FloatField(label="PI Value", disabled=True, required=False)
    finance_file = forms.ModelMultipleChoiceField(
        queryset=files_models.Files.objects.all().order_by('-id'),
        required=True,
        label="PI File"
    )
    class Meta:
        model = back_to_back_models.BTBLCs
        fields = '__all__'
        exclude = ('created_date','finance_file',)
        widgets = {
            'opening_date': forms.DateInput(attrs={"type": "date"}),
            'product_delivery_date': forms.DateInput(attrs={"type": "date"})
        }
        labels = {
            'finance_file':"PI File",
            'parent_file':"BTB File",
            'product_delivery_date': "Product Delivery Date",
            'opening_date': "BTB LC Opening Date",
            'lc_no': "BTB LC NO",
            'lc_type':'LC Type',
            'goods_type':'Goods Type',
            'btb_document': "BTB Document",
            'original_supplier': "Original Supplier",
            'file_sales_contract': "Sales Contract No"
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)
        self.fields['tenor'].empty_label = "--SELECT--"
        self.fields['finance_file'].empty_label = "--SELECT--"
        self.fields['parent_file'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['original_supplier'].empty_label = "--SELECT--"
        self.fields['file_sales_contract'].empty_label = "--SELECT--"
        self.fields['file_sales_contract'].disabled = True
        self.fields['supplier'].required = True
        

        # self.fields['pi'].label = "PI"

    #     if self.user_obj.user_type == 'dept_admin':
       
    #         # self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.none()
    #         if 'supplier' in self.data:
    #             try:
    #                 opening_request = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)

    #                 opening_request_ids = [obj.id for obj in opening_request if obj.file_name != 'No file' and obj.file_name.department == self.user_obj.department ]
    #                 self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=opening_request_ids)
    #                 self.fields['finance_file'].queryset = files_models.Files.objects.filter(department=self.user_obj.department).order_by('-id')
    #             except:
    #                 pass

    #     self.fields['pi'].label_from_instance = self.get_custom_label

    # def get_custom_label(self, obj):
        
    #     return('File : {} Supplier Name : {} PI Number : {}'.format(obj.file_name,obj.supplier,obj.pi.pi_no))
 
from django_select2.forms import Select2Widget
class LCOpenedRequestFormsetForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.LCOpenedRequests
        fields = ('request','value','new_parent_budget','new_finance_budget','old_finance_budget','old_parent_budget','old_request')
        widgets = {
            'request': Select2Widget,  # Apply Select2
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['request'].required = False
        self.fields['request'].empty_label = "--SELECT--"
        self.fields['old_request'].required = True
        self.fields['old_request'].empty_label = "--SELECT--"
        self.fields['value'].required = True
        self.fields['new_parent_budget'].required = False
        self.fields['new_parent_budget'].empty_label = "--SELECT--"
        self.fields['old_parent_budget'].required = False
        self.fields['old_parent_budget'].empty_label = "--SELECT--"
        self.fields['new_finance_budget'].required = False
        self.fields['new_finance_budget'].empty_label = "--SELECT--"
        self.fields['old_finance_budget'].required = True
        self.fields['old_finance_budget'].empty_label = "--SELECT--"
        
    #     self.fields['request'].label_from_instance = self.get_custom_label
    # def get_custom_label(self, obj):
            
    #     return (' PI uuuu Number : {}, File: {}, Supplier Name : {},  Order No : {}'.format(
    #                     obj.pi.pi_no, obj.file_name, self.supplier,  obj.file_name.order_no if hasattr(obj.file_name, 'order_no') else "No Order No"
    #                 ))



class BTBLCUpdateForms(forms.ModelForm):
    finance_file = forms.ModelMultipleChoiceField(
        queryset=files_models.Files.objects.all().order_by('-id'),
        required=True,
        label="PI File"
    )
    class Meta:
        model = back_to_back_models.BTBLCs
        fields ='__all__'
        exclude= ("created_date","transfer_history","pi","finance_file",) 
        widgets = {
            'opening_date': forms.DateInput(attrs={'type':'date'}),
            'product_delivery_date': forms.DateInput(attrs={'type':'date'})
        }
        labels = {
            'lc_no':"BTB LC NO",
            # 'finance_file':"Finance File",
            'opening_date':"Opening Date",
            'lc_type':'LC Type',
            'goods_type':'Goods Type',
            'btb_document': "BTB Document",
            'parent_file': "BTB File",
            'original_supplier': "Original Supplier",
            'file_sales_contract': "File Sales Contract"
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['supplier'].required = True
        self.fields['tenor'].empty_label = "--SELECT--"
        self.fields['original_supplier'].empty_label = "--SELECT--"
        self.fields['file_sales_contract'].empty_label = "--SELECT--"
        self.fields['file_sales_contract'].disabled = True
        self.fields['supplier'].disabled = True
        self.fields['parent_file'].disabled = True
        self.fields['finance_file'].disabled = True
        # self.fields['finance_file'].empipty_label = "--SELECT--"
        # self.fields['finance_file'].queryset =files_models.Files.objects.all().order_by('-id')
        # # self.fields['pi'].empty_label = "--SELECT--"
        # self.fields['finance_file'].empty_label = "--SELECT--"

        # self.fields['pi'].label = "PI"
       
        # self.fields['pi_value'].label = "PI Value"
        self.fields['product_delivery_date'].label = "Product Delivery Date"

        # self.fields['pi'].label_from_instance = self.get_custom_label
        self.fields['supplier'].queryset = supplier_models.Suppliers.objects.all()

###### Dept admin ########

class DeptAdminBTBLCUpdateForm(forms.ModelForm):
    finance_file = forms.ModelMultipleChoiceField(
        queryset=files_models.Files.objects.all().order_by('-id'),
        required=True,
        label="PI File",
    )
    class Meta:
        model = back_to_back_models.BTBLCs
        fields ='__all__'
        exclude= ("created_date","transfer_history","pi",'finance_file',) 
        widgets = {
            'opening_date': forms.DateInput(attrs={"type": "date"}),
            'product_delivery_date': forms.DateInput(attrs={"type": "date"})
        }
        labels = {
            'lc_no':"BTB LC NO",
            # 'finance_file':"Finance File",
            'opening_date':"Opening Date",
            'lc_type':'LC Type',
            'goods_type':'Goods Type',
            'btb_document': "BTB Document",
            'parent_file': "BTB File",
            'original_supplier': "Original Supplier",
            'file_sales_contract': "File Sales Contract"
        }

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)
        self.fields['tenor'].empty_label = "--SELECT--"
        self.fields['original_supplier'].empty_label = "--SELECT--"
        self.fields['file_sales_contract'].empty_label = "--SELECT--"
        self.fields['file_sales_contract'].disabled = True
        self.fields['supplier'].disabled = True
        self.fields['parent_file'].disabled = True
        self.fields['finance_file'].disabled = True
        # self.fields['finance_file'].empty_label = "--SELECT--"
        self.fields['product_delivery_date'].label = "Product Delivery Date"

        # if self.user_obj.user_type == 'dept_admin':
        #     self.fields['finance_file'].queryset = files_models.Files.objects.filter(department=self.user_obj.department)



class BTBAmendmentsUpdateForms(forms.ModelForm):
    #btb_lc = forms.CharField(disabled=True)
    #pi = forms.FloatField(label="PI", required=False, disabled=True)
    #pi_value = forms.FloatField(label="PI Value", required=False, disabled=True)
    #orginal_lc_value = forms.FloatField(label="Orginal LC Value", required=False, disabled=True)
    #total_lc_value = forms.FloatField(label="Total LC Value", required=False, disabled=True)
    #value = forms.FloatField()
    supplier = forms.ModelChoiceField(queryset=supplier_models.Suppliers.objects.all(), required=False, label="Supplier",)
    class Meta:
        model = back_to_back_models.BTBLCAmendments
        fields = ['date', 'remarks','btb_lc', 'amendment_document','bank_apply_date',]
        exclude = ("created_date",)
        labels = {
            'btb_lc': "BTB LC",
            'value': "Amendments Value",
            'date': "Amendments Date",
        }
        widgets = {
            'date': forms.DateInput(attrs={'type':'date'}),
            'bank_apply_date': forms.DateInput(attrs={'type':'date'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['btb_lc'].disabled = True
        self.fields['supplier'].disabled = True

        if self.instance:
            btb_lc = self.instance.btb_lc
            #self.fields['orginal_lc_value'].initial = btb_lc.value
            

            #amendments_total = back_to_back_models.BTBLCAmendments.objects.filter(btb_lc=btb_lc).aggregate(total_value=Sum('value'))['total_value'] or 0
            #total_lc_value = btb_lc.value + amendments_total

            #self.fields['total_lc_value'].initial = total_lc_value


# Dept admin



class BTBLCAmendmentsForms(forms.ModelForm):
  
    # opening_request = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
    # opening_request_ids = [obj.id for obj in opening_request if obj.file_name != 'No file' ]
    # pi = forms.ModelMultipleChoiceField(queryset= btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=opening_request_ids))
    # pi_value = forms.FloatField(label="PI Value", required=False, disabled=True)
    # orginal_lc_value = forms.FloatField(label="Orginal LC Value", required=False, disabled=True)
    # total_lc_value = forms.FloatField(label="Total LC Value", required=False, disabled=True)
    supplier = forms.ModelChoiceField(queryset=supplier_models.Suppliers.objects.all(), required=False, label="Supplier",)
    class Meta:
        model = back_to_back_models.BTBLCAmendments
        fields = '__all__'
        exclude = ("created_date",)
        widgets = {
            'date': forms.DateInput(attrs={'type':'date'}),
            'bank_apply_date': forms.DateInput(attrs={'type':'date'})
        }
        labels = {
            'btb_lc':"BTB LC",
            'value':"Amendments Value",
            'date':"Amendments Date",
            'bank_apply_date': 'Bank Apply Date',
            'amendment_document': 'Document'      
            }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['btb_lc'].empty_label = "--SELECT--"
        self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.order_by('-id')
        self.fields['supplier'].disabled = True
        # self.fields['pi'].empty_label = "--SELECT--"

      

    #     self.fields['pi'].label = "PI"
    #     self.fields['value'].label = "Amendments Value"
    #     self.fields['date'].label = "Amendments Date"
    #     self.fields['pi'].label_from_instance = self.get_custom_label

    #     self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.none()

    #     if 'pi' in self.data:
    #         self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
    
    # def get_custom_label(self, obj):
        
    #     return('File : {} Supplier Name : {} PI Number : {}'.format(obj.file_name,obj.supplier,obj.pi.pi_no))
    

####### Dept Admin #######

class DeptAdminBTBLCsAmendmentsCreateForm(forms.ModelForm):
    # pi = forms.ModelMultipleChoiceField(queryset=btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True))
    # pi_value = forms.FloatField(label="PI Value", required=False, disabled=True)
    # orginal_lc_value = forms.FloatField(label="Orginal LC Value", required=False, disabled=True)
    # total_lc_value = forms.FloatField(label="Total LC Value", required=False, disabled=True)
    class Meta:
        model = back_to_back_models.BTBLCAmendments
        fields = '__all__'
        exclude = ("created_date",)
        widgets = {
            'date': forms.DateInput(attrs={'type':'date'})
        }
        labels = {
            'btb_lc':"BTB LC",
            'date':"Amendments Date"

        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)
        self.fields['btb_lc'].empty_label = "--SELECT--"
        self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.order_by('-id')

    #     self.fields['pi'].empty_label = "--SELECT--"
        


    #     self.fields['pi'].label = "PI"
    #     self.fields['value'].label = "Amendments Value"
    #     self.fields['date'].label = "Amendments Date"
    #     self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.none()


    #     if self.user_obj.user_type == 'dept_admin':
         
    #         file_name = files_models.Files.objects.filter(department=self.user_obj.department)
    #         self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(finance_file__name__in = list(file_name)).order_by('-id')

    #     self.fields['pi'].label_from_instance = self.get_custom_label

    #     if 'pi' in self.data:
    #       self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
    
    # def get_custom_label(self, obj):
        
    #     return('File : {} Supplier Name : {} PI Number : {}'.format(obj.file_name,obj.supplier,obj.pi.pi_no))

   
from django.forms import TextInput      

class LCOpenedRequestsUpdateForms(forms.ModelForm):
    class Meta:
        model = back_to_back_models.LCOpenedRequests
        fields = ('request','value','new_parent_budget','new_finance_budget','old_finance_budget','old_parent_budget','old_request')
        widgets = {
            'request': Select2Widget,  # Apply Select2
            
        }
        labels = {
        
            'new_parent_budget':"New Parent Order",
            'old_parent_budget':"Parent Order",
            'new_finance_budget':"New Finance Order",
            'old_finance_budget':"Finance Order",
            'request':"PI Number",
            'old_request':"PI Number",
        }

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields['request'].required = False
            self.fields['request'].empty_label = "--SELECT--"
            self.fields['old_request'].required = False
            self.fields['old_request'].empty_label = "--SELECT--"
            self.fields['value'].required = False
            self.fields['new_parent_budget'].required = False
            self.fields['new_parent_budget'].empty_label = "--SELECT--"
            self.fields['old_parent_budget'].required = False
            self.fields['old_parent_budget'].empty_label = "--SELECT--"
            self.fields['new_finance_budget'].required = False
            self.fields['new_finance_budget'].empty_label = "--SELECT--"
            self.fields['old_finance_budget'].required = False
            self.fields['old_finance_budget'].empty_label = "--SELECT--"
            self.fields['request'].label_from_instance = self.get_custom_label
        def get_custom_label(self, obj):
                
            return (' Number : {}, File: {}, Supplier Name : {},  Order No : {}'.format(
                            obj.pi.pi_no, obj.file_name, self.supplier,  obj.file_name.order_no if hasattr(obj.file_name, 'order_no') else "No Order No"
                        ))


class LCOpenedRequestsForms(forms.ModelForm):
    class Meta:
        model = back_to_back_models.LCOpenedRequests
        fields = '__all__'

class BTBPaymentForms(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        fields = '__all__'
        labels = {
            'btb_lc': "BTB LC",
            'payment_request': "Payment Request",
            'acceptance_date': "Party Acceptance Date",
            'maturity_date': "Maturity Date",
            'payment_date': "Payment Date",
            'bl_date': "BL Date",
            'good_rcv_date': "Goods Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'due_date': "Due Date",
            'acceptance_value': "Acceptance Value",
            'maturity_value': "Maturity Value",
            'acceptance_value': "Party Acceptance Value",
            'payment_value': "Payment Value",
        }
        widgets = {
            'acceptance_date': forms.DateInput(attrs={'type':'date'}),
            'maturity_date': forms.DateInput(attrs={'type':'date'}),
            'payment_date': forms.DateInput(attrs={'type':'date'}),
            'bl_date': forms.DateInput(attrs={'type':'date'}),
            'good_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'due_date': forms.DateInput(attrs={'type':'date'}), 
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.none()
        self.fields['btb_lc'].empty_label = "--SELECT--"
        self.fields['payment_request'].empty_label = "--SELECT--"
        self.fields['payment_request'].queryset = btb_opening_request_models.BtbPaymentRequests.objects.filter(f_nd_b_submission='submitted')
        payment_requests = btb_opening_request_models.BtbPaymentRequests.objects.all()
        #not_opened_lcs = [obj.id for obj in payment_requests  if obj.opened_btb_lc=='Not Opened' or obj.opening_request.file_name =='No file']
        
        #self.fields['payment_request'].queryset = payment_requests.exclude(id__in = not_opened_lcs)


        if 'payment_request' in self.data:
            #self.fields['payment_request'].queryset = btb_opening_request_models.BtbPaymentRequests.objects.filter()
            self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.all()

# Dept admin

class DeptAdminBTBPaymentForms(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        fields = '__all__'
        labels = {
            'btb_lc': "BTB LC",
            'payment_request': "Payment Request",
            'acceptance_date': "Party Acceptance Date",
            'maturity_date': "Maturity Date",
            'payment_date': "Payment Date",
            'bl_date': "BL Date",
            'good_rcv_date': "Good Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'due_date': "Due Date",
            'acceptance_value': "Acceptance Value",
            'maturity_value': "Maturity Value",
            'payment_value': "Payment Value",
        }
        widgets = {
            'acceptance_date': forms.DateInput(attrs={'type':'date'}),
            'maturity_date': forms.DateInput(attrs={'type':'date'}),
            'payment_date': forms.DateInput(attrs={'type':'date'}),
            'bl_date': forms.DateInput(attrs={'type':'date'}),
            'good_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'due_date': forms.DateInput(attrs={'type':'date'}), 
        }

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)
        # self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.none()
        self.fields['btb_lc'].empty_label = "--SELECT--"
        self.fields['payment_request'].empty_label = "--SELECT--"
        # payment_requests = btb_opening_request_models.BtbPaymentRequests.objects.all()
        # allowed_files_payment_request = [obj.id for obj in payment_requests if obj.opening_request.file_name =='No file' or obj.opening_request.file_name.department!=self.user_obj.department or obj.opened_btb_lc=='Not Opened']


        
       
        # self.fields['payment_request'].queryset = payment_requests.exclude(id__in = allowed_files_payment_request)

        # if self.user_obj.user_type == 'dept_admin':
        #     if 'payment_request' in self.data:
        #         self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.all()


class OldBTBPaymentForms(forms.ModelForm):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all(), empty_label="--SELECT--")
    supplier = forms.ModelChoiceField(queryset=supplier_models.Suppliers.objects.all(), empty_label="--SELECT--")
    pi = forms.ModelMultipleChoiceField(queryset=files_models.BacklogPI.objects.all(), label="PI")
    class Meta:
        model = back_to_back_models.BTBPayments
        fields = '__all__'
        exclude = ('payment_request','old_payment_pi')
        labels = {
            'btb_lc': "BTB LC",
            'payment_request': "Payment Request",
            'bl_date': "BL Date",   
            'good_rcv_date': "Good Receive Date",   
            'doc_rcv_date': "Document Receive Date",   
            'acceptance_value': "Acceptance Value",   
            'expected_doc_release_date': "Expected Doc. Release Date",   
        }
        widgets = {
            'bl_date': forms.DateInput(attrs={'type': 'date'}),
            'good_rcv_date': forms.DateInput(attrs={'type': 'date'}),
            'doc_rcv_date': forms.DateInput(attrs={'type': 'date'}),
            'expected_doc_release_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['btb_lc'].empty_label = "--SELECT--"
        self.fields['acceptance_value'].widget.attrs.update({'readonly': 'readonly'})
        
        #payment_requests = btb_opening_request_models.BtbPaymentRequests.objects.all()
        #not_opened_lcs = [obj.id for obj in payment_requests  if obj.opened_btb_lc=='Not Opened' or obj.opening_request.file_name =='No file']
        
        # self.fields['payment_request'].queryset = payment_requests.exclude(id__in = not_opened_lcs)


        # if 'old_payment_pi' in self.data:
        #     #self.fields['payment_request'].queryset = btb_opening_request_models.BtbPaymentRequests.objects.filter()
        #     self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.all()
class OldBTBPaymentUpdateForms(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        fields = '__all__'
        exclude = ('payment_request','old_payment_pi','btb_lc',)
        labels = {
            'btb_lc': "BTB LC",
            'payment_request': "Payment Request",
            'acceptance_date': "Acceptance Date",
            'maturity_date': "Maturity Date",
            'payment_date': "Payment Date",
            'bl_date': "BL Date",
            'good_rcv_date': "Goods Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'due_date': "Due Date",
            'acceptance_value': "Acceptance Value",
            'maturity_value': "Maturity Value",
            'acceptance_value': "Acceptance Value",
            'payment_value': "Payment Value",
            'rcv_con_qty': "Rcvd Consi Qty",
            'rcv_con_value': "Rcvd Consi Value",
          
        }
        widgets = {
            'acceptance_date': forms.DateInput(attrs={'type':'date'}),
            'maturity_date': forms.DateInput(attrs={'type':'date'}),
            'payment_date': forms.DateInput(attrs={'type':'date'}),
            'bl_date': forms.DateInput(attrs={'type':'date'}),
            'good_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'due_date': forms.DateInput(attrs={'type':'date'}), 
            'expected_doc_release_date': forms.DateInput(attrs={'type':'date'}), 
            'is_payment_done': forms.CheckboxInput()
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['acceptance_value'].widget.attrs['readonly'] = True
        # self.fields['payment_request'].empty_label = "--SELECT--"
        # payment_requests = btb_opening_request_models.BtbPaymentRequests.objects.all()
        # not_opened_lcs = [obj.id for obj in payment_requests  if obj.opened_btb_lc=='Not Opened' or obj.opening_request.file_name =='No file']
        
        # self.fields['payment_request'].queryset = payment_requests.exclude(id__in = not_opened_lcs)


        # if 'old_payment_pi' in self.data:
        #     #self.fields['payment_request'].queryset = btb_opening_request_models.BtbPaymentRequests.objects.filter()
        #     self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.all()
# Dept admin

class OldDeptAdminBTBPaymentForms(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        fields = '__all__'
        exlude = ('payment_request',)
        labels = {
            'btb_lc': "BTB LC",
            'payment_request': "Payment Request",
            'acceptance_date': "Party Acceptance Date",
            'maturity_date': "Maturity Date",
            'payment_date': "Payment Date",
            'bl_date': "BL Date",
            'good_rcv_date': "Good Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'due_date': "Due Date",
            'acceptance_value': "Acceptance Value",
            'maturity_value': "Maturity Value",
            'payment_value': "Payment Value",
            'rcv_con_qty': "Rcvd Consi Qty",
            'rcv_con_value': "Rcvd Consi Value",
        }
        widgets = {
            'acceptance_date': forms.DateInput(attrs={'type':'date'}),
            'maturity_date': forms.DateInput(attrs={'type':'date'}),
            'payment_date': forms.DateInput(attrs={'type':'date'}),
            'bl_date': forms.DateInput(attrs={'type':'date'}),
            'good_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'due_date': forms.DateInput(attrs={'type':'date'}), 
        }

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)
        super().__init__(*args, **kwargs)
        self.fields['btb_lc'].empty_label = "--SELECT--"
        # self.fields['payment_request'].empty_label = "--SELECT--"
        # payment_requests = btb_opening_request_models.BtbPaymentRequests.objects.all()
        # allowed_files_payment_request = [obj.id for obj in payment_requests if obj.opening_request.file_name =='No file' or obj.opening_request.file_name.department!=self.user_obj.department or obj.opened_btb_lc=='Not Opened']


        
       
        # # self.fields['payment_request'].queryset = payment_requests.exclude(id__in = allowed_files_payment_request)

        # if self.user_obj.user_type == 'dept_admin':
        #     if 'btb_lc' in self.data:
        #         print('self',self.data)
        #         self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.all()

class OldDeptAdminBTBPaymentUpdateForms(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        fields = '__all__'
        exlude = ('payment_request',)
        labels = {
            'btb_lc': "BTB LC",
            'payment_request': "Payment Request",
            'acceptance_date': "Party Acceptance Date",
            'maturity_date': "Maturity Date",
            'payment_date': "Payment Date",
            'bl_date': "BL Date",
            'good_rcv_date': "Good Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'due_date': "Due Date",
            'acceptance_value': "Acceptance Value",
            'maturity_value': "Maturity Value",
            'payment_value': "Payment Value",
            'rcv_con_qty': "Rcvd Consi Qty",
            'rcv_con_value': "Rcvd Consi Value",
        }
        widgets = {
            'acceptance_date': forms.DateInput(attrs={'type':'date'}),
            'maturity_date': forms.DateInput(attrs={'type':'date'}),
            'payment_date': forms.DateInput(attrs={'type':'date'}),
            'bl_date': forms.DateInput(attrs={'type':'date'}),
            'good_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'due_date': forms.DateInput(attrs={'type':'date'}), 
        }

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)
        super().__init__(*args, **kwargs)
        self.fields['btb_lc'].empty_label = "--SELECT--"
        # self.fields['payment_request'].empty_label = "--SELECT--"
        # payment_requests = btb_opening_request_models.BtbPaymentRequests.objects.all()
        # allowed_files_payment_request = [obj.id for obj in payment_requests if obj.opening_request.file_name =='No file' or obj.opening_request.file_name.department!=self.user_obj.department or obj.opened_btb_lc=='Not Opened']


        
       
        # # self.fields['payment_request'].queryset = payment_requests.exclude(id__in = allowed_files_payment_request)

        # if self.user_obj.user_type == 'dept_admin':
        #     if 'btb_lc' in self.data:
        #         print('self',self.data)
        #         self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.all()



class DummyBTBLCForm(forms.ModelForm):
    receivable_tk = forms.CharField(initial="0", disabled=True)
    class Meta:
        model = back_to_back_models.DummyBTBLCs
        fields = "__all__"
        widgets = {
            'date': forms.DateInput(attrs={'type':'date'})
        }
        labels = {
            'value_dollar': "Value Dollar",
            'conversion_rate': "Conversion Rate",
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['file'].queryset=files_models.Files.objects.order_by('-id')
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['receivable_tk'].label = "Receivable Tk"

# Dept Admin

class DeptAdminDummyBTBLCForm(forms.ModelForm):
    receivable_tk = forms.CharField(initial="0", disabled=True)
    class Meta:
        model = back_to_back_models.DummyBTBLCs
        fields = "__all__"
        widgets = {
            'date': forms.DateInput(attrs={'type':'date'})
        }
        labels = {
            'value_dollar': "Value Dollar",
            'conversion_rate': "Conversion Rate",
        }
    
    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['receivable_tk'].label = "Receivable Tk"

        if self.user_obj.user_type == 'dept_admin':
            self.fields['file'].queryset = files_models.Files.objects.filter(department=self.user_obj.department).order_by('-id')

        

class AgentCommissionBTBLCForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.AgentCommissionBTBLCs
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['file'].queryset = files_models.Files.objects.all().order_by('-id')
        self.fields['file_budget'].empty_label = "--SELECT--"
        self.fields['payment_mode'].empty_label = "--SELECT--"

        self.fields['file_budget'].label = "File Budget"
        self.fields['payment_mode'].label = "Payment Mode"

    def clean_value(self):
        value = self.cleaned_data.get('value')

        if value < 0:
            raise forms.ValidationError("Value must be Positive")
        elif value == 0:
            raise forms.ValidationError("Value must be greater than 0")
        
        return value


class DeptAdminAgentCommissionBTBLCForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.AgentCommissionBTBLCs
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['file_budget'].empty_label = "--SELECT--"
        self.fields['payment_mode'].empty_label = "--SELECT--"

        self.fields['file_budget'].label = "File Budget"
        self.fields['payment_mode'].label = "Payment Mode"

        if self.user_obj.user_type == 'dept_admin':
            self.fields['file'].queryset = files_models.Files.objects.filter(department=self.user_obj.department).order_by('-id')

class CashPaymentForm(forms.ModelForm):
    payble_tk = forms.CharField(initial="0", disabled=True)
    value_dollar = forms.FloatField(initial="0", disabled=True)
    
    class Meta:
        model = back_to_back_models.CashPayments
        fields = "__all__"
        labels = {
            'conversion_rate': "Conversion Rate",
            'payment_mode': "Payment Mode"
        }

    
    def clean_conversion_rate(self):
        conversion_rate = self.cleaned_data.get('conversion_rate')

        if conversion_rate < 0:
            raise forms.ValidationError("Please enter the positive value")
        elif conversion_rate == 0:
            raise forms.ValidationError("Conversion rate must the greater than 0")
        
        return conversion_rate

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['payble_tk'].label = "Payable Tk"
      
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['supplier'].disabled = True
        self.fields['supplier'].required= False

class DeptAdminCashPaymentForm(forms.ModelForm):
    payble_tk = forms.CharField(initial="0", disabled=True)
    value_dollar = forms.FloatField(initial="0", disabled=True)
    class Meta:
        model = back_to_back_models.CashPayments
        fields = "__all__"
        labels = {
            # 'value_dollar': "Value Dollar",
            'conversion_rate': "Conversion Rate",
            'payment_mode': "Payment Mode"
        }

    # def clean_value_dollar(self):
    #     value_dollar = self.cleaned_data.get('value_dollar')

    #     if value_dollar < 0:
    #         raise forms.ValidationError("Please enter the positive value")
    #     elif value_dollar == 0:
    #         raise forms.ValidationError("Value must be greater than 0")
        
    #     return value_dollar
    
    def clean_conversion_rate(self):
        conversion_rate = self.cleaned_data.get('conversion_rate')

        if conversion_rate < 0:
            raise forms.ValidationError("Please enter the positive value")
        elif conversion_rate == 0:
            raise forms.ValidationError("Conversion rate must the greater than 0")
        
        return conversion_rate

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)
        self.fields['payble_tk'].label = "Payable Tk"

        # self.fields['file'].empty_label = "--SELECT--"
        # self.fields['budget'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['supplier'].disabled = True
        self.fields['supplier'].required= False
        # self.fields['budget'].queryset = files_models.FileBudgets.objects.none()

        # if 'budget' in self.data:
        #     self.fields['budget'].queryset = files_models.FileBudgets.objects.all()

        # if self.user_obj.user_type == 'dept_admin':
        #     self.fields['file'].queryset = files_models.Files.objects.filter(department=self.user_obj.department).order_by('-id')


# Update dummyBTBLC 

class DummyBTBLCUpdateForm(forms.ModelForm):
    receivable_tk = forms.CharField(disabled=True)
    class Meta:
        model = back_to_back_models.DummyBTBLCs
        fields = '__all__'
        widgets = {
            'date': forms.DateInput(attrs={'type':'date'})
        }
        labels = {
            'value_dollar': "Value Dollar",
            'conversion_rate': "Conversion Rate",
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['receivable_tk'].label = "Receivable Tk"

        if self.instance and self.instance.pk:
            self.fields['receivable_tk'].initial = self.instance.receivable_tk

class DeptAdminDummyBTBLCUpdateForm(forms.ModelForm):
    receivable_tk = forms.CharField(disabled=True)
    class Meta:
        model = back_to_back_models.DummyBTBLCs
        fields = '__all__'
        widgets = {
            'date': forms.DateInput(attrs={'type':'date'})
        }
        labels = {
            'value_dollar': "Value Dollar",
            'conversion_rate': "Conversion Rate",
        }
    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['receivable_tk'].label = "Receivable Tk"

        if self.instance and self.instance.pk:
            self.fields['receivable_tk'].initial = self.instance.receivable_tk

        if self.user_obj.user_type == 'dept_admin':
            self.fields['file'].queryset = files_models.Files.objects.filter(department=self.user_obj.department)

# Update Buying Commission

class AgentCommissionBTBLCUpdateForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.AgentCommissionBTBLCs
        fields = '__all__'
        labels = {
            'file_budget': "File Budget",
            'payment_mode': "Payment Mode"
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['file_budget'].empty_label = "--SELECT--"
        self.fields['payment_mode'].empty_label = "--SELECT--"

    def clean_value(self):
        value = self.cleaned_data.get('value')

        if value < 0:
            raise forms.ValidationError("Value must be Positive")
        elif value == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return value


class DeptAdminAgentCommissionBTBLCUpdateForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.AgentCommissionBTBLCs
        fields = '__all__'
        labels = {
            'file_budget': "File Budget",
            'payment_mode': "Payment Mode"
        }

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['file_budget'].empty_label = "--SELECT--"
        self.fields['payment_mode'].empty_label = "--SELECT--"

        if self.user_obj.user_type == "dept_admin":
            self.fields['file'].queryset = files_models.Files.objects.filter(department=self.user_obj.department)


# Update BTB Payment form

class BTBPaymentUpdateForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        fields = '__all__'
        labels = {
            'btb_lc': "BTB LC",
            'payment_request': "Payment Request",
            'acceptance_date': "Party Acceptance Date",
            'maturity_date': "Maturity Date",
            'payment_date': "Payment Date",
            'bl_date': "BL Date",
            'good_rcv_date': "Good Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'due_date': "Due Date",
            'acceptance_value': "Acceptance Value",
            'maturity_value': "Maturity Value",
            'payment_value': "Payment Value",
        }
        widgets = {
            'acceptance_date': forms.DateInput(attrs={'type':'date'}),
            'maturity_date': forms.DateInput(attrs={'type':'date'}),
            'payment_date': forms.DateInput(attrs={'type':'date'}),
            'bl_date': forms.DateInput(attrs={'type':'date'}),
            'good_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'due_date': forms.DateInput(attrs={'type':'date'}), 
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.none()
        self.fields['btb_lc'].empty_label = "--SELECT--"
        self.fields['payment_request'].empty_label = "--SELECT--"
        self.fields['btb_lc'].disabled = True
        self.fields['payment_request'].disabled = True
        if 'payment_request' in self.data:
            self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.all()


class DeptAdminBTBPaymentUpdateForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        fields = '__all__'
        labels = {
            'btb_lc': "BTB LC",
            'payment_request': "Payment Request",
            'acceptance_date': "Party Acceptance Date",
            'maturity_date': "Maturity Date",
            'payment_date': "Payment Date",
            'bl_date': "BL Date",
            'good_rcv_date': "Good Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'due_date': "Due Date",
            'acceptance_value': "Acceptance Value",
            'maturity_value': "Maturity Value",
            'payment_value': "Payment Value",
        }
        widgets = {
            'acceptance_date': forms.DateInput(attrs={'type':'date'}),
            'maturity_date': forms.DateInput(attrs={'type':'date'}),
            'payment_date': forms.DateInput(attrs={'type':'date'}),
            'bl_date': forms.DateInput(attrs={'type':'date'}),
            'good_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date'}),
            'due_date': forms.DateInput(attrs={'type':'date'}), 
        }

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)
        self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.none()
        self.fields['btb_lc'].empty_label = "--SELECT--"
        self.fields['payment_request'].empty_label = "--SELECT--"
        self.fields['btb_lc'].disabled = True
        self.fields['payment_request'].disabled = True

        if self.instance:
            self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(finance_file__department=self.user_obj.department)
        # if self.user_obj.user_type == 'dept_admin':
        #     if 'payment_request' in self.data:
        #         self.fields['btb_lc'].queryset = back_to_back_models.BTBLCs.objects.filter(finance_file__department=self.user_obj.department)

# Update Cash Payment

class CashPaymentUpdateForm(forms.ModelForm):

    payble_tk = forms.CharField(initial="0", disabled=True)
    value_dollar = forms.FloatField(initial="0", disabled=True)

    class Meta:
        model = back_to_back_models.CashPayments
        fields = '__all__'
        labels = {
            'conversion_rate': "Conversion Rate",
            'payment_mode': "Payment Mode"
        }


    
    def clean_conversion_rate(self):
        conversion_rate = self.cleaned_data.get('conversion_rate')

        if conversion_rate < 0:
            raise forms.ValidationError("Please enter the positive value")
        elif conversion_rate == 0:
            raise forms.ValidationError("Conversion rate must the greater than 0")
        
        return conversion_rate

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['supplier'].empty_label = "--SELECT--"

        self.fields['payble_tk'].label = "Payable Tk"
        self.fields['supplier'].disabled = True
        self.fields['supplier'].required= False
        if self.instance:
            self.fields['payble_tk'].initial = self.instance.value_tk
            self.fields['value_dollar'].initial = self.instance.value_dollar



class DeptAdminCashPaymentUpdateForm(forms.ModelForm):
    payble_tk = forms.CharField(initial="0", disabled=True)
    value_dollar = forms.FloatField(initial="0", disabled=True)

    class Meta:
        model = back_to_back_models.CashPayments
        fields = '__all__'
        labels = {
            'conversion_rate': "Conversion Rate",
            'payment_mode': "Payment Mode"
        }


    
    def clean_conversion_rate(self):
        conversion_rate = self.cleaned_data.get('conversion_rate')

        if conversion_rate < 0:
            raise forms.ValidationError("Please enter the positive value")
        elif conversion_rate == 0:
            raise forms.ValidationError("Conversion rate must the greater than 0")
        
        return conversion_rate

    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)

        super().__init__(*args, **kwargs)

        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['supplier'].disabled = True
        self.fields['supplier'].required= False
        if self.instance:
            self.fields['payble_tk'].initial = self.instance.value_tk
            self.fields['value_dollar'].initial = self.instance.value_dollar
class CashPaymentPIAddForm(forms.ModelForm):


    class Meta:
        model = back_to_back_models.CashPaymentPI
        fields = ('pi',)





    def __init__(self, *args, **kwargs):


        super().__init__(*args, **kwargs)

        self.fields['pi'].empty_label = "--SELECT--"
      
     




class BTBLCPIAddForms(forms.Form):
    pi = forms.ModelChoiceField(queryset=btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True))

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.btb_lc = kwargs.pop('btb_lc', None)
        super().__init__(*args, **kwargs)

        if self.user.is_superuser==True:
            

            btb_opening_requests = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
            req_list = []
            for item in btb_opening_requests:
                if item.file_name!="No file":
                    if item.pi.supplier==self.btb_lc.supplier:
                        req_list.append(item.id)

            self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=req_list)

            
        else:
            try:
                user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=self.user, module__name ='f_nd_b')
                if user_obj.user_type == 'dept_admin':
                
                    btb_opening_requests = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
                    req_list = []
                    for item in btb_opening_requests:
                        if item.file_name!="No file":
                            if item.file_name.department==user_obj.department and item.pi.supplier==self.btb_lc.supplier:
                                req_list.append(item.id)

                    self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=req_list)
                    

                    

            except:
                self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.none()
            
        
        self.fields['pi'].label_from_instance = self.get_custom_label
        self.fields['pi'].empty_label = "--SELECT--"
    
    def get_custom_label(self, obj):
        
        return('File : {} Supplier Name : {} PI Number : {}'.format(obj.file_name,obj.supplier,obj.pi.pi_no))
    


class BTBLCAmendmentPIAddForms(forms.Form):
    pi = forms.ModelChoiceField(queryset=btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True))

    amendment = forms.ModelChoiceField(queryset=back_to_back_models.BTBLCAmendments.objects.all())

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.btb_lc = kwargs.pop('btb_lc', None)
        super().__init__(*args, **kwargs)

        if self.user.is_superuser==True:
            btb_opening_requests = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
            req_list = []
            for item in btb_opening_requests:
                if item.file_name!="No file":
                    if item.pi.supplier==self.btb_lc.supplier:
                        req_list.append(item.id)

            self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=req_list)

            
        else:
            try:
                user_obj = f_nd_b_user_models.AccountAllUsers.objects.get(user=self.user, module__name ='f_nd_b')
                if user_obj.user_type == 'dept_admin':
                
                    btb_opening_requests = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
                    req_list = []
                    for item in btb_opening_requests:
                        if item.file_name!="No file":
                            if item.file_name.department==user_obj.department and item.pi.supplier==self.btb_lc.supplier:
                                req_list.append(item.id)

                    self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.filter(id__in=req_list)
                    

                    

            except:
                self.fields['pi'].queryset = btb_opening_request_models.BtbOpeningRequests.objects.none()
            
        
        self.fields['pi'].label_from_instance = self.get_custom_label
        self.fields['pi'].empty_label = "--SELECT--"
        self.fields['amendment'].empty_label = "--SELECT--"
    
    def get_custom_label(self, obj):
        
        return('File : {} Supplier Name : {} PI Number : {}'.format(obj.file_name,obj.supplier,obj.pi.pi_no))


class FileUploadForm(forms.Form):
    file = forms.FileField()

class BtbPaymentDeleteForm(forms.Form):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
class FnbDocBTBPaymentUpdateForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        exclude=('btb_lc','payment_request','maturity_date','acceptance_date','payment_date','due_date')
        labels = {
            'bl_date': "BL Date",
            'good_rcv_date': "Good Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'acceptance_value': "Acceptance Value",
        }
        widgets = {
            'bl_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'good_rcv_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'doc_rcv_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'acceptance_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 1}),
            'expected_doc_release_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
        }
    def __init__(self, *args, **kwargs):
            payment_request = kwargs.pop('payment_request', None)
            print('payment_request',payment_request)
            super().__init__(*args, **kwargs)

            if payment_request:
                self.fields['acceptance_value'].initial = round(payment_request.payment_consignment_value,2)

class FnbDocApprovalBTBPaymentUpdateForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        exclude=('btb_lc','payment_request','maturity_date','payment_date','due_date','expected_doc_release_date')
        labels = {
            'bl_date': "BL Date",
            'good_rcv_date': "Good Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'acceptance_value': "Acceptance Value",
            'acceptance_date': "Acceptance Date",
        }
        widgets = {
            'bl_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'good_rcv_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'doc_rcv_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'acceptance_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 1}), 
            'acceptance_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['acceptance_date'].required = True 
class FnbDocAcceptanceBTBPaymentUpdateForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        exclude=('btb_lc','payment_request','expected_doc_release_date')
        labels = {
            'bl_date': "BL Date",
            'good_rcv_date': "Good Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'acceptance_value': "Acceptance Value",
            'acceptance_date': "Acceptance Date",
            'maturity_date': "Maturity Date",
            'payment_date': "Payment Date",
            'due_date': "Due Date",
            'is_payment_done':"Payment Done"
        }
        widgets = {

            'bl_date': forms.DateInput(attrs={'type':'date','readonly': 'readonly','class': 'form-control'}),
            'good_rcv_date': forms.DateInput(attrs={'type':'date','readonly': 'readonly','class': 'form-control'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date','readonly': 'readonly','class': 'form-control'}),
            'acceptance_date': forms.DateInput(attrs={'type':'date','readonly': 'readonly','class': 'form-control'}),
            'acceptance_value': forms.NumberInput(attrs={'readonly': 'readonly','class': 'form-control'}),
            'maturity_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
            'payment_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
            'due_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
            'is_payment_done': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'maturity_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'maturity_copy': forms.FileInput(attrs={'class': 'form-control'}),
            'payment_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 1}), 

        }
    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.fields['acceptance_date'].required = True 

class FnbDocArchivedBTBPaymentUpdateForm(forms.ModelForm):
    class Meta:
        model = back_to_back_models.BTBPayments
        exclude = ('btb_lc', 'payment_request','expected_doc_release_date')
        labels = {
            'bl_date': "BL Date",
            'good_rcv_date': "Good Receive Date",
            'doc_rcv_date': "Docs Receive Date",
            'acceptance_value': "Acceptance Value",
            'acceptance_date': "Acceptance Date",
            'maturity_date': "Maturity Date",
            'payment_date': "Payment Date",
            'due_date': "Due Date",
            'is_payment_done': "Payment Done"
        }
        widgets = {
         'bl_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
            'good_rcv_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
            'doc_rcv_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
            'acceptance_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
            'acceptance_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'maturity_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
            'payment_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
            'due_date': forms.DateInput(attrs={'type':'date','class': 'form-control'}),
            'is_payment_done': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'maturity_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'payment_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 1}), 
        }

class oldPaymentMaterialsUpdateForm(forms.ModelForm):
    class Meta:
        model = btb_opening_request_models.BTBPaymentBreakdown
        fields = ['received_qty', 'consignment_value']
        labels = {
            'received_qty': "Received Qty",
            'consignment_value': "Consignment Value"
        }
        widgets = {
            'received_qty': forms.NumberInput(attrs={'min':0.01}),
            'consignment_value': forms.NumberInput(attrs={'min':0.01}),
        }

class AddoldPaymentMaterialsForm(forms.ModelForm):
    pi = forms.ModelMultipleChoiceField(
        queryset = files_models.BacklogPI.objects.none(),
        widget=forms.SelectMultiple(attrs={'class': 'form-control'}),
        required=True,
        label = "PI"
    )
    class Meta:
        model = btb_opening_request_models.BTBPaymentBreakdown
        fields = ['pi']

    def __init__(self, *args, **kwargs):
        lcs_obj = kwargs.pop('lcs_obj', None)
        super().__init__(*args, **kwargs)
        print('lc', lcs_obj)
        if lcs_obj is not None:
            self.fields['pi'].queryset = files_models.BacklogPI.objects.filter(
                id__in=lcs_obj,
                management_status='Approved',
                btb_lc_file_old_pi__isnull=False,
                # btb_payment_pi_request__isnull=True
            )
