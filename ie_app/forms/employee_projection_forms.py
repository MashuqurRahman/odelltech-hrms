from django import forms
from ..models import user_management_models
from django.utils.translation import gettext_lazy as _
from bootstrap_modal_forms.forms import BSModalModelForm
from mother_organization_app.models import branch_models
from mother_organization_app.models import combined_branch_models
class SuperUserProjectionForm(forms.ModelForm):
    class Meta:
        model = user_management_models.IEUsers
        fields = ('production_unit',)
        

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['production_unit'].required=True
        self.fields['production_unit'].label = "Production Unit"
        self.fields['production_unit'].empty_label = "--SELECT--"

class CentralmanagementProjectionForm(forms.ModelForm):
    class Meta:
        model = combined_branch_models.CombinedBranches
        fields = ('parent_branch',)
        

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['parent_branch'].required=True
        self.fields['parent_branch'].label = "Branch"
        self.fields['parent_branch'].empty_label = "--SELECT--"
        self.fields['parent_branch'].queryset = branch_models.Branches.objects.filter(is_central_management= True)