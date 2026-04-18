from django import forms

from django.utils.translation import gettext_lazy as _
from commercial_app.models import module_models


class ModulesCreateForm(forms.ModelForm):
    class Meta:
        model = module_models.ModuleEnlistment
        fields = '__all__'
