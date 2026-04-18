from django import forms
from sample_app.models import sample_section_models, sample_department_models
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from hr_app.models import department_models
from registration_app.models import user_models

class SampleSectionForm(forms.ModelForm):

    class Meta:
        model = sample_section_models.SampleSections
        fields = ('name',)



class SampleSectionEmployeeForm(forms.ModelForm):

    class Meta:
        model = sample_section_models.SampleEmployee
        fields = ('employee',)
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)        
        self.fields['employee'].empty_label = "--SELECT--"
