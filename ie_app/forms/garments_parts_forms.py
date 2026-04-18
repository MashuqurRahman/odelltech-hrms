from django import forms
from ..models import garments_parts_models

class GarmentsPartsForms(forms.ModelForm):
    class Meta:
        model = garments_parts_models.GarmentsParts
        fields = ('__all__')