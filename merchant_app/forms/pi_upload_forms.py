from django import forms
# from . import choices
from merchant_app.models import procurement_models,fabric_models,budget_models,accessory_models,wash_models,supplier_models,pi_upload_models,sales_contract_models,style_models,purchase_order_models, lot_number_models
from django.forms import ModelForm, Textarea
from django.db.models import Sum
from django.forms import formset_factory
from f_nd_b_app.models import files_models
from django.forms import modelformset_factory

STATUS_CHOICES_manager = [
    ('', '--SELECT--'),
    ('submitted', 'Submitted'),
    
]
class SuperUserPiUploadForm(forms.ModelForm):
    budget = forms.ModelMultipleChoiceField(budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved").order_by('-id'))
    booking=forms.ModelMultipleChoiceField(queryset=procurement_models.Bookings.objects.all(),required=True)
    sales_contract=forms.ModelMultipleChoiceField(sales_contract_models.BuyerSalesContracts.objects.all(),required=False)
    documents= forms.FileField(widget=forms.ClearableFileInput(attrs={'multiple': True}))
    class Meta:
        model = pi_upload_models.SupplierPIs
        fields = '__all__'
        # exclude = ('booking_number','created_date','supplier','mother_organization','sister_organization','branch','currency')
        exclude = ('created_date','mother_organization','sister_organization','branch')
        # widgets = {
        #     'supplier_info': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
        #     'remarks': forms.Textarea(attrs={'rows': 1, 'cols': 1})
        # }
        labels = {
            'pi_no' : "PI No",
            'pi_value' : "PI Value",
            'pi_receive_date' : "Receive Date",
            'supplier_type': "Supplier Type",
            'sales_contract': "Sales Contract",
    
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['booking'].queryset = procurement_models.Bookings.objects.none()    
        self.fields['sales_contract'].queryset = sales_contract_models.BuyerSalesContracts.objects.all()
        self.fields['pi_value'].widget.attrs.update({'min': '1.0'})
        self.fields['sales_contract'].label = "Sales Contract"
        self.fields['supplier'].empty_label="--SELECT--"
        self.fields['tenor'].empty_label="--SELECT--"
        self.fields['team'].empty_label="--SELECT--"
        self.fields['pi_no'].required=True
        if 'budget' in self.data:
            # print('a',self.data)
            try:
                budget = int(self.data.get('budget'))
                print('budget',budget)
                self.fields['booking'].queryset = procurement_models.Bookings.objects.filter(budget=budget)  
                # sales_contract_id = sales_contract_models.SalesContractBudgets.objects.filter(budget__id__in=list(budget)).values_list('sales_contract',flat=True)
                # print('sales_contract_id',sales_contract_id)
                # self.fields['sales_contract'].queryset=sales_contract_models.BuyerSalesContracts.objects.all()
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['booking'].queryset = procurement_models.Bookings.objects.all()
                # self.fields['sales_contract'].queryset=sales_contract_models.BuyerSalesContracts.objects.all()



class SuperUserCreateFabricBookingPIForm(forms.ModelForm):
    class Meta:
        model = procurement_models.FabricBookingsSpecification
        fields = '__all__'
        exclude = ('created_date','fabric_booking','fabric_unit','color','description','delivery_date')
        widgets = {
            'quantity': forms.NumberInput(attrs={'min': 0.1, 'step': 0.1}),
        }
    def __init__(self, *args, **kwargs):
        super(SuperUserCreateFabricBookingPIForm, self).__init__(*args, **kwargs)
        self.fields['quantity'].widget.attrs.update({'class': 'form-control'})

        
class SuperUserCreateAccessoryBookingPIForm(forms.ModelForm):
    class Meta:
        model = procurement_models.AccessoryBookingsSpecification
        fields = '__all__'
        exclude = ('created_date','accessory_booking','accessory_unit','color','description','delivery_date')
        widgets = {
            'quantity': forms.NumberInput(attrs={'min': 0.1, 'step': 0.1}),
        }
    def __init__(self, *args, **kwargs):
        super(SuperUserCreateAccessoryBookingPIForm, self).__init__(*args, **kwargs)
        self.fields['quantity'].widget.attrs.update({'class': 'form-control'})
class SuperUserCreateWashBookingPIForm(forms.ModelForm):
    class Meta:
        model = procurement_models.WashBookings
        fields = '__all__'
        exclude = ('created_date','bookings','wash_item','cost_per_unit','description','process','delivery_date')
    def __init__(self, *args, **kwargs):
        super(SuperUserCreateWashBookingPIForm, self).__init__(*args, **kwargs)
        self.fields['quantity'].widget.attrs.update({'class': 'form-control'})

class SuperUserCreatePrintBookingPIForm(forms.ModelForm):
    class Meta:
        model = procurement_models.PrintBookings
        fields = '__all__'
        exclude = ('created_date','bookings','print_item','cost_per_unit','description','process','delivery_date')
    def __init__(self, *args, **kwargs):
        super(SuperUserCreatePrintBookingPIForm, self).__init__(*args, **kwargs)
        self.fields['quantity'].widget.attrs.update({'class': 'form-control'})
class SuperUserCreateEmbroideryBookingPIForm(forms.ModelForm):
    class Meta:
        model = procurement_models.EmbroideryBookings
        fields = '__all__'
        exclude = ('created_date','bookings','embroidery_item','cost_per_unit','description','process','delivery_date')
    def __init__(self, *args, **kwargs):
        super(SuperUserCreateEmbroideryBookingPIForm, self).__init__(*args, **kwargs)
        self.fields['quantity'].widget.attrs.update({'class': 'form-control'})


class BacklogPICreateForm(forms.ModelForm):
    budget = forms.ModelChoiceField(budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_backlog_budget_merchant__isnull=False).order_by('-id'))
    document = forms.FileField(widget=forms.ClearableFileInput(attrs={'multiple': True}), required=True)
    manager_approval_status=forms.ChoiceField(choices=STATUS_CHOICES_manager)
    class Meta:
        model = files_models.BacklogPI
        fields=('budget','supplier','pi_no','tenor','payment_type','remarks','pi_rcv_date','manager_approval_status','material_type','pi_date','pcd_date',)
        labels = {
            'pi_no': "PI No",
            'payment_type': "Payment Type",
            'pi_rcv_date': "PI Receive Date",
            'manager_approval_status': " Manager Submission",
            'material_type': "Material Type",
            'pi_date':"PI Date",
            'pcd_date':"Approximate PCD Date",
        }
        widgets = {
            'remarks': Textarea(attrs={'cols': 1, 'rows': 1}),
            'pi_rcv_date': forms.DateInput(attrs={
                'type': 'date',  # This enables the browser's date picker
                
            }),
            'pi_date': forms.DateInput(attrs={
                'type': 'date',  # This enables the browser's date picker
                
            }),
            'pcd_date': forms.DateInput(attrs={
                'type': 'date',  # This enables the browser's date picker
                
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['tenor'].empty_label = "--SELECT--"
        self.fields['manager_approval_status'].required=False
        self.fields['pi_date'].required=True
        self.fields['pcd_date'].required=True
        self.fields['manager_approval_status'].label = "Manager Submission"

    def clean_pi_no(self):
        pi_no = self.cleaned_data.get('pi_no')
        if files_models.BacklogPI.objects.filter(pi_no=pi_no).exists():
            raise forms.ValidationError("PI No is already exists")
        return pi_no
    def clean_manager_approval_status(self):
        value = self.cleaned_data.get('manager_approval_status')
        if value == 'submitted':
            temp_value='submitted'
        else:
            temp_value='not_submitted'
        return temp_value


class BacklogPIUpdateForm(forms.ModelForm):
    budget = forms.ModelChoiceField(budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",file_backlog_budget_merchant__isnull=False).order_by('-id'))
    document = forms.FileField(widget=forms.ClearableFileInput(attrs={'multiple': True}), required=False)
    manager_approval_status=forms.ChoiceField(choices=STATUS_CHOICES_manager)
    class Meta:
        model = files_models.BacklogPI
        fields=('budget','supplier','pi_no','tenor','payment_type','remarks','pi_rcv_date','manager_approval_status','material_type','pcd_date')
        labels = {
            'pi_no': "PI No",
            'payment_type': "Payment Type",
            'pi_rcv_date': "PI Receive Date",
            'manager_approval_status': "Manager Submission",
            'pcd_date':"Approximate PCD Date",
        }
        widgets = {
            'remarks': Textarea(attrs={'cols': 1, 'rows': 1}),
            'pi_rcv_date': forms.DateInput(attrs={
                'type': 'date',  # This enables the browser's date picker
                
            }),
            'pcd_date': forms.DateInput(attrs={
                'type': 'date',  # This enables the browser's date picker
                
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['budget'].disabled = True
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['tenor'].empty_label = "--SELECT--"
        self.fields['pcd_date'].required=True
        self.fields['manager_approval_status'].required=False
        self.fields['manager_approval_status'].label = "Manager Submission"
     

        
    def clean_manager_approval_status(self):
        value = self.cleaned_data.get('manager_approval_status')
        if value == 'submitted':
            temp_value='submitted'
        else:
            temp_value='not_submitted'
        return temp_value
        
class BacklogPOForm(forms.ModelForm):
    gmt_qty = forms.IntegerField(required=False, label='GMT Quantity')
    class Meta:
        model = budget_models.BudgetPOS
        fields = ('id','purchase_order',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['purchase_order'].required =  False    
    
    def clean_gmt_qty(self):
        gmt_qty = self.cleaned_data.get('gmt_qty')
        purchase_order = self.instance.purchase_order

        if gmt_qty is not None:
            if gmt_qty < 0:
                self.add_error('gmt_qty',"Please enter a positive value.")
            elif gmt_qty == 0:
                self.add_error('gmt_qty',"Value must be greater than 0.")
        
            # if purchase_order is not None:
            #     lot = lot_number_models.LotNumbers.objects.filter(purchase_number=purchase_order).first()
            #     if lot is not None:
            #         if gmt_qty > lot.quantity:
            #             self.add_error('gmt_qty', "Value must be less than PO quantity.")
            #     else:
            #         raise forms.ValidationError("None")

        return gmt_qty

     
          



class BacklogPIBreakdownFnBForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogPIBreakdown
        fields = ('pi_value', 'qty', 'hs_code', 'backlog_budget_costing')
        excludes = ('pi')
        labels = {
            'backlog_budget_costing': "Item",
            'pi_value': "PI Value",
            'qty': "Quantity",
            'hs_code': "HS Code"
        }
    
    def __init__(self, *args, **kwargs):
        budget = kwargs.pop('budget', None)
        super().__init__(*args, **kwargs)
        self.fields['backlog_budget_costing'].empty_label = "--SELECT--"
        self.fields['qty'].required = True
        self.fields['hs_code'].required = True



    # def clean(self):
    #     cleaned_data = super().clean()
    #     pi_value = cleaned_data.get('pi_value')
    #     backlog_budget_costing = cleaned_data.get('backlog_budget_costing')

    #     if pi_value > backlog_budget_costing.costing_value:
    #         self.add_error('pi_value', "PI Value must be less than or equal to Costing Value.")
    #     if pi_value > backlog_budget_costing.balance:
    #         self.add_error('pi_value', "PI Value must be less than or equal to Balance.")
    #     if pi_value == 0:
    #         self.add_error('pi_value', "Value must be greater than 0.")
    #     if pi_value < 0:
    #         self.add_error('pi_value', "Please enter positive value")

    
    # def clean_qty(self):
    #     qty = self.cleaned_data.get('qty')
    #     if qty < 0:
    #         raise forms.ValidationError("Please enter the positive value")
    #     elif qty == 0:
    #         raise forms.ValidationError("Value must be greater than 0")
    #     return qty
class BacklogPIBreakdownForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogPIBreakdown
        fields = ('pi_value', 'qty', 'hs_code', 'backlog_budget_costing')
        excludes = ('pi')
        labels = {
            'backlog_budget_costing': "Item",
            'pi_value': "PI Value",
            'qty': "Quantity",
            'hs_code': "HS Code"
        }
    
    def __init__(self, *args, **kwargs):
        budget = kwargs.pop('budget', None)
        super().__init__(*args, **kwargs)
        self.fields['backlog_budget_costing'].empty_label = "--SELECT--"
        self.fields['qty'].required = True
        self.fields['hs_code'].required = True



    def clean(self):
        cleaned_data = super().clean()
        pi_value = cleaned_data.get('pi_value')
        backlog_budget_costing = cleaned_data.get('backlog_budget_costing')

        if round(pi_value,3) > round(backlog_budget_costing.costing_value,3):
            self.add_error('pi_value', "PI Value must be less than or equal to Costing Value.")
        if round(pi_value,3) > round(backlog_budget_costing.balance,3):
            self.add_error('pi_value', "PI Value must be less than or equal to Balance.")
        if pi_value == 0:
            self.add_error('pi_value', "Value must be greater than 0.")
        if pi_value < 0:
            self.add_error('pi_value', "Please enter positive value")

    
    def clean_qty(self):
        qty = self.cleaned_data.get('qty')
        if qty < 0:
            raise forms.ValidationError("Please enter the positive value")
        elif qty == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return qty
    
    # def clean_backlog_budget_costing(self):
    #     item = self.cleaned_data.get('backlog_budget_costing')
    #     if item:
    #         if files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=item).exists():
    #             raise forms.ValidationError("This item already exists.")
    #     return item

class BacklogPIBreakdownUpdateForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogPIBreakdown
        fields = ('pi_value', 'qty', 'hs_code', 'backlog_budget_costing')
        excludes = ('pi')
        labels = {
            'backlog_budget_costing': "Item",
            'pi_value': "PI Value",
            'qty': "Quantity",
            'hs_code': "HS Code"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['backlog_budget_costing'].disabled = True

    def clean(self):
        cleaned_data = super().clean()
        pi_value = cleaned_data.get('pi_value')
        backlog_budget_costing = cleaned_data.get('backlog_budget_costing')

        if not pi_value or not backlog_budget_costing:
            return cleaned_data  # skip if required data is missing

        # Adjust the balance by adding the old value back
        previous_value = self.instance.pi_value if self.instance and self.instance.pk else 0
        adjusted_balance = backlog_budget_costing.balance + previous_value

        if round(pi_value,3) > round(backlog_budget_costing.costing_value,3):
            self.add_error('pi_value', "PI Value must be less than or equal to Costing Value.")

        if round(pi_value,3) > round(adjusted_balance,3):
            self.add_error('pi_value', f"PI Value must be less than or equal to available balance ({adjusted_balance}).")

        if pi_value == 0:
            self.add_error('pi_value', "Value must be greater than 0.")
        if pi_value < 0:
            self.add_error('pi_value', "Please enter a positive value.")

        return cleaned_data
    
    def clean_qty(self):
        qty = self.cleaned_data.get('qty')
        if qty < 0:
            raise forms.ValidationError("Please enter the positive value")
        elif qty == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return qty
    
class FnBBacklogPIBreakdownUpdateForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogPIBreakdown
        fields = ('pi_value', 'qty', 'hs_code', 'backlog_budget_costing')
        excludes = ('pi')
        labels = {
            'backlog_budget_costing': "Item",
            'pi_value': "PI Value",
            'qty': "Quantity",
            'hs_code': "HS Code"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['backlog_budget_costing'].disabled = True

    # def clean(self):
    #     cleaned_data = super().clean()
    #     pi_value = cleaned_data.get('pi_value')
    #     backlog_budget_costing = cleaned_data.get('backlog_budget_costing')

    #     if not pi_value or not backlog_budget_costing:
    #         return cleaned_data  # skip if required data is missing

    #     # Adjust the balance by adding the old value back
    #     previous_value = self.instance.pi_value if self.instance and self.instance.pk else 0
    #     adjusted_balance = backlog_budget_costing.balance + previous_value

    #     if pi_value > backlog_budget_costing.costing_value:
    #         self.add_error('pi_value', "PI Value must be less than or equal to Costing Value.")

    #     if pi_value > adjusted_balance:
    #         self.add_error('pi_value', f"PI Value must be less than or equal to available balance ({adjusted_balance}).")

    #     if pi_value == 0:
    #         self.add_error('pi_value', "Value must be greater than 0.")
    #     if pi_value < 0:
    #         self.add_error('pi_value', "Please enter a positive value.")

    #     return cleaned_data
    
    # def clean_qty(self):
    #     qty = self.cleaned_data.get('qty')
    #     if qty < 0:
    #         raise forms.ValidationError("Please enter the positive value")
    #     elif qty == 0:
    #         raise forms.ValidationError("Value must be greater than 0")
    #     return qty
    

class BacklogPOSForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogPO
        fields = "__all__"
        labels = {
            'pi': "PI",
            'budgeted_po': "Budgeted PO",
            'gmt_qty': "GMT Quantity"
        }
    def __init__(self, *args, **kwargs):
        budget = kwargs.pop('budget', None)
        super().__init__(*args, **kwargs)
        self.fields['pi'].disabled = True
        self.fields['budgeted_po'].empty_label = "--SELECT--"
        if budget:
            self.fields['budgeted_po'].queryset = budget_models.BudgetPOS.objects.filter(budget_name=budget)

    def clean_gmt_qty(self):
        gmt_qty = self.cleaned_data.get('gmt_qty')
        budgeted_po = self.cleaned_data.get('budgeted_po')
        # if gmt_qty and budgeted_po is not None:
        #     lot = lot_number_models.LotNumbers.objects.filter(purchase_number=budgeted_po.purchase_order).first()
        #     if lot:
        #         if gmt_qty > lot.quantity:
        #             raise forms.ValidationError("Value must be less than PO quantity")
                
        if gmt_qty < 0:
            raise forms.ValidationError("Please enter the positive value")
        elif gmt_qty == 0:
            raise forms.ValidationError("Value must be greater than 0")
        return gmt_qty

class BacklogPOSCreateForm(forms.ModelForm):
    class Meta:
        model = files_models.BacklogPO
        fields = ('budgeted_po', 'gmt_qty',)
        labels = {
            'budgeted_po': "Budgeted PO",
            'gmt_qty': "GMT Quantity"
        }
    def __init__(self, *args, **kwargs):
        budget = kwargs.pop('budget', None)
        super().__init__(*args, **kwargs)
        self.fields['budgeted_po'].empty_label = "--SELECT--"
        self.fields['budgeted_po'].required = True
        self.fields['gmt_qty'].required = True
        if budget:
            self.fields['budgeted_po'].queryset = budget_models.BudgetPOS.objects.filter(budget_name=budget)
    
    def clean_gmt_qty(self):
        gmt_qty = self.cleaned_data.get('gmt_qty')
        budgeted_po = self.cleaned_data.get('budgeted_po')
        # if gmt_qty and budgeted_po is not None:
        #     lot = lot_number_models.LotNumbers.objects.filter(purchase_number=budgeted_po.purchase_order).first()
        #     if lot:
        #         if gmt_qty > lot.quantity:
        #             raise forms.ValidationError("Value must be less than PO quantity")
                
        # if gmt_qty and budgeted_po:
        #     purchase_order = budgeted_po.purchase_order
        #     lot = lot_number_models.LotNumbers.objects.filter(purchase_number=purchase_order).first()
        #     print("lot_qty", lot.quantity)
        #     if lot:
        #         pi_ids = files_models.BacklogPI.objects.values_list('id', flat=True)
        #         existing_qty = files_models.BacklogPO.objects.filter(pi__id__in=list(pi_ids)).exclude(id=self.instance.id).aggregate(total=Sum('gmt_qty'))['total'] or 0

        #         print("total_existing", existing_qty)
        #         new_total = existing_qty + gmt_qty
        #         print("new_total", new_total)
        #         if new_total > lot.quantity:
        #             raise forms.ValidationError("Total GMT Quantity exceeds PO quantity.")

        #         if gmt_qty > lot.quantity:
        #             raise forms.ValidationError("Value must be less than or equal to PO quantity.")

        if gmt_qty is not None:       
            if gmt_qty < 0:
                raise forms.ValidationError("Please enter the positive value")
            elif gmt_qty == 0:
                raise forms.ValidationError("Value must be greater than 0")
        return gmt_qty

MANAGER_APPROVAL_STATUS_CHOICES = [
    ('', '--SELECT--'),
    ('Approved', 'Approved'),
    ('not_submitted', 'Submit Again'),
    
]

class MANAGERStatusForm(forms.Form):
    manager_approval_status = forms.ChoiceField(
        choices=MANAGER_APPROVAL_STATUS_CHOICES,
        label="Manager Approval Status",
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
class MANAGERSBTBpaymenttatusForm(forms.Form):
    manager_approval_status = forms.ChoiceField(
        choices=MANAGER_APPROVAL_STATUS_CHOICES,
        label="Manager Approval Status",
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    manager_comment = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 1,
            'placeholder': 'comment...'
        })
    )

class ManagerApprovalStatusForm(forms.ModelForm):
    manager_approval_status = forms.ChoiceField(
        choices=MANAGER_APPROVAL_STATUS_CHOICES,
        label="Manager Approval Status",
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    class Meta:
        model = files_models.BacklogPI
        fields = ('manager_approval_status', 'manager_comment',)
        widgets = {
            'manager_comment': forms.TextInput(attrs={'class':'form-control','rows': 1, 'cols': 1})
        }

 
submission_status_choice = (
    ('not_submitted', "Not Submitted"),
    ('submitted', "Submitted"),
)