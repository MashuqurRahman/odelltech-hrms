from django import forms
from ..models import sister_organization_models

class SisterOrganizationForm(forms.ModelForm):
 
    # create meta class
    class Meta:
        # specify model to be used
        model = sister_organization_models.SisterOrganizations
        fields = '__all__'
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['division'].empty_label = "--SELECT--"
        self.fields['district'].empty_label = "--SELECT--"
        self.fields['thana'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        
        
        self.fields['district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['thana'].queryset = sister_organization_models.Thanas.objects.none()
        
               
        if 'division' in self.data  and 'district' in self.data:
        
            division_id = int(self.data.get('division'))
            district_id = int(self.data.get('district'))
            self.fields['district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
            self.fields['thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
         
            
            
            
        elif self.instance.pk:
            
            self.fields['district'].queryset = sister_organization_models.Districts.objects.all()
            self.fields['thana'].queryset = sister_organization_models.Thanas.objects.all()

        
               

class MotherOrganizationAdminSearchSisterOrganizationForms(forms.ModelForm):
    class Meta:
        model = sister_organization_models.SisterOrganizations
        fields = ('mother_organization',)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].required = True