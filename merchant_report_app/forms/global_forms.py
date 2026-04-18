from django import forms
from django.forms import formset_factory
from merchant_app.models import style_models



class OrderCheckListReportForm(forms.Form):
    style=forms.ModelChoiceField(queryset=style_models.Styles.objects.all())    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['style'].empty_label = "--SELECT--"
        self.fields['style'].queryset = style_models.Styles.objects.all()
        