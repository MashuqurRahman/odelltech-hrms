from django import forms
from payroll_app.models import benefites_models,over_time_models
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from django.forms import modelformset_factory,formset_factory
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models

class SuperUserOverTimeSetupForm(forms.ModelForm):
    class Meta:
        model = over_time_models.OverTimeSetup
        fields = '__all__'
        labels = {
            'multification_time' : "Multiplication Time",           

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherUserOverTimeSetupForm(forms.ModelForm):
    class Meta:
        model = over_time_models.OverTimeSetup
        fields = '__all__'
        labels = {
            'multification_time' : "Multiplication Time",           

        }
        exclude = ('mother_organization',)
    

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"


        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterUserOverTimeSetupForm(forms.ModelForm):
    class Meta:
        model = over_time_models.OverTimeSetup
        fields = '__all__'
        labels = {
            'multification_time' : "Multiplication Time",           

        }
        exclude = ('mother_organization','sister_organization')
    

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.all()


class OverTimeSetupForm(forms.ModelForm):
    class Meta:
        model = over_time_models.OverTimeSetup
        fields = '__all__'
        labels = {
            'multification_time' : "Multiplication Time",           

        }
        exclude = ('mother_organization','sister_organization','branch')
    

