from django import forms
from ..models import destination_port_and_country_models

class DestinationPortForms(forms.ModelForm):
    class Meta:
        model = destination_port_and_country_models.DestinationPort
        fields = '__all__'


class DestinationCountryForms(forms.ModelForm):
    class Meta:
        model = destination_port_and_country_models.DestinationCountry
        fields = '__all__'