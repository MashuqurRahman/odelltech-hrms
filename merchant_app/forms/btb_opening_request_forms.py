from django import forms
from merchant_app.models import accessory_models, accessory_unit_models,choices,btb_opening_request_models, pi_upload_models, budget_models, supplier_models
from django.forms import modelformset_factory
from django.db.models import Sum
from f_nd_b_app.models import files_models, back_to_back_models
STATUS_CHOICES_manager = [
    ('', '--SELECT--'),
    ('submitted', 'Submitted'),
    
]
class BTBOpeningRequestForm(forms.ModelForm):
    class Meta:
        model =btb_opening_request_models.BtbOpeningRequests
        fields = ('pi','btb_value','supplier_type','sales_contract',)
        ordering = ['-pi']
    def __init__(self, *args, **kwargs):
        super(BTBOpeningRequestForm,self).__init__(*args, **kwargs)
        self.fields['pi'].label = "PI"
        self.fields['btb_value'].label = "BTB Value"
        self.fields['supplier_type'].label = "Supplier Type"
        self.fields['pi'].empty_label = "--SELECT--"
        self.fields['sales_contract'].empty_label = "--SELECT--"
        self.fields['sales_contract'].label = "Sales Contract"

        self.fields['pi'].queryset = pi_upload_models.SupplierPIs.objects.order_by('-pi_no')

    def clean_pi(self):
        pi = self.cleaned_data.get('pi')

        if btb_opening_request_models.BtbOpeningRequests.objects.filter(pi=pi).exists():
            raise forms.ValidationError("This PI already exists.")

        return pi


    def clean_btb_value(self):
        btb_value = self.cleaned_data.get('btb_value')
        pi = self.cleaned_data.get('pi')

        if pi:
            pi_value = pi.pi_value
            if btb_value <= 0:
                raise forms.ValidationError("BTB Value must be greater than 0.")
            if btb_value > pi_value:
                raise forms.ValidationError("BTB Value cannot be greater than the PI Value.")
        return btb_value


class BTBOpeningRequestUpdateForm(forms.ModelForm):
    class Meta:
        model = btb_opening_request_models.BtbOpeningRequests
        fields = ['btb_value', 'supplier_type','sales_contract']
        labels = {
            'btb_value': "BTB Value",
            'supplier_type': "Supplier Type"
        }
    def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields['sales_contract'].empty_label = "--SELECT--"


class BTBPaymnetRequestForm(forms.ModelForm):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all().order_by('-id'), empty_label="--SELECT--")
    supplier = forms.ModelChoiceField(queryset=supplier_models.Suppliers.objects.all())
    btb_lc = forms.ModelChoiceField(back_to_back_models.BTBLCs.objects.all(), label="BTB LC", empty_label="--SELECT--")
    manager_approval_status=forms.ChoiceField(choices=STATUS_CHOICES_manager)
    pi = forms.ModelMultipleChoiceField(
        queryset=files_models.BacklogPI.objects.all(),
        widget=forms.SelectMultiple(attrs={'class': 'form-control'}),
        label="PI"
    )
    class Meta:
        model =btb_opening_request_models.BtbPaymentRequests
        exclude=('f_nd_b_submission',)
        labels = {
            'manager_approval_status': "Manager Submission",
            'pi': "PI"
        }

        widgets = {
            'product_desprition': forms.Textarea(attrs={'class': 'form-control', 'rows': 1}),
            'receive_qty': forms.Textarea(attrs={'class': 'form-control', 'rows': 1}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['supplier'].empty_label = "--SELECT--"
        self.fields['pi'].empty_label = "--SELECT--"
        self.fields['team'].empty_label = "--SELECT--"
        self.fields['team'].required=True
        self.fields['manager_approval_status'].required=False

    # def clean_pi(self):
    #     pi = self.cleaned_data.get('pi')
    #     if btb_opening_request_models.BtbPaymentRequests.objects.filter(pi=pi).exists():
    #         raise forms.ValidationError("This PI Already Exits!!!")
    #     return pi
        

class BTBPaymnetRequestUpdateForm(forms.ModelForm):
    class Meta:
        model =btb_opening_request_models.BtbPaymentRequests
        fields = '__all__'
        exclude=('opening_request',)

        widgets = {
            'product_desprition': forms.Textarea(attrs={'class': 'form-control', 'rows': 1}),
            'receive_qty': forms.Textarea(attrs={'class': 'form-control', 'rows': 1}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
      

class PaymentRequestBreakdownForm(forms.ModelForm):
    rcv_qty = forms.FloatField(required=False)
    consignment_value = forms.FloatField(required=False)
    class Meta:
        model = files_models.BacklogPIBreakdown
        fields = ('rcv_qty', 'consignment_value',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['id'].required =  False

    # def clean_consignment_value(self):
    #     consignment_value = self.cleaned_data.get('consignment_value')
    #     print('self.instance.balance',self.instance.balance,'consignment_value',consignment_value)
    #     pi_value = self.instance.balance
    #     print('consignment_value',consignment_value)
    #     new_balance=pi_value+consignment_value
    #     if consignment_value and pi_value:
    #         if consignment_value > pi_value:
    #             raise forms.ValidationError("Consignment value must be less than balance")
    #     return consignment_value    
    def clean_consignment_value(self):
        consignment_value = self.cleaned_data.get('consignment_value')
        pi_value = self.instance.balance
        if pi_value is None:
            raise forms.ValidationError("Balance is not available.")

        if consignment_value is None:
            return None  # Let other validators handle this

        if pi_value <= 0:
            self.balance_alert = 'Warning: Your balance is negative.'
        if consignment_value <= 0:
            raise forms.ValidationError("Consignment value must be greater than 0.")
        tolerance = 0.05  # or your acceptable difference
        if consignment_value - pi_value > tolerance:
            self.balance_alert = 'Warning: You are exceeding balance.'
        # if consignment_value > pi_value:
        #     self.balance_alert = 'Warning: You are exceeding balance.'
            #raise forms.ValidationError("Consignment value must be less than or equal to available balance.")

        return consignment_value
class BTBPaymentBreakdownForm(forms.ModelForm):
    hs_code = forms.CharField(disabled=True, label="HS Code", required=False)
    pi_qty = forms.CharField(disabled=True, label="PI Quantity", required=False)
    pi_value = forms.CharField(disabled=True, label="PI Value", required=False)
    balance = forms.CharField(disabled=True, label="Balance", required=False)
    pi = forms.ModelChoiceField(queryset=files_models.BacklogPI.objects.all(), label="PI", empty_label="--SELECT--")
    previous_consignment_obj=None
    class Meta:
        model = btb_opening_request_models.BTBPaymentBreakdown
        fields = ('pi_breakdown', 'received_qty', 'consignment_value')
        exludes = ('payment_request')
        labels = {
            'pi_breakdown': "Item",
            'received_qty': "Received Quantity",
            'consignment_value': "Consignment Value"
        }
    def __init__(self, *args, **kwargs):
        item = kwargs.pop('item', None)
        #self.previous_consignment_obj = kwargs.pop('consignment_obj', None)
        super().__init__(*args, **kwargs)
        payment_pi = btb_opening_request_models.BtbPaymentPIs.objects.filter(payment_request=item).values_list("pi", flat=True)
        lc_obj = back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(payment_pi)).values_list('old_request', flat=True)
        self.fields['pi_breakdown'].empty_label = "--SELECT--"
        #self.fields['pi_breakdown'].queryset = files_models.BacklogPIBreakdown.objects.filter(pi__id__in=list(lc_obj))
        
        self.fields['pi'].queryset = files_models.BacklogPI.objects.filter(id__in=list(lc_obj))

    # def clean_consignment_value(self):
    #     consignment_value = self.cleaned_data.get('consignment_value')
    #     pi_breakdown = self.cleaned_data.get('pi_breakdown')
    #     if consignment_value is not None and pi_breakdown:
    #         pi = pi_breakdown
    #         if consignment_value > pi.balance:
    #             raise forms.ValidationError("Consignment value must be less than  balance")
           
    #     return consignment_value
    def clean_consignment_value(self):
        consignment_value = self.cleaned_data.get('consignment_value')
        pi_breakdown = self.cleaned_data.get('pi_breakdown')


        if consignment_value is not None and pi_breakdown:
            balance = pi_breakdown.balance  # assume this returns a float or Decimal
            if balance is None:
                raise forms.ValidationError("Balance is not available for this PI.")

            # if self.previous_consignment_obj.consignment_value + balance < consignment_value:
            #     self.balance_alert = 'Warning: You are exceeding balance.'
            if consignment_value <= 0:
                raise forms.ValidationError("Consignment value must be greater than 0.")
            tolerance = 0.05 
            if consignment_value - balance > tolerance:
                self.balance_alert = 'Warning: You are exceeding balance.'

        return consignment_value
    # def clean_pi_breakdown(self):
    #     pi_breakdown = self.cleaned_data.get('pi_breakdown')
    #     if pi_breakdown is not None:
    #         if btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown=pi_breakdown).exists():
    #             raise forms.ValidationError("This item already exists.")
    #     return pi_breakdown

    
class BTBPaymentBreakdownUpdateForm(forms.ModelForm):
    hs_code = forms.CharField(disabled=True, label="HS Code", required=False)
    pi_qty = forms.CharField(disabled=True, label="PI Quantity", required=False)
    pi_value = forms.CharField(disabled=True, label="PI Value", required=False)
    balance = forms.CharField(disabled=True, label="Balance", required=False)
    previous_consignment_obj=None
    class Meta:
        model = btb_opening_request_models.BTBPaymentBreakdown
        fields = "__all__"
        exclude = ['payment_request']
        labels = {
            'pi_breakdown': "Item",
            'received_qty': "Received Quantity",
            'consignment_value': "Consignment Value"
        }
    def __init__(self, *args, **kwargs):
        item = kwargs.pop('item', None)
        self.previous_consignment_obj = kwargs.pop('consignment_obj', None)
        super().__init__(*args, **kwargs)
        self.fields['pi_breakdown'].empty_label = "--SELECT--"
        self.fields['pi_breakdown'].queryset = files_models.BacklogPIBreakdown.objects.filter(pi=item)


    def clean(self):
        cleaned_data = super().clean()
        received_qty = cleaned_data.get('received_qty')
        consignment_value = cleaned_data.get('consignment_value')

        if received_qty <= 0:
            self.add_error('received_qty', "Received Quantity must be greater than 0.")
        if consignment_value <= 0:
            self.add_error('consignment_value', "Consignment value must be greater than 0.")
        
        return cleaned_data


    def clean_consignment_value(self):
        consignment_value = self.cleaned_data.get('consignment_value')
        pi_breakdown = self.cleaned_data.get('pi_breakdown')

        if consignment_value is not None and pi_breakdown:
            balance = pi_breakdown.balance  # assume this returns a float or Decimal
            if balance is None:
                raise forms.ValidationError("Balance is not available for this PI.")
        tolerance = 0.05

        available = self.previous_consignment_obj.consignment_value + balance

        if consignment_value - available > tolerance:
            self.balance_alert = 'Warning: You are exceeding balance.'
            # if self.previous_consignment_obj.consignment_value + balance < consignment_value:
            #     self.balance_alert = 'Warning: You are exceeding balance.'
                #raise forms.ValidationError("No available balance for this PI.")
            # if consignment_value <= 0:
            #     raise forms.ValidationError("Consignment value must be greater than 0.")
            # if consignment_value > balance:
            #     raise forms.ValidationError("Consignment value must be less than or equal to the available balance.")

        return consignment_value
    # def clean_consignment_value(self):
    #     consignment_value = self.cleaned_data.get('consignment_value')
    #     pi_breakdown = self.cleaned_data.get('pi_breakdown')
    #     if consignment_value is not None and pi_breakdown:
    #         pi = pi_breakdown

    #         if consignment_value > pi.balance:
    #             raise forms.ValidationError("Consignment value must be less than balance")
           
    #     return consignment_value
    # def clean_consignment_value(self):
    #     consignment_value = self.cleaned_data.get('consignment_value')
    #     pi_breakdown = self.cleaned_data.get('pi_breakdown')
    #     if consignment_value and pi_breakdown:
    #         pi = pi_breakdown.pi
    #         pi_value = pi.pi_value
    #         total_consignment_value = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi=pi).exclude(id=self.instance.id).aggregate(total=Sum('consignment_value'))['total'] or 0
    #         total = total_consignment_value + consignment_value
    #         if consignment_value > pi_value:
    #             raise forms.ValidationError("Consignment value must be less than pi value")
    #         elif total > pi_value:
    #             raise forms.ValidationError("Total consignment value must be less than pi value.")
    #     return consignment_value 


class BTBPaymentDocumentChecklistForm(forms.ModelForm):
    class Meta:
        model = btb_opening_request_models.BTBPaymentDocumentChecklists
        exclude = [
            'payment_request',
            'fnb_bill_of_exchange',
            'fnb_delivery_challan',
            'fnb_mushak',
            'fnb_pi',
            'fnb_btb'
        ]
        widgets = {
            'mdr_bill_of_exchange': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'mdr_delivery_challan': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'mdr_mushak': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'mdr_pi': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'mdr_btb': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }