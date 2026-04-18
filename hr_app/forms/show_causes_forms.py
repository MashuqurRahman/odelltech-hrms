from ..models import show_causes_models
from django import forms
from django.utils.translation import gettext_lazy as _

from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from ..models import department_models,employee_models
from django_summernote.widgets import SummernoteWidget
from django.forms.widgets import Textarea
class SuperUserShowCausesCreateForm(forms.ModelForm):
    class Meta:
        model = show_causes_models.ShowCauses
        fields = ('employee', 'subject', 'discirption','mother_organization','sister_organization','branch',)
        
    def __init__(self,*args, **kwargs):
    
        super(SuperUserShowCausesCreateForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class SuperUserUpdateShowCausesCreateForm(forms.ModelForm):
    class Meta:
        model = show_causes_models.ShowCauses
        fields = ('employee', 'subject', 'discirption','mother_organization','sister_organization','branch')
        
    def __init__(self,*args, **kwargs):
    
        super(SuperUserUpdateShowCausesCreateForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class MotherUserShowCausesCreateForm(forms.ModelForm):
    class Meta:
        model = show_causes_models.ShowCauses
        fields = ('employee', 'subject', 'discirption','sister_organization','branch')
        
    def __init__(self,*args, **kwargs):
    
        super(MotherUserShowCausesCreateForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if  'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class MotherUserUpdateShowCausesCreateForm(forms.ModelForm):
    class Meta:
        model = show_causes_models.ShowCauses
        fields = ('employee', 'subject', 'discirption','sister_organization','branch')
        
    def __init__(self,*args, **kwargs):
    
        super(MotherUserUpdateShowCausesCreateForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        
        if  'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class SisterUserShowCausesCreateForm(forms.ModelForm):
    class Meta:
        model = show_causes_models.ShowCauses
        fields = ('employee', 'subject', 'discirption','branch','document','type')
        widgets = {
            'discirption': SummernoteWidget(),
        }
    def __init__(self,*args, **kwargs):
    
        super(SisterUserShowCausesCreateForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch'in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterUserUpdateShowCausesCreateForm(forms.ModelForm):
    class Meta:
        model = show_causes_models.ShowCauses
        fields = ('employee', 'subject', 'discirption','branch','document','type')
        widgets = {
            'discirption': SummernoteWidget(),
        }
    def __init__(self,*args, **kwargs):
    
        super(SisterUserUpdateShowCausesCreateForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        
        if 'branch'in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class ShowCausesCreateForm(forms.ModelForm):
    class Meta:
        model = show_causes_models.ShowCauses
        fields = ('employee', 'subject', 'discirption', 'type', 'document')
        widgets = {
            'discirption': SummernoteWidget(),
        }

    def __init__(self, *args, **kwargs):
        super(ShowCausesCreateForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
   
       

class StatusForm(forms.Form):
    CHOICES=(
        ('--SELECT--','--SELECT--'),
        ('answered','Answered'),
        ('Not Ans','Not Answered'),
        
    )
    action=forms.ChoiceField(choices=CHOICES,)


# class AnsForm(forms.ModelForm):
#     class Meta:
#         model = show_causes_models.ShowCauses
#         fields = ('answer', 'status','upload_file','discirption')
#         exclude = ('employee', 'subject', 'discirption', 'leave_approver', 'status', 'ans_date', 'mother_organization','sister_organization', 'branch')

from django.forms.widgets import Widget
from django.utils.safestring import mark_safe

class ReadOnlyRichTextWidget(Widget):
    def render(self, name, value, attrs=None, renderer=None):
        return mark_safe(f'<div class="border p-2 bg-light">{value}</div>')
class AnsForm(forms.ModelForm):
    class Meta:
        model = show_causes_models.ShowCauses
        fields = ('answer', 'status', 'upload_file', 'discirption')
        widgets = {
            'discirption': ReadOnlyRichTextWidget(),
        }
   
class SuperUserSearchForms(forms.ModelForm):
    class Meta:
        model = get_user_model()
        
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