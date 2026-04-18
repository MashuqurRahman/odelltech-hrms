from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from hr_app.models import department_models, designation_models,working_place_models,skills_models
from . import choicess
from payroll_app.models import benefites_models,promotion_models,payroll_models


class SuperUserSearchLineSkillForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    skill = forms.ModelChoiceField(queryset=skills_models.Skills.objects.all())
    skill_process = forms.ModelChoiceField(queryset=skills_models.SkillProcess.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['skill'].required = True
        self.fields['skill_process'].required = False
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['skill'].empty_label = "--SELECT--"
        self.fields['skill_process'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['skill'].queryset = skills_models.Skills.objects.none()
        self.fields['skill_process'].queryset = skills_models.SkillProcess.objects.all()
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'skill' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('skill'):
                    skill_id = int(self.data.get('skill'))
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['skill'].queryset = skills_models.Skills.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class MotherUserSearchLineSkillForms(forms.ModelForm):
    sister_organization = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
    skill = forms.ModelChoiceField(queryset=skills_models.Skills.objects.all())
    skill_process = forms.ModelChoiceField(queryset=skills_models.SkillProcess.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
        exclude = ('mother_organization',)
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['skill'].required = True
        self.fields['skill_process'].required = False
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['skill'].empty_label = "--SELECT--"
        self.fields['skill_process'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['skill'].queryset = skills_models.Skills.objects.all()
        self.fields['skill_process'].queryset = skills_models.SkillProcess.objects.all()
        if 'sister_organization' in self.data and 'branch' in self.data and 'skill' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('skill'):
                    skill_id = int(self.data.get('skill'))
                
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['skill'].queryset = skills_models.Skills.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                



class SisterUserSearchLineSkillForms(forms.ModelForm):
    branch = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())
    skill = forms.ModelChoiceField(queryset=skills_models.Skills.objects.all())
    skill_process = forms.ModelChoiceField(queryset=skills_models.SkillProcess.objects.all())
    class Meta:
        model = get_user_model()
        fields = ('branch',)
        exclude = ('mother_organization','sister_organization',)
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['branch'].required = True
        self.fields['skill'].required = False
        self.fields['skill_process'].required = False
        self.fields['skill'].empty_label = "--SELECT--"
        self.fields['skill_process'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['skill'].queryset = skills_models.Skills.objects.all()
        self.fields['skill_process'].queryset = skills_models.SkillProcess.objects.all()

class BranchUserSearchLineSkillForms(forms.ModelForm):
    skill = forms.ModelChoiceField(queryset=skills_models.Skills.objects.all())
    skill_process = forms.ModelChoiceField(queryset=skills_models.SkillProcess.objects.all())
    class Meta:
        model = get_user_model()
        fields = ('skill','skill_process')
        exclude = ('mother_organization','sister_organization','branch',)
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['skill'].required = False
        self.fields['skill_process'].required = False
        self.fields['skill'].empty_label = "--SELECT--"
        self.fields['skill_process'].empty_label = "--SELECT--"

        self.fields['skill'].queryset = skills_models.Skills.objects.all()
        self.fields['skill_process'].queryset = skills_models.SkillProcess.objects.all()
      
     