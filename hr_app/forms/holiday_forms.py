from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from ..models import holiday_setup_models


class SuperUserHolidayForms(forms.ModelForm):
    #mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    class Meta:
        model = holiday_setup_models.Holidays
        fields = ('mother_organization','sister_organization', 'branch')
 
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


class MotherUserHolidayForms(forms.ModelForm):
    #mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    class Meta:
        model = holiday_setup_models.Holidays
        fields = ('sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterUserHolidayForms(forms.ModelForm):
    #mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    class Meta:
        model = holiday_setup_models.Holidays
        fields = ( 'branch',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"


class SuperUserSearchForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    class Meta:
        model = holiday_setup_models.Holidays
        
        fields = ('mother_organization','sister_organization', 'branch')
 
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
class MotherUserSearchForms(forms.ModelForm):
    class Meta:
        model = holiday_setup_models.Holidays
        
        fields = ('sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterUserSearchForms(forms.ModelForm):
    class Meta:
        model = holiday_setup_models.Holidays
        
        fields = ('branch',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['branch'].empty_label = "--SELECT--"
