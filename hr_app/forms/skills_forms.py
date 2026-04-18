from django import forms
from hr_app.models import department_models,skills_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models

from django.forms import modelformset_factory,formset_factory

class SuperUserCreateSkillsForm(forms.ModelForm):
    class Meta:
        model = skills_models.Skills
        fields = '__all__'
        # labels = {
        #     'name_en' : "Department Name (English)",
        #     'name_bn' : "Department Name (Bengali)",
        #     'code' :"Department Code",
        #     'short_name' : 'Department Short Name',            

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


class SuperUserUpdateSkillsForm(forms.ModelForm):
    class Meta:
        model = skills_models.Skills
        fields = '__all__'
        # labels = {
        #     'name_en' : "Department Name (English)",
        #     'name_bn' : "Department Name (Bengali)",
        #     'code' :"Department Code",
        #     'short_name' : 'Department Short Name',
        # }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        # self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        # self.fields['branch'].queryset = branch_models.Branches.objects.all()
        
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


class MotherAdminCreateSkillsForms(forms.ModelForm):
    class Meta:
        model = skills_models.Skills
        fields = '__all__'
        # labels = {
        #     'name_en' : "Department Name (English)",
        #     'name_bn' : "Department Name (Bengali)",
        #     'code' :"Department Code",
        #     'short_name' : 'Department Short Name',            

        # }
        exclude = ('mother_organization', )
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


class MotherAdminUpdateSkillsForms(forms.ModelForm):
    class Meta:
        model = skills_models.Skills
        fields = '__all__'
        # labels = {
        #     'name_en' : "Department Name (English)",
        #     'name_bn' : "Department Name (Bengali)",
        #     'code' :"Department Code",
        #     'short_name' : 'Department Short Name',            

        # }
        exclude = ('mother_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterAdminCreaetSkillsForms(forms.ModelForm):
    class Meta:
        model = skills_models.Skills
        
        fields = "__all__"
        # labels = {
        #     'name_en' : "Department Name (English)",
        #     'name_bn' : "Department Name (Bengali)",
        #     'code' :"Department Code",
        #     'short_name' : 'Department Short Name',            

        # }
        exclude = ('mother_organization', 'sister_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()

class BranchAdminCreaetSkillsForms(forms.ModelForm):
    class Meta:
        model = skills_models.Skills
        
        fields = "__all__"
        exclude = ('mother_organization', 'sister_organization', 'branch', )

class SkillsProcessForms(forms.ModelForm):
    class Meta:
        model = skills_models.SkillProcess
        
        fields = ('name',)
        exclude = ('mother_organization', 'sister_organization', 'branch',)
 
SkillsProcessFormset = formset_factory(SkillsProcessForms)

class BranchAdminCreaetSkillsProcessForms(forms.ModelForm):
    class Meta:
        model = skills_models.SkillProcess
        
        fields = ()
        exclude = ('mother_organization', 'sister_organization', 'branch','name' )

class SisterAdminCreaetSkillsProcessForms(forms.ModelForm):
    class Meta:
        model = skills_models.SkillProcess
        
        fields = ('branch',)
        exclude = ('mother_organization', 'sister_organization','name' )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        # self.fields['Skills'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        # self.fields['Skills'].queryset = skills_models.Skills.objects.none()
        # if 'branch' in self.data:
        #     try:
        #         branch_id = int(self.data.get('branch'))
        #         self.fields['Skills'].queryset = skills_models.Skills.objects.filter(branch__id=branch_id)
            
        #     except (ValueError, TypeError):
        #         pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotharAdminCreaetSkillsProcessForms(forms.ModelForm):
    class Meta:
        model = skills_models.SkillProcess
        
        fields = ('branch','sister_organization')
        exclude = ('mother_organization','name' )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['Skills'].empty_label = "--SELECT--"
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # self.fields['Skills'].queryset = skills_models.Skills.objects.none()
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id=int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id)
                # self.fields['Skills'].queryset = skills_models.Skills.objects.filter(branch__id=branch_id)
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()





class SupperUserCreaetSkillsProcessForms(forms.ModelForm):
    class Meta:
        model = skills_models.SkillProcess
        
        fields = ('branch','sister_organization','mother_organization',)
        exclude = ('name',)
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        # self.fields['Skills'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset =mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # self.fields['Skills'].queryset = skills_models.Skills.objects.none()
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization= int(self.data.get('mother_organization'))
                sister_organization_id=int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset=sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization)
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id)
                # self.fields['Skills'].queryset = skills_models.Skills.objects.filter(branch__id=branch_id)
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
