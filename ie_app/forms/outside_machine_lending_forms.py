from django import forms

from ..models import outside_machine_lending_models, machine_models

class OutsideLendToOthersCreateForm(forms.ModelForm):
    type = forms.ModelChoiceField(queryset=machine_models.MachineTypes.objects.all(), required=False)
    machine = forms.ModelMultipleChoiceField(queryset=machine_models.Machines.objects.all(), required=True)
    class Meta:
        model = outside_machine_lending_models.OutsideMachineLendings
        fields = "__all__"
        exclude = ('lended_to', 'lend_from_others',)
        labels = {
            'lended_from': "Lended From",
            'lend_to_others': "Lended To Others",
            'rent_per_day': "Rent Per Day",
            'hand_over_date': "Hand Over Date",
            'tentative_return_date': "Tentative Return Date",
            'actual_return_date': "Actual Return Date",
            'terms_conditions': "Terms & Conditions",
        }
        widgets = {
            'hand_over_date': forms.DateInput(attrs=({'type':'date'})),
            'tentative_return_date': forms.DateInput(attrs=({'type':'date'})),
            'actual_return_date': forms.DateInput(attrs=({'type':'date'})),
            'terms_conditions': forms.Textarea(attrs=({'rows':1, 'cols':1})),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lended_from'].empty_label = "--SELECT--"
        self.fields['type'].empty_label = "--SELECT--"
        self.fields['lended_from'].required = True
        self.fields['lend_to_others'].required = True
        self.fields['rent_per_day'].required = True
        self.fields['machine'].queryset = machine_models.Machines.objects.none()
        if 'lended_from' in self.data:
            self.fields['machine'].queryset = machine_models.Machines.objects.all()

class OutsideLendToOthersUpdateForm(forms.ModelForm):
    class Meta:
        model = outside_machine_lending_models.OutsideMachineLendings
        fields = "__all__"
        exclude = ('lended_to', 'lended_from', 'lend_from_others',)
        labels = {
            'lend_to_others': "Lended To Others",
            'rent_per_day': "Rent Per Day",
            'hand_over_date': "Hand Over Date",
            'tentative_return_date': "Tentative Return Date",
            'actual_return_date': "Actual Return Date",
            'terms_conditions': "Terms & Conditions",
        }
        widgets = {
            'hand_over_date': forms.DateInput(attrs=({'type':'date'})),
            'tentative_return_date': forms.DateInput(attrs=({'type':'date'})),
            'actual_return_date': forms.DateInput(attrs=({'type':'date'})),
            'terms_conditions': forms.Textarea(attrs=({'rows':1, 'cols':1})),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lend_to_others'].required = True
        self.fields['rent_per_day'].required = True

class FactoryAdminOutsideLendToOthersUpdateForm(forms.ModelForm):
    type = forms.ModelChoiceField(queryset=machine_models.MachineTypes.objects.all(), required=False)
    machine = forms.ModelMultipleChoiceField(queryset=machine_models.Machines.objects.all(), required=True)
    class Meta:
        model = outside_machine_lending_models.OutsideMachineLendings
        fields = "__all__"
        exclude = ('lended_to', 'lended_from', 'lend_from_others',)
        labels = {
            'lend_to_others': "Lended To Others",
            'rent_per_day': "Rent Per Day",
            'hand_over_date': "Hand Over Date",
            'tentative_return_date': "Tentative Return Date",
            'actual_return_date': "Actual Return Date",
            'terms_conditions': "Terms & Conditions",
        }
        widgets = {
            'hand_over_date': forms.DateInput(attrs=({'type':'date'})),
            'tentative_return_date': forms.DateInput(attrs=({'type':'date'})),
            'actual_return_date': forms.DateInput(attrs=({'type':'date'})),
            'terms_conditions': forms.Textarea(attrs=({'rows':1, 'cols':1})),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lend_to_others'].required = True
        self.fields['type'].empty_label = "--SELECT--"
        self.fields['rent_per_day'].required = True
        self.fields['machine'].queryset = machine_models.Machines.objects.none()
        if 'lended_from' in self.data:
            self.fields['machine'].queryset = machine_models.Machines.objects.all()

class OutsidemachiesForm(forms.ModelForm):
    class Meta:
        model = outside_machine_lending_models.Outsidemachies
        fields = ('machine',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['machine'].empty_label = "--SELECT--"
        self.fields['machine'].required = True


class OutsideMachineLendingForm(forms.ModelForm):
    class Meta:
        model = outside_machine_lending_models.OutsideMachineLendings
        fields = [
            'lended_to', 'lend_to_others', 'lend_from_others', 'rent_per_day',
            'hand_over_date', 'tentative_return_date', 'actual_return_date',
            'terms_conditions'
        ]
        labels = {
            'lended_to': "Lended To", 
            'lend_from_others': "Lend From Others", 
            'rent_per_day': "Rent Per Day",
            'hand_over_date': "Hand Over Date", 
            'tentative_return_date': "Tentative Return Date", 
            'actual_return_date': "Actual Return Date",
            'terms_conditions': "Terms & Conditions"
        }
        widgets = {
            'hand_over_date': forms.DateInput(attrs={'type': 'date'}),
            'tentative_return_date': forms.DateInput(attrs={'type': 'date'}),
            'actual_return_date': forms.DateInput(attrs={'type': 'date'}),
            'terms_conditions': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 1,
                'cols': 1,
            }),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lended_to'].required = True
        self.fields['lend_from_others'].required = True
        self.fields['rent_per_day'].required = True
        self.fields['lended_to'].empty_label =  "--SELECT--"
class FactoryAdminOutsideMachineLendingForm(forms.ModelForm):
    class Meta:
        model = outside_machine_lending_models.OutsideMachineLendings
        fields = [
            'lend_from_others', 'rent_per_day',
            'hand_over_date', 'tentative_return_date', 'actual_return_date',
            'terms_conditions'
        ]
        labels = {
            'lend_from_others': "Lend From Others", 
            'rent_per_day': "Rent Per Day",
            'hand_over_date': "Hand Over Date", 
            'tentative_return_date': "Tentative Return Date", 
            'actual_return_date': "Actual Return Date",
            'terms_conditions': "Terms & Conditions"
        }
        widgets = {
            'hand_over_date': forms.DateInput(attrs={'type': 'date'}),
            'tentative_return_date': forms.DateInput(attrs={'type': 'date'}),
            'actual_return_date': forms.DateInput(attrs={'type': 'date'}),
            'terms_conditions': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 1,
                'cols': 1,
            }),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lend_from_others'].required = True
class MachineForm(forms.Form):
    machine_code = forms.IntegerField(label="Machine Code",  widget=forms.NumberInput(attrs={'class': 'form-control'}),required=True)
    type = forms.ModelChoiceField(queryset=machine_models.MachineTypes.objects.all(), widget=forms.Select(attrs={'class': 'form-control machine-type-select'}), empty_label= "--SELECT--",required=True)

