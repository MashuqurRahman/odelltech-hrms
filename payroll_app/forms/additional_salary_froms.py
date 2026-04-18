from django import forms
from hr_app.models import department_models,employee_models
from payroll_app.models import lunch_bill_models,personal_loan_models,advance_salary_models,additional_salary_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django.forms import modelformset_factory,formset_factory


class SuperUserCreateAdditionalSalaryForm(forms.ModelForm):
    class Meta:
        model = additional_salary_models.AdditionalSalary
        fields = '__all__'

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['amount'].required = True

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()

        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SuperUserUpdateAdditionalSalaryForm(forms.ModelForm):
    class Meta:
        model = additional_salary_models.AdditionalSalary
        fields = '__all__'

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['amount'].required = True

        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
              
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminCreateAdditionalSalaryForms(forms.ModelForm):
    class Meta:
        model = additional_salary_models.AdditionalSalary
        fields = '__all__'
        exclude = ('mother_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['amount'].required = True

 

        self.fields['branch'].queryset = branch_models.Branches.objects.none()

        if 'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
               
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminUpdateAdditionalSalaryForms(forms.ModelForm):
    class Meta:
        model = additional_salary_models.AdditionalSalary
        fields = '__all__'
        exclude = ('mother_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['amount'].required = True
        
        if 'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
             
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterAdminCreaetAdditionalSalaryForms(forms.ModelForm):
    class Meta:
        model = additional_salary_models.AdditionalSalary
        
        fields = "__all__"
        exclude = ('mother_organization', 'sister_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['amount'].required = True

      
        self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SisterAdminupdateAdditionalSalaryForms(forms.ModelForm):
    class Meta:
        model = additional_salary_models.AdditionalSalary
        
        fields = "__all__"
        exclude = ('mother_organization', 'sister_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['amount'].required = True


class BranchAdminCreaetAdditionalSalaryForms(forms.ModelForm):
    class Meta:
        model = additional_salary_models.AdditionalSalary
        
        fields = "__all__"
        exclude = ('mother_organization', 'sister_organization', 'branch', )
 

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['amount'].required = True