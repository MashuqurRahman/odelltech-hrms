from django import forms
from payroll_app.models import benefites_models
from hr_app.models import department_models,designation_models
from django.utils.translation import gettext_lazy as _
from django.forms import modelformset_factory,formset_factory
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models

class SuperUserBenefitTypeForm(forms.ModelForm):
    class Meta:
        model = benefites_models.BenefitTypes
        fields = '__all__'
        # labels = {
        #     'name' : "Benefit Name",
        # }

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


class MotherUserBenefitTypeForm(forms.ModelForm):
    class Meta:
        model = benefites_models.BenefitTypes
        fields = '__all__'
        exclude = ('mother_organization',)
        # labels = {
        #     'name' : "Benefit Name",
        # }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterUserBenefitTypeForm(forms.ModelForm):
    class Meta:
        model = benefites_models.BenefitTypes
        fields = '__all__'
        exclude = ('mother_organization','sister_organization')
        # labels = {
        #     'name' : "Benefit Name",
        # }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        
        self.fields['branch'].empty_label = "--SELECT--"



class BenefitTypeForm(forms.ModelForm):
    class Meta:
        model = benefites_models.BenefitTypes
        fields = '__all__'
        exclude = ('mother_organization','sister_organization','branch')
        # labels = {
        #     'name' : "Benefit Name",
        # }


class BenefitCreateForm(forms.ModelForm):
    
    class Meta:
        model = benefites_models.Benefits
        fields = ('benefit_type',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['benefit_type'].empty_label = "--SELECT--"
        # self.fields['benefit_type'].queryset=benefites_models.Benefits.objects.all()
          
BenefitCreateFormset = formset_factory(BenefitCreateForm)


class SuperUserBenefitesCreateForm(forms.ModelForm):
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.all(),required=False)
    class Meta:
        model = benefites_models.Benefits
        fields = '__all__'
        exclude = ('benefit_type',)
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].required = True
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['department'].required = False
        self.fields['designation'].required = False

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset=designation_models.Designations.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                if self.data.get('department'):
                    self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
       

class SuperUserBenefitesupdateForm(forms.ModelForm):
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.all(),required=False)
    class Meta:
        model = benefites_models.Benefits
        fields = '__all__'
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherUserBenefitesCreateForm(forms.ModelForm):
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.all(),required=False)
    class Meta:
        model = benefites_models.Benefits
        fields = '__all__'
        exclude = ('mother_organization','benefit_type',)
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset=designation_models.Designations.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherUserBenefitesUpdateForm(forms.ModelForm):
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.all(),required=False)
    class Meta:
        model = benefites_models.Benefits
        fields = '__all__'
        exclude = ('mother_organization',)
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset=designation_models.Designations.objects.all()
        
        if 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(branch__id=branch_id).order_by('name_en')

            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterUserBenefitesCreateForm(forms.ModelForm):
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.all(),required=False)
    class Meta:
        model = benefites_models.Benefits
        fields = '__all__'
        exclude = ('mother_organization','benefit_type','sister_organization',)
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset=designation_models.Designations.objects.none()
        
        if 'branch' in self.data and 'department' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SisterUserBenefitesUpdateForm(forms.ModelForm):
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.all(),required=False)
    class Meta:
        model = benefites_models.Benefits
        fields = '__all__'
        exclude = ('mother_organization','sister_organization',)
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['department'].queryset = department_models.Departments.objects.all()
        self.fields['designation'].queryset=designation_models.Designations.objects.all()
        
        if 'branch' in self.data and 'department' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(branch__id=branch_id).order_by('name_en')

            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class UserBenefitesCreateForm(forms.ModelForm):
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.all(),required=False)
    class Meta:
        model = benefites_models.Benefits
        fields = '__all__'
        exclude = ('mother_organization','benefit_type','sister_organization','branch',)
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['department'].queryset = department_models.Departments.objects.all()
        self.fields['designation'].queryset=designation_models.Designations.objects.none()
        self.fields['department'].required = False
        self.fields['designation'].required = False
        
        if 'department' in self.data:
            try:
                department_id = int(self.data.get('department'))
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['designation'].queryset=designation_models.Designations.objects.all()


class UserBenefitesUpdateForm(forms.ModelForm):
    department=forms.ModelChoiceField(queryset= department_models.Departments.objects.all(),required=False)
    class Meta:
        model = benefites_models.Benefits
        fields = '__all__'
        exclude = ('mother_organization','sister_organization','branch',)
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['department'].queryset = department_models.Departments.objects.all()
        self.fields['designation'].queryset=designation_models.Designations.objects.all()
        
        if 'department' in self.data:
            try:
                department_id = int(self.data.get('department'))
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['designation'].queryset=designation_models.Designations.objects.all()