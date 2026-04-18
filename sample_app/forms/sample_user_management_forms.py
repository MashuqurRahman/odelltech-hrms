from django import forms
from sample_app.models import sample_user_management_models
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from hr_app.models import department_models
from registration_app.models import user_models

class SampleUserForm(forms.ModelForm):
    class Meta:
        model = sample_user_management_models.SampleUsers
        fields = '__all__'
        exclude=( 'created_date',)
        labels = {
            'user_type' : 'User Type'
        }
        
    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)        
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['section'].empty_label = "--SELECT--"
        self.fields['section'].required = False
        user_type = self.data.get('user_type') or self.initial.get('user_type')

        # Make section non-mandatory if the user_type is 'coordinator'
        if user_type == 'coordinator':
            self.fields['section'].required = False

    def clean(self):
        cleaned_data = super().clean()
        user_type = cleaned_data.get('user_type')
        section = cleaned_data.get('section')

        if user_type != 'coordinator' and not section:
            self.add_error('section', 'This field is required for non-coordinator user types.')
        
        return cleaned_data