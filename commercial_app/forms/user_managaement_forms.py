from django import forms

from django.utils.translation import gettext_lazy as _
from commercial_app.models import module_models,user_managaement_models


class CommercialUserCreateForm(forms.ModelForm):
    class Meta:
        model = user_managaement_models.CommercialUsers
        fields = '__all__'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"