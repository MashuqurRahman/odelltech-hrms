
from django import forms
from ..models import ie_organization_models
from django.utils.translation import gettext_lazy as _
from bootstrap_modal_forms.forms import BSModalModelForm


class MotherOrganizationForm(forms.ModelForm):
    class Meta:
        model = ie_organization_models.MotherOrganizations
        fields = ('__all__')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].label = "Mother Organization"


class SisterOrganizationForm(forms.ModelForm):
    class Meta:
        model = ie_organization_models.SisterOrganizations
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['sister_organization'].label = "Sister Organization"
        
class BranchForm(forms.ModelForm):
    class Meta:
        model = ie_organization_models.ProductionUnits
        fields = '__all__'
        labels = {
            'short_name':"Short Name"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['sister_organization'].label = "Sister Organization"
        
        

        
               
