from django import forms
# from . import choices
from merchant_app.models import procurement_models,fabric_models,budget_models,accessory_models,wash_models,supplier_models,print_models,embroidery_models
from django.forms import ModelForm, Textarea
from django.forms import formset_factory
from ..models import purchase_order_models

class SuperUserFabricBookingsForm(forms.ModelForm):
    # budget = forms.ModelChoiceField(budget_models.BudgetNames.objects.filter(budget_approval_status = 'Approved'))
    budget = forms.ModelChoiceField(budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved").order_by('-id'))
    fabric=forms.ModelMultipleChoiceField(queryset=fabric_models.ConsolidatedFabricBudgets.objects.all(),required=False)
    accessory=forms.ModelMultipleChoiceField(queryset=accessory_models.ConsolidatedAccessoryBudgets.objects.all(),required=False)
    wash=forms.ModelMultipleChoiceField(queryset=wash_models.ConsolidatedWashBudgets.objects.all(),required=False)
    print=forms.ModelMultipleChoiceField(queryset=print_models.ConsolidatedPrintBudget.objects.all(),required=False)
    embroidery=forms.ModelMultipleChoiceField(queryset=embroidery_models.ConsolidatedEmbroideryBudgets.objects.all(),required=False)
    # budget = forms.ModelChoiceField(budget_models.BudgetNames.objects.all())
    # item= forms.IntegerField()
    # material_item=forms.ChoiceField()
    # item_fabric = forms.ModelChoiceField(fabric_models.Fabrics.objects.none())
    # remarks= forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 1,}))
    # unit=forms.ModelChoiceField(queryset=unit_models.FabricUnits.objects.all())
    # currancy = forms.ModelChoiceField(queryset=procurement_models.CurrancyExchanges.objects.all())
    # material_type =forms.ChoiceField(choices = choices_material_type,)
    # description= forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 1,}))
    class Meta:
        model = procurement_models.Bookings
        fields = '__all__'
        exclude = ('created_date','mother_organization','sister_organization','branch','currency')
        widgets = {
            'supplier_info': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'remarks': forms.Textarea(attrs={'rows': 1, 'cols': 1})
        }
        labels = {
            'btb_supplier' : "BTB Supplier",
            'original_supplier' : "Original Supplier",
            'supplier_origin' : "Supplier Origin",
            'pi_address' : "PI Address",
            'pi_address' : "PI Address",
    
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['item'].empty_label = "--SELECT--"
        # self.fields['item'].empty_label = "--SELECT--"
        # self.fields['item'].empty_label = "--SELECT--"
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['btb_supplier'].empty_label = "--SELECT--"
        self.fields['original_supplier'].empty_label = "--SELECT--"
        self.fields['original_supplier'].required=True
        # self.fields['cost_per_unit'].empty_label = "--SELECT--"
        self.fields['pi_address'].empty_label = "--SELECT--"
        self.fields['warehouse'].empty_label = "--SELECT--"
        self.fields['team'].empty_label = "--SELECT--"
        self.fields['supplier_info'].label = 'Supplier Contact'
        self.fields['btb_supplier'].queryset=supplier_models.Suppliers.objects.all()
        self.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved").order_by('-id')
        # self.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(budget_submit_status="Approved").order_by('-id')

        self.fields['fabric'].queryset = fabric_models.ConsolidatedFabricBudgets.objects.none() 
        self.fields['accessory'].queryset = accessory_models.ConsolidatedAccessoryBudgets.objects.none()     
        self.fields['wash'].queryset = wash_models.ConsolidatedWashBudgets.objects.none()      
        self.fields['print'].queryset=print_models.ConsolidatedPrintBudget.objects.none()   
        self.fields['embroidery'].queryset=embroidery_models.ConsolidatedEmbroideryBudgets.objects.none()   
       
        if 'budget' in self.data:
            # print('a',self.data)
            try:
                budget = int(self.data.get('budget'))
                print('budget',budget)
       
                self.fields['fabric'].queryset = fabric_models.ConsolidatedFabricBudgets.objects.all()
       
                self.fields['accessory'].queryset = accessory_models.ConsolidatedAccessoryBudgets.objects.all() 
           
              
                self.fields['wash'].queryset = wash_models.ConsolidatedWashBudgets.objects.all()    
                self.fields['print'].queryset=print_models.ConsolidatedPrintBudget.objects.all()   
                self.fields['embroidery'].queryset=embroidery_models.ConsolidatedEmbroideryBudgets.objects.all()
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['item'].queryset = fabric_models.FabricMaterials.objects.all()


class SuperUserCreateFabricBookingSpecificationsForm(forms.ModelForm):
    description = forms.CharField(
        required=True, 
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 1, 'cols': 1})
    )
    delivery_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    color = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    quantity = forms.FloatField(
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

    
    class Meta:
        model = procurement_models.FabricBookingsSpecification
        fields = '__all__'
        exclude = ('created_date','fabric_booking','fabric_unit')


class SuperUserCreateFabricBookForm(forms.ModelForm):
    cost_per_unit = forms.FloatField(
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    class Meta:
        model = procurement_models.FabricBookings
        fields = '__all__'
        exclude = ('created_date','bookings','fabric_item')


class SuperUserCreateAccessoryBookingSpecificationsForm(forms.ModelForm):
    description = forms.CharField(
        required=True, 
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 1, 'cols': 1})
    )
    delivery_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    color = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    quantity = forms.FloatField(
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = procurement_models.AccessoryBookingsSpecification
        fields = '__all__'
        exclude = ('created_date','accessory_booking','accessory_unit')
        widgets = {
            'supplier_info': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'remarks': forms.Textarea(attrs={'rows': 1, 'cols': 1})
        }
class SuperUserCreateAccessoryBookForm(forms.ModelForm):
    cost_per_unit = forms.FloatField(
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    class Meta:
        model = procurement_models.AccessoryBookings
        fields = '__all__'
        exclude = ('created_date','bookings','accessory_item')

class SuperUserCreateWashBookForm(forms.ModelForm):
    description = forms.CharField(
        required=True, 
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 1, 'cols': 1})
    )
    delivery_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    process = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    quantity = forms.FloatField(
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    cost_per_unit = forms.FloatField(
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    class Meta:
        model = procurement_models.WashBookings
        fields = '__all__'
        exclude = ('created_date','bookings','wash_item')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'process': forms.TextInput(attrs={'required': 'required'}),
            'quantity': forms.TextInput(attrs={'required': 'required'}),
            'delivery_date': forms.TextInput(attrs={'required': 'required'}),
            'cost_per_unit': forms.TextInput(attrs={'required': 'required'}),
        }
class SuperUserCreatePrintBookForm(forms.ModelForm):
    description= forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 1,'col':2,'class': 'form-control'}))
    class Meta:
        model = procurement_models.PrintBookings
        fields = '__all__'
        exclude = ('created_date','bookings','print_item')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 1, 'cols': 1,'class': 'form-control'}),
            'process': forms.TextInput(attrs={'required': 'required','class': 'form-control'}),
            'quantity': forms.TextInput(attrs={'required': 'required','class': 'form-control'}),
            'delivery_date': forms.TextInput(attrs={'required': 'required','class': 'form-control'}),
            'cost_per_unit': forms.TextInput(attrs={'required': 'required','class': 'form-control'}),
        }
class SuperUserCreateEmbroideryBookForm(forms.ModelForm):
    description= forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 1,'col':2,'class': 'form-control'}))
    class Meta:
        model = procurement_models.EmbroideryBookings
        fields = '__all__'
        exclude = ('created_date','bookings','embroidery_item')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 1, 'cols': 1 ,'class': 'form-control'}),
            'process': forms.TextInput(attrs={'required': 'required','class': 'form-control'}),
            'quantity': forms.TextInput(attrs={'required': 'required','class': 'form-control'}),
            'delivery_date': forms.TextInput(attrs={'required': 'required','class': 'form-control'}),
            'cost_per_unit': forms.TextInput(attrs={'required': 'required','class': 'form-control'}),
        }
# SuperUserCreateBookingSpecificationsFormSet = formset_factory(SuperUserCreateBookingSpecificationsForm)


# # class SuperUserFabricBookingsCostPerUnitForm(forms.ModelForm):
# #     class Meta:
# #         model = procurement_models.Bookings
# #         fields = ('cost_per_unit',)
# #         exclude = ('booking_number','created_date','budget','item','item','item','currency','pi_address','warehouse','team')



# payment_request_choices = (
#     ('', '--SELECT--'),

#     ('btb', 'Request For BTB Opening'),
#     # ('cash', 'Request For Cash Payment')
# )
# class ProcurementSubmissionForm(forms.Form):
#     payment_request = forms.ChoiceField(choices=payment_request_choices,label="Raise Payment Request",error_messages={
#             'required': 'Please select a request.',
#         })


class BookingPOsForm(forms.ModelForm): #used in modelformset
    booking_qty = forms.IntegerField()
    

    class Meta:
        model = purchase_order_models.PurchaseOrders
        fields  = ('id',)

    def __init__(self, *args, **kwargs):
        super(BookingPOsForm, self).__init__(*args, **kwargs)
       

        if self.instance and self.instance.pk:
                # self.fields['required_qty'].initial = self.instance.total_uses
                self.fields['booking_qty'].initial = self.instance.booking_balance
                
class BookingPOCreateForm(forms.ModelForm):
    class Meta:
        model = procurement_models.BookingPOs
        fields = '__all__'
        exclude=('booking',)

    def __init__(self, *args, **kwargs):
      
        super().__init__(*args, **kwargs)

        self.fields['booked_qty'].label="Booking Qty"
        self.fields['po'].label="PO"
        self.fields['po'].empty_label="--SELECT--"

        self.fields['po'].label_from_instance = self.get_custom_label

    def get_custom_label(self, obj):
        
        return('PO : {}, PO Qty : {}, Balance {}'.format(obj.purchase_order_number,obj.po_qty,obj.booking_balance))
   



