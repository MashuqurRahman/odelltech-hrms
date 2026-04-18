from django import forms
# from . import choices
from merchant_app.models import procurement_models,fabric_models,budget_models,accessory_models,wash_models,supplier_models,print_models,embroidery_models,sales_contract_models,style_models,purchase_order_models,merchant_team_user_models, merchant_team_models,buyer_info_models
from django.forms import ModelForm, Textarea
from django.forms import formset_factory


class SaleContractForm(forms.ModelForm):
    budget=forms.ModelChoiceField(queryset=budget_models.BudgetNames.objects.all().order_by('-id'))
    style=forms.ModelMultipleChoiceField(queryset=style_models.Styles.objects.all())
    po=forms.ModelMultipleChoiceField(queryset=purchase_order_models.PurchaseOrders.objects.all())
    total_value=forms.FloatField(min_value=1, error_messages={
        'min_value': 'Value must be greater than 0.'
    })
    class Meta:
        model = sales_contract_models.BuyerSalesContracts
        fields = ['style','po','budget','total_value','sales_contract_no','team','delivery_terms','payment_terms','lc_ship_date','lc_experty_date','lc_issuing_bank','export_date',]
        labels = {
            'delivery_terms': "Delivery Terms",
            'payment_terms': "Payment Terms",
            'lc_ship_date': "LC Shipment Date",
            'lc_experty_date': "LC Expire Date",
            'lc_issuing_bank': "L/C Issuing Bank",
            'export_date': "Export Date",
        }
        widgets = {
            'lc_ship_date': forms.DateInput(attrs=({'type':'date'})),
            'lc_experty_date': forms.DateInput(attrs=({'type':'date'})),
            'export_date': forms.DateInput(attrs=({'type':'date'}))
        }
        # exclude = ('created_date',)

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['budget'].queryset = budget_models.BudgetNames.objects.all()
        # self.fields['lc_issuing_bank'].queryset =buyer_info_models.BuyerBanks.objects.none()
        self.fields['budget'].empty_label="--SELECT--"
        self.fields['lc_issuing_bank'].empty_label="--SELECT--"
        self.fields['team'].empty_label="--SELECT--"
        self.fields['payment_terms'].empty_label="--SELECT--"

        self.fields['sales_contract_no'].label="Sales Contract No"
        self.fields['po'].label="PO"
        self.fields['total_value'].label="Total Value"
        self.fields['delivery_terms'].required = True
        self.fields['payment_terms'].required = True   
        self.fields['lc_ship_date'].required = True   
        self.fields['lc_experty_date'].required = True   

        if user and user.marchant_user_type == 'merchant_team_regular_user':
            self.fields['team'].required = True
            teams = merchant_team_user_models.MerchantTeamsUsers.objects.filter(user=user).values_list('team', flat=True)
            self.fields['team'].queryset = merchant_team_models.MerchantTeams.objects.filter(id__in=teams)


        if 'budget' in self.data and 'style' in self.data :
            try:
                budget = int(self.data.getlist('budget'))
                style_id_list=budget_models.Budgets.objects.filter(budget_name__id__in=list(budget)).values_list('style',flat=True)
                self.fields['style'].queryset = style_models.Styles.objects.filter(id__in=list(style_id_list))
              
                style_id = (self.data.getlist('style'))
                self.fields['po'].queryset = purchase_order_models.PurchaseOrders.objects.filter(style__id__in=list(style_id))          
                    
                 
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['item'].queryset = fabric_models.FabricMaterials.objects.all()

    def clean_lc_experty_date(self):
        lc_ship_date = self.cleaned_data.get('lc_ship_date')
        lc_experty_date = self.cleaned_data.get('lc_experty_date')
        if lc_ship_date and lc_experty_date:
            if lc_ship_date > lc_experty_date:
                raise forms.ValidationError("Experty Date must be greater than Shipment Date.")
        return lc_experty_date


class UpdateSalesContract(forms.ModelForm):
    class Meta:
        model = sales_contract_models.BuyerSalesContracts
        fields = ('sales_contract_no', 'delivery_terms','total_value','payment_terms','lc_ship_date','lc_experty_date','export_date','lc_issuing_bank',)
        labels = {
            'sales_contract_no': "Sales Contract No",
            'delivery_terms': "Delivery Terms",
            'total_value': "Total Value",
            'payment_terms': "Payment Terms",
            'lc_ship_date': "LC Shipment Date",
            'lc_experty_date': "LC Expire Date",
            'export_date': "Export Date",
            'lc_issuing_bank': "L/C Issuing Bank"
        }
        widgets = {
            'lc_ship_date': forms.TextInput(attrs=({'type':'date'})),
            'lc_experty_date': forms.TextInput(attrs=({'type':'date'})),
            'export_date': forms.TextInput(attrs=({'type':'date'})),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lc_issuing_bank'].empty_label = "--SELECT--"


docment_type=(
    ('', '--SELECT--'),
    ('LC',"LC"),
    ('SC',"SC")
)

class SalecontractCreateForm(forms.ModelForm):
    document_type=forms.ChoiceField(choices=docment_type)
    class Meta:
        model = sales_contract_models.SalesContractDocuments
        fields = ('document_type', 'document_no', 'terms_condition','documnent')
        exclude = ('document_type',)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control','rows': 1, 'cols': 1,})
        self.fields['document_type'].label = "Document Type"
        self.fields['document_no'].label = "Document No"
        self.fields['documnent'].label = "Document"
        self.fields['terms_condition'].label = "Terms & Conditions"
        self.fields['terms_condition'].required = True
        self.fields['document_type'].required = True
        self.fields['document_no'].required = True

        self.fields['documnent'].required = True


SaleContactDocumentFormset = formset_factory(SalecontractCreateForm)

class SalecontractCreatePOForm(forms.ModelForm):
    class Meta:
        model = sales_contract_models.SalesContractPOs
        fields = ['po',]
        exclude = ('sales_contract',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['po'].label = "PO"
        self.fields['po'].empty_label = "--SELECT--"

    def clean_po(self):
        po = self.cleaned_data['po']
        if sales_contract_models.SalesContractPOs.objects.filter(po=po).exists():  # Example logic
            raise forms.ValidationError("Sales Contract This PO Already Exist.")
        return po