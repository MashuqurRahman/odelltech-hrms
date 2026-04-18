from django import forms
from ..models import  machine_models,ie_organization_models
  # Update as needed
from . import choicess 
class CentralAdminBarcodeQRcodeGenarationsForm(forms.Form):
    machine_type = forms.ModelChoiceField(
        queryset=machine_models.MachineTypes.objects.all(),
        required=False,
        label="Machine Type",
        empty_label="--SELECT--"
    )

    machine = forms.ModelMultipleChoiceField(
        queryset=machine_models.Machines.objects.all(),
        required=True,
        label="Select Machine(s)"
    )

    production_unit = forms.ModelChoiceField(
        queryset=ie_organization_models.ProductionUnits.objects.all(),
        label="Production Unit",
        required=True,
        empty_label="--SELECT--"
    )

    type = forms.ChoiceField(
        choices=choicess.type,  # e.g., [('qrcode', 'QR Code'), ('barcode', 'Barcode'), ('both', 'Both')]
        required=True,
        label="Scanning Type"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
       
        self.fields['machine'].queryset = machine_models.Machines.objects.none()

        if 'production_unit' in self.data:
            self.fields['machine'].queryset = machine_models.Machines.objects.all()





class FactoryAdminBarcodeQRcodeGenarationsForm(forms.Form):
    machine_type = forms.ModelChoiceField(
        queryset=machine_models.MachineTypes.objects.all(),
        required=False,
        label="Machine Type",
        empty_label="--SELECT--"
    )

    machine = forms.ModelMultipleChoiceField(
        queryset=machine_models.Machines.objects.all(),
        required=True,
        label="Select Machine(s)"
    )

   

    type = forms.ChoiceField(
        choices=choicess.type,  # e.g., [('qrcode', 'QR Code'), ('barcode', 'Barcode'), ('both', 'Both')]
        required=True,
        label="Scanning Type"
    )