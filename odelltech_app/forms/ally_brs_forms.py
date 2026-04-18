# forms.py
from django import forms
from odelltech_app.models import ally_brs_models
class AllyBRSForm(forms.ModelForm):
    class Meta:
        model = ally_brs_models.AllyBRS
        fields = ['module', 'sub_module', 'master_brs']
