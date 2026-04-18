from django import forms
from payroll_app.models import benefites_models,promotion_models,payroll_models,bonus_models
from hr_app.models import department_models,employee_models
from django.utils.translation import gettext_lazy as _
from django.forms import modelformset_factory,formset_factory
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from . import choicess

class SuperUserEidBonusForm(forms.ModelForm):

    class Meta:
        model = payroll_models.SalarySheets
        fields = ('mother_organization','sister_organization','branch')
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
       

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
            
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherUserEidBonusForm(forms.ModelForm):

    class Meta:
        model = payroll_models.SalarySheets
        fields = ('sister_organization','branch')
        exclude = ('mother_organization',)

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data and 'branch'in self.data:
            
            try:
                sister_organization_id = int(self.data['sister_organization'])
                branch_id = int(self.data['branch'])
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterUserEidBonusForm(forms.ModelForm):
    
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('branch',)
        exclude = ('mother_organization','sister_organization',)

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        

class DateInput(forms.DateInput):
    input_type = 'date'

class EidBonusDateForm(forms.Form):
    date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    eid_name=forms.ChoiceField(choices=choicess.eid)
    process =forms.ChoiceField(choices=choicess.method)
    which_percent=forms.ChoiceField(choices=choicess.which_percent)
    how_much=forms.FloatField()
    amount=forms.IntegerField()
    category=forms.ChoiceField(choices=choicess.category)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['which_percent'].required = False
        self.fields['how_much'].required = False
        self.fields['amount'].required = False
    


class SuperUserEidBonusupdateForm(forms.ModelForm):


    class Meta:
        model = bonus_models.Bonus
        exclude='__all__'
        fields = ('amount',)
    
    # def __init__(self, *args, **kwargs):
    #     super(SuperUserEidBonusupdateForm, self).__init__(*args, **kwargs)
    #     # If instance is provided, set the field as read-only
        
    #     self.fields['employee'].widget.attrs['readonly'] = True