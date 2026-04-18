from django import forms
from ..models import line_list_models

class BranchUserLineListForms(forms.ModelForm):
    class Meta:
        model = line_list_models.Line
        fields = ['name','working_place']
    

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['working_place'].empty_label = "--SELECT--"
        self.fields['working_place'].label = "Line"

    