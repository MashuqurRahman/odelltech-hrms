from django import forms
from f_nd_b_app.models import advance_payment_receiving_models

class FDBCForm(forms.ModelForm):
    class Meta:
        model = advance_payment_receiving_models.FDBC
        fields = ['fdbc']

class FDBCIndexFilterForm(forms.Form):
    fdbc = forms.ModelChoiceField(queryset=advance_payment_receiving_models.FDBC.objects.all())
