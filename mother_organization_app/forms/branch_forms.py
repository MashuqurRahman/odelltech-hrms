from django import forms
from ..models import branch_models,sister_organization_models, mother_organization_models

class SuperuserAdminBranchCreateForm(forms.ModelForm):
 
    # create meta class
    class Meta:
        # specify model to be used
        model = branch_models.Branches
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
        self.fields['sister_organization'].empty_label = "--SELECT--"
        
        self.fields['district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['thana'].queryset = sister_organization_models.Thanas.objects.none()


        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
               
        if 'division' in self.data and 'district' in self.data:
            
            try:
                division_id = int(self.data.get('division'))
                district_id = int(self.data.get('district'))
                self.fields['district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             
                self.fields['district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.all()

class SuperuserAdminBranchUpdateForm(forms.ModelForm):
 
    # create meta class
    class Meta:
        # specify model to be used
        model = branch_models.Branches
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
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['district'].queryset = sister_organization_models.Districts.objects.all()
        self.fields['thana'].queryset = sister_organization_models.Thanas.objects.all()


        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
               
        if 'division' in self.data and 'district' in self.data:
            
            try:
                division_id = int(self.data.get('division'))
                district_id = int(self.data.get('district'))
                self.fields['district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             
                self.fields['district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.all()
    

class MotherOrganizationAdminCreateBranchForms(forms.ModelForm):
    class Meta:
        model = branch_models.Branches
        fields = '__all__'
        exclude = ('mother_organization',)
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
        }
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['division'].empty_label = "--SELECT--"
        self.fields['district'].empty_label = "--SELECT--"
        self.fields['thana'].empty_label = "--SELECT--"
        self.fields['district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['thana'].queryset = sister_organization_models.Thanas.objects.none()

        if 'division' in self.data and 'district' in self.data:
                
            try:
                division_id = int(self.data.get('division'))
                district_id = int(self.data.get('district'))
                self.fields['district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.all()

class MotherOrganizationAdminUpdateBranchForms(forms.ModelForm):
    class Meta:
        model = branch_models.Branches
        fields = '__all__'
        exclude = ('mother_organization',)
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
        }
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['division'].empty_label = "--SELECT--"
        self.fields['district'].empty_label = "--SELECT--"
        self.fields['thana'].empty_label = "--SELECT--"
        self.fields['district'].queryset = sister_organization_models.Districts.objects.all()
        self.fields['thana'].queryset = sister_organization_models.Thanas.objects.none()

        if 'division' in self.data and 'district' in self.data:
                
            try:
                division_id = int(self.data.get('division'))
                district_id = int(self.data.get('district'))
                self.fields['district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.all()


class SisterOrganizationAdminCreateBranchForms(forms.ModelForm):
    class Meta:
        model = branch_models.Branches
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization')
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
        }
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)
        self.fields['division'].empty_label = "--SELECT--"
        self.fields['district'].empty_label = "--SELECT--"
        self.fields['thana'].empty_label = "--SELECT--"
        self.fields['district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['thana'].queryset = sister_organization_models.Thanas.objects.none()

        if 'division' in self.data and 'district' in self.data:
                
            try:
                division_id = int(self.data.get('division'))
                district_id = int(self.data.get('district'))
                self.fields['district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.all()

 
class SisterOrganizationAdminUpdateBranchForms(forms.ModelForm):
    class Meta:
        model = branch_models.Branches
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization')
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
        }
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)
        self.fields['division'].empty_label = "--SELECT--"
        self.fields['district'].empty_label = "--SELECT--"
        self.fields['thana'].empty_label = "--SELECT--"
        self.fields['district'].queryset = sister_organization_models.Districts.objects.all()
        self.fields['thana'].queryset = sister_organization_models.Thanas.objects.none()

        if 'division' in self.data and 'district' in self.data:
                
            try:
                division_id = int(self.data.get('division'))
                district_id = int(self.data.get('district'))
                self.fields['district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['thana'].queryset = sister_organization_models.Thanas.objects.all()

               
class MotherOrganizationAdminSearchBranchForms(forms.ModelForm):
    class Meta:
        model = branch_models.Branches
        fields = ('sister_organization', )

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"


class SuperUserAdminSearchBranchForms(forms.ModelForm):
    class Meta:
        model = branch_models.Branches
        fields = ('mother_organization', 'sister_organization',)

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()