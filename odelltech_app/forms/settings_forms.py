from django import forms
from odelltech_app.models import development_planning_models, choices
from registration_app.models import user_models

class SubModuleForm(forms.ModelForm):
    class Meta:
        model = development_planning_models.SubModule
        fields = ['module', 'sub_module']
       