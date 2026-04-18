from django import forms

from ..models import production_request_models
from merchant_app.models import purchase_order_models, lot_number_models

class ProductionRequestsForm(forms.ModelForm):
    pos = forms.ModelMultipleChoiceField(queryset=purchase_order_models.PurchaseOrders.objects.all(), label="POs", required=False)
    lots = forms.ModelMultipleChoiceField(queryset=lot_number_models.LotNumbers.objects.all(), label="Lot Numbers")
    fabrication = forms.CharField(disabled=True, required=False, label="Fabrication")
    items = forms.CharField(disabled=True, required=False, label="Items")
    gmt_order_qty = forms.CharField(disabled=True, required=False, label="GMT Order Quantity")
    smv = forms.CharField(disabled=True, required=False, label="SMV")
    fob = forms.CharField(disabled=True, required=False, label="FOB")
    ttl_qty = forms.CharField(disabled=True, required=False, label="TTL Quantity")
    total_value = forms.CharField(disabled=True, required=False, label="Total Value")
    image = forms.CharField(required=False, widget=forms.HiddenInput(), label="")
    class Meta:
        model = production_request_models.ProductionRequests
        fields = "__all__"
        labels = {
            'submit_status': "Submission Status"
        }
        widgets = {
            'remarks': forms.Textarea(attrs={'rows':1, 'cols': 1}),
            'fab_inhouse_date': forms.DateInput(attrs={'type': 'date'}),
            'pcd_date': forms.DateInput(attrs={'type': 'date'}),
            'delivery_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['style'].empty_label = "--SELECT--"

        def save(self, commit=True):
            instance = super().save(commit=False)
            if self.user:
                instance.created_by = self.user
            if commit:
                instance.save()
            return instance

class ProductionRequestsUpdateForm(forms.ModelForm):
    class Meta:
        model = production_request_models.ProductionRequests
        fields = "__all__"
        exclude = ('submit_status',)
        widgets = {
            'remarks': forms.Textarea(attrs={'rows':1, 'cols': 1}),
            'fab_inhouse_date': forms.DateInput(attrs={'type': 'date'}),
            'pcd_date': forms.DateInput(attrs={'type': 'date'}),
            'delivery_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['style'].empty_label = "--SELECT--"
        self.fields['budget'].disabled = True
        self.fields['style'].disabled = True
        self.fields['style'].required = False
        self.fields['budget'].required = False

        def save(self, commit=True):
            instance = super().save(commit=False)
            if self.user:
                instance.updated_by = self.user
            if commit:
                instance.save()
            return instance
        
class ProductionRequestLotNumberForm(forms.ModelForm):
    pos = forms.ModelMultipleChoiceField(queryset=purchase_order_models.PurchaseOrders.objects.all(), label="POs", required=False)
    lots = forms.ModelMultipleChoiceField(queryset=lot_number_models.LotNumbers.objects.all(), label="Lot Numbers")
    class Meta:
        model = production_request_models.ProductionRequestLots
        exclude = ('production_request',)
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lot_number'].empty_label = "--SELECT--"
        self.fields['lot_number'].required = False

