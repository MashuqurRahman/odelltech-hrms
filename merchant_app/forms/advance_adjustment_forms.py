from django import forms
from f_nd_b_app.models import files_models
from merchant_app.models import budget_models,export_request_models,style_models,lot_number_models,size_scale_models, sales_contract_models,purchase_order_models
from django.forms import ClearableFileInput
from django.forms import modelformset_factory
from django.forms import inlineformset_factory

from django import forms
from django.forms import modelformset_factory
from merchant_app.models import lot_number_models
from django.utils import timezone
from django.core.validators import MinValueValidator
FNB_STATUS_CHOICES = [
        ('not_submitted', ('Not Submit')),
        ('submitted', ('Submit')),
        # ('approved', ('Approved')),
    ]
FNB_STATUS= [
        ('approved', ('Approved')),
        ('back_to_merchant', ('Back To Merchant')),
    ]
class LotNumberForm(forms.ModelForm):
    adjustment_price = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={"class": "form-control adjustment-price"}),
    )
    total = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={"class": "form-control total-field", "readonly": "readonly"})
    )
    new_unit_price = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={"class": "form-control new-unit-price-field", "readonly": "readonly"})
    )

    class Meta:
        model = lot_number_models.LotNumbers
        fields = ["quantity", "lot_number",]

        widgets = {
            # "purchase_number": forms.TextInput(attrs={"class": "form-control", "readonly": "readonly"}),
            # "shipment_date": forms.DateInput(attrs={"type": "date", "class": "form-control", "readonly": "readonly"}),
            # "fri_date": forms.DateInput(attrs={"type": "date", "class": "form-control", "readonly": "readonly"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "readonly": "readonly"}),
            "lot_number": forms.NumberInput(attrs={"class": "form-control", "readonly": "readonly"}),
            # "value": forms.NumberInput(attrs={"class": "form-control", "readonly": "readonly"}),
        }


LotNumberFormSet = modelformset_factory(
    lot_number_models.LotNumbers,
    form=LotNumberForm,
    extra=0,
    can_delete=False
)

class AdvanceAdjustmentLotEntryForm(forms.Form):
   
    po = forms.ModelMultipleChoiceField(
        queryset=purchase_order_models.PurchaseOrders.objects.all(),
        widget=forms.SelectMultiple(attrs={'class': 'form-control'}),
        label="PO"
    )
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'budget' in self.data:
            try:
                budget_id = int(self.data.get('budget'))
                self.fields['po'].queryset = purchase_order_models.PurchaseOrders.objects.all()
            except (ValueError, TypeError):
                self.fields['po'].queryset = purchase_order_models.PurchaseOrders.objects.none()
class AdvanceAdjustmentForm(forms.Form):
    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all(),
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=False
    )
    budget = forms.ModelChoiceField(
        queryset=budget_models.BudgetNames.objects.all(),
        empty_label="--SELECT--",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    po = forms.ModelMultipleChoiceField(
        queryset=purchase_order_models.PurchaseOrders.objects.none(),
        widget=forms.SelectMultiple(attrs={'class': 'form-control'}),
        label="PO"
    )
    to_be_adjusted = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter amount'}),
        required=True,
        label="Received Amount",
        validators=[MinValueValidator(0.01)]
    )
    adjusted_value = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,

        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': 'readonly',   # makes input readonly
        }),
        label="Adjustment",
        validators=[MinValueValidator(0.01)]
    )
    received_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        initial=timezone.now().date,
        required=True,
        label="Received Date"
    )
    fnb_status = forms.ChoiceField(
        choices=FNB_STATUS_CHOICES,
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="FNB Status"
    )
    remarks=forms.CharField(  
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Remarks"
        )
    till_shipped_adjusted_value = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,

        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': 'readonly',   # makes input readonly
        }),
        label="Till Now Adjustment"
    )
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # When user has selected a file in form data
        if 'file' in self.data:
            try:
                file_id = int(self.data.get('file'))
                self.fields['budget'].queryset = budget_models.BudgetNames.objects.all()
            except (ValueError, TypeError):
                self.fields['budget'].queryset = budget_models.BudgetNames.objects.all()

        # When reloading form with initial values (edit mode)
        elif self.initial.get('file'):
            file_id = (
                self.initial.get('file').id
                if hasattr(self.initial.get('file'), 'id')
                else self.initial.get('file')
            )
            self.fields['budget'].queryset = budget_models.BudgetNames.objects.all()

        # When user has selected a budget in form data
        if 'budget' in self.data:
            try:
                budget_id = int(self.data.get('budget'))
                self.fields['po'].queryset = purchase_order_models.PurchaseOrders.objects.all()
            except (ValueError, TypeError):
                self.fields['po'].queryset = purchase_order_models.PurchaseOrders.objects.none()
class AdvanceAdjustmentDetailsForm(forms.Form):

    to_be_adjusted = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter amount'}),
        required=True,
        label="Received Amount",
        validators=[MinValueValidator(0.01)]
    )
    adjusted_value = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,

        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': 'readonly',   # makes input readonly
        }),
        label="Adjustment($)"
    )
    till_shipped_adjusted_value = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,

        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': 'readonly',   # makes input readonly
        }),
        label="Till Now Adjustment($)"
    )
    received_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        initial=timezone.now().date,
        required=True,
        label="Received Date"
    )
    fnb_status = forms.ChoiceField(
        choices=FNB_STATUS_CHOICES,
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="FNB Status"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        initial_status = self.initial.get("fnb_status")
        if initial_status and initial_status not in dict(FNB_STATUS_CHOICES):
            # Inject missing choice (e.g. "approved") dynamically
            self.fields["fnb_status"].choices = list(FNB_STATUS_CHOICES) + [(initial_status, initial_status.capitalize())]

class AdvanceAdjustmentDetailsFnbForm(forms.Form):

    to_be_adjusted = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter amount','readonly': 'readonly', }),
        required=True,
        label="Received Amount"

    )
    adjusted_value = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,

        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': 'readonly',   # makes input readonly
        }),
        label="Adjustment"
    )
    till_shipped_adjusted_value = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,

        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': 'readonly',   # makes input readonly
        }),
        label="Till Now Adjustment"
    )
    received_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        initial=timezone.now().date,
        required=True,
        label="Received Date"
    )
    fnb_status = forms.ChoiceField(
        choices=FNB_STATUS,
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="FNB Status"
    )
    remarks=forms.CharField(  
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Remarks"
        )