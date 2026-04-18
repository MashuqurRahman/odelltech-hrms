from django import forms

from ..models import combined_branch_models

class CombinedBranchForm(forms.ModelForm):
    class Meta:
        model = combined_branch_models.CombinedBranches
        fields = "__all__"
        labels = {
            'combined_brach': "Combined Branch",
            'parent_branch': "Parent Branch"
        }

    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['combined_brach'].empty_label = "--SELECT--"
        self.fields['parent_branch'].empty_label = "--SELECT--"