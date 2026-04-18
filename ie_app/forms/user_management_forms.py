from django import forms
from ..models import user_management_models,line_models
from django.utils.translation import gettext_lazy as _
from bootstrap_modal_forms.forms import BSModalModelForm


class MotherAdminForm(forms.ModelForm):
    class Meta:
        model = user_management_models.IEUsers
        fields = ('user','mother_organization',)
        exclude=('sister_organization','branch','user_type',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['mother_organization'].required=True

class SisterAdminForm(forms.ModelForm):
    class Meta:
        model = user_management_models.IEUsers
        fields = ('user','mother_organization','sister_organization',)
        exclude=('branch','user_type',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].required=True
        self.fields['sister_organization'].required=True
class BranchAdminForm(forms.ModelForm):
    class Meta:
        model = user_management_models.IEUsers
        fields = ('user','production_unit','user_type','line')
        

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['mother_organization'].empty_label = "--SELECT--"
        # self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['production_unit'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        # self.fields['floor'].empty_label = "--SELECT--"
        self.fields['line'].empty_label = "--SELECT--"
        # self.fields['mother_organization'].label = "Mother Organization"
        self.fields['user_type'].label = "User Type"
        # self.fields['sister_organization'].label = "Sister Organization"
        # self.fields['mother_organization'].required=True
        # self.fields['sister_organization'].required=True
        self.fields['production_unit'].required=True
        self.fields['production_unit'].label = "Production Unit"
        if 'production_unit' in self.data:
            
            try:
                self.fields['line'].queryset = line_models.Lines.objects.all()
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
            self.fields['line'].queryset = line_models.Lines.objects.all()