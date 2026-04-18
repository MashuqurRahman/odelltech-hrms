from django import forms
from ..models import machine_models, ie_organization_models

class MachineTypesForm(forms.ModelForm):
    class Meta:
        model = machine_models.MachineTypes
        fields = "__all__"

    # def clean_name(self):
    #     name = self.cleaned_data.get('name')
    #     if name is not None:
    #         if machine_models.MachineTypes.objects.filter(name=name).exists():
    #             raise forms.ValidationError("This name already exists.")
    #     return name
            

class MachinesForm(forms.ModelForm):
    class Meta:
        model = machine_models.Machines
        fields = "__all__"
        labels = {
            'production_unit': "Production Unit",
            'buying_date': "Buying Date",
            'warranty_finish_date': "Warranty Finish Date",
            'sl_no': "SL No",
            'buying_price': "Buying Price",
            'machine_code': "Machine Code"
        }
        widgets = {
            'buying_date': forms.DateInput(attrs=({'type': 'date'})),
            'warranty_finish_date': forms.DateInput(attrs=({'type': 'date'})),
            'remarks': forms.Textarea(attrs={
                'rows': 1,
                'cols': 1,
                'placeholder': 'Enter remarks...',
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['production_unit'].empty_label = "--SELECT--"
        self.fields['type'].empty_label = "--SELECT--"
        self.fields['brand'].empty_label = "--SELECT--"

    def clean_warranty_finish_date(self):
        buying_date = self.cleaned_data.get('buying_date')
        warranty_finish_date = self.cleaned_data.get('warranty_finish_date')

        if warranty_finish_date is not None and warranty_finish_date is not None:
            if warranty_finish_date <= buying_date:
                raise forms.ValidationError("Warranty Finish Date must be Grater then Buying Date")
        return warranty_finish_date

class FactoryAdminMachinesForm(forms.ModelForm):
    class Meta:
        model = machine_models.Machines
        fields = "__all__"
        exclude = ('production_unit',)
        labels = {
            'buying_date': "Buying Date",
            'warranty_finish_date': "Warranty Finish Date",
            'sl_no': "SL No",
            'buying_price': "Buying Price",
            'machine_code': "Machine Code"
        }
        widgets = {
            'buying_date': forms.DateInput(attrs=({'type': 'date'})),
            'warranty_finish_date': forms.DateInput(attrs=({'type': 'date'})),
            'remarks': forms.Textarea(attrs={
                'rows': 1,
                'cols': 1,
                'placeholder': 'Enter remarks...',
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['type'].empty_label = "--SELECT--"
        self.fields['brand'].empty_label = "--SELECT--"
    
    def clean_warranty_finish_date(self):
        buying_date = self.cleaned_data.get('buying_date')
        warranty_finish_date = self.cleaned_data.get('warranty_finish_date')

        if warranty_finish_date is not None and warranty_finish_date is not None:
            if warranty_finish_date <= buying_date:
                raise forms.ValidationError("Warranty Finish Date must be Grater then Buying Date")
        return warranty_finish_date

class centralAdminIntraMachineLendingsForm(forms.ModelForm):
    type = forms.ModelChoiceField(queryset=machine_models.MachineTypes.objects.all(), required=False)
    machine = forms.ModelMultipleChoiceField(queryset=machine_models.Machines.objects.all(), required=True)
    class Meta:
        model = machine_models.IntraMachineLendings
        fields = "__all__"
        exclude = ['machine']
        labels = {
            'lended_to': "Lended To",
            'lended_from': "Lended From",
            'rent_per_day': "Rent Per Day",
            'hand_over_date': "Hand Over Date",
            'tentative_return_date': "Tentative Return Date",
            'actual_return_date': "Actual Return Date"
        }
        widgets = {
            'hand_over_date': forms.DateInput(attrs=({'type': 'date'})),
            'tentative_return_date': forms.DateInput(attrs=({'type': 'date'})),
            'actual_return_date': forms.DateInput(attrs=({'type': 'date'}))
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['type'].empty_label = "--SELECT--"
        self.fields['lended_to'].empty_label = "--SELECT--"
        self.fields['lended_from'].empty_label = "--SELECT--"
        self.fields['machine'].empty_label = "--SELECT--"
        self.fields['machine'].queryset = machine_models.Machines.objects.none()
        if 'lended_from' in self.data:
            self.fields['machine'].queryset = machine_models.Machines.objects.all()

class centralAdminUpdateIntraMachineLendingsForm(forms.ModelForm):
    class Meta:
        model = machine_models.IntraMachineLendings
        fields = "__all__"
        exclude = ('lended_from',)
        labels = {
            'lended_to': "Lended To",
            'rent_per_day': "Rent Per Day",
            'hand_over_date': "Hand Over Date",
            'tentative_return_date': "Tentative Return Date",
            'actual_return_date': "Actual Return Date"
        }
        widgets = {
            'hand_over_date': forms.DateInput(attrs=({'type': 'date'})),
            'tentative_return_date': forms.DateInput(attrs=({'type': 'date'})),
            'actual_return_date': forms.DateInput(attrs=({'type': 'date'}))
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lended_to'].empty_label = "--SELECT--"
        # self.fields['lended_from'].empty_label = "--SELECT--"


        # if self.instance and self.instance.pk:
        #     self.fields['lended_from'].initial = self.instance.machine.production_unit
        #     self.fields['type'].initial = self.instance.machine.type
        #     self.fields['machine'].initial = self.instance.machine

from django.core.exceptions import ValidationError
class IntraMachineLendingsForm(forms.ModelForm):
    type = forms.ModelChoiceField(queryset=machine_models.MachineTypes.objects.all(), required=False)
    machine = forms.ModelMultipleChoiceField(queryset=machine_models.Machines.objects.all(), required=True)
    class Meta:
        model = machine_models.IntraMachineLendings
        fields = "__all__"
        exclude = ('lended_from',)
        labels = {
            'lended_to': "Lended To",
            'rent_per_day': "Rent Per Day",
            'hand_over_date': "Hand Over Date",
            'tentative_return_date': "Tentative Return Date",
            'actual_return_date': "Actual Return Date"
        }
        widgets = {
            'hand_over_date': forms.DateInput(attrs=({'type': 'date'})),
            'tentative_return_date': forms.DateInput(attrs=({'type': 'date'})),
            'actual_return_date': forms.DateInput(attrs=({'type': 'date'}))
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['type'].empty_label = "--SELECT--"
        self.fields['lended_to'].empty_label = "--SELECT--"




class UpdateIntraMachineLendingsForm(forms.ModelForm):
    class Meta:
        model = machine_models.IntraMachineLendings
        fields = "__all__"
        exclude = ('lended_from',)
        labels = {
            'lended_to': "Lended To",
            'rent_per_day': "Rent Per Day",
            'hand_over_date': "Hand Over Date",
            'tentative_return_date': "Tentative Return Date",
            'actual_return_date': "Actual Return Date"
        }
        widgets = {
            'hand_over_date': forms.DateInput(attrs=({'type': 'date'})),
            'tentative_return_date': forms.DateInput(attrs=({'type': 'date'})),
            'actual_return_date': forms.DateInput(attrs=({'type': 'date'}))
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lended_to'].empty_label = "--SELECT--"


class IntraMachineForm(forms.ModelForm):
    class Meta:
        model = machine_models.IntraMachine
        fields = ('machine',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['machine'].empty_label = "--SELECT--"
        self.fields['machine'].required = True

class MachineBrandForm(forms.ModelForm):
    class Meta:
        model = machine_models.MachineBrands
        fields = ['name', 'remarks']

class MachineSupplierForm(forms.ModelForm):
    class Meta:
        model = machine_models.MachineSupplier
        fields = '__all__'
        labels = {
            'contact_no': "Contact No",
            'contact_person': "Contact Person",
        }

class MachineRentChartForm(forms.ModelForm):
    class Meta:
        model = machine_models.MachineRentChart
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].empty_label = "--SELECT--"
        
            