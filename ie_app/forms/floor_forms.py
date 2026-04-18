from django import forms

from ..models import floor_models

class floorForm(forms.ModelForm):
    class Meta:
        model = floor_models.Floor
        fields = "__all__"
        labels = {
            'name': "Floor Name"
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['production_unit'].empty_label = "--SELECT--"
        self.fields['production_unit'].label = "Production Unit"
        