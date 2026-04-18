from django import forms
from merchant_app.models import proforma_invoice_models, lot_number_models,finance_companies_models
from django.forms import modelformset_factory,formset_factory
class SuperuserProformaInvoiceCreateForm(forms.ModelForm):
    # beneficiary = forms.ModelChoiceField(queryset=finance_companies_models.FinanceCompanies.objects.all())
    class Meta:
        model = proforma_invoice_models.BuyerProformaInvoices
        fields = ('beneficiary','issue_date','buyer_address','buyer_name',)
        # exclude = ('', '', '', '')
        
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)        
        # self.fields['process_details'].required = False
        self.fields['buyer_address'].widget = forms.Textarea(attrs={'rows': 1, 'cols': 1, 'placeholder': 'Enter Buyer Address Here'})

class SuperuserProformaLotCreateForm(forms.ModelForm):
    lot_number = forms.ModelMultipleChoiceField(queryset=lot_number_models.LotNumbers.objects.all())
    
    class Meta:
        model = proforma_invoice_models.BuyerProformaPOs
        fields = '__all__'
        exclude = ('style', 'po_number','lot_number','proforma_invoice',)
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)        
        # self.fields['process_details'].required = False


class SuperuserProformatramsconditionsCreateForm(forms.ModelForm):
    # lot_number = forms.ModelMultipleChoiceField(queryset=lot_number_models.LotNumbers.objects.all())
    class Meta:
        model = proforma_invoice_models.BuyerProformaTermsConditions
        fields = '__all__'
        exclude = ('proforma_invoice',)
        
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)   
        self.fields['conditions'].widget = forms.Textarea(attrs={'rows': 1, 'cols': 12, 'placeholder': 'Enter Conditions Here'})

TramsConditionsCreateFormset = formset_factory(SuperuserProformatramsconditionsCreateForm)