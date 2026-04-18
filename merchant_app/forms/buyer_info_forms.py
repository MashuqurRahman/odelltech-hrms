from django import forms
from merchant_app.models import buyer_info_models

class BuyersForm(forms.ModelForm):
    class Meta:
        model = buyer_info_models.Buyers
        fields = "__all__"
        widgets = {
            'address': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'is_active': forms.CheckboxInput()
        }


class BuyerNotifiersForm(forms.ModelForm):
    class Meta:
        model = buyer_info_models.BuyerNotifiers
        fields = "__all__"
        labels = {
            'name': "Notifier Name"
        }
        widgets = {
            'address': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'is_active': forms.CheckboxInput()
        }


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['buyer'].empty_label = "--SELECT--"


class BuyerBanksForm(forms.ModelForm):
    class Meta:
        model = buyer_info_models.BuyerBanks
        fields = "__all__"
        widgets = {
            'address': forms.TextInput(attrs={'rows': 1, 'cols': 1})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['buyer'].empty_label = "--SELECT--"
class AgentForm(forms.ModelForm):
    class Meta:
        model = buyer_info_models.BuyerAgents
        fields = '__all__'
        widgets = {
            'address': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'contact': forms.Textarea(attrs={'rows': 1, 'cols': 1}),
            'is_active': forms.CheckboxInput()
        }

