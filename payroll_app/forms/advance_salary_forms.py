from django import forms
from hr_app.models import department_models,employee_models
from payroll_app.models import lunch_bill_models,personal_loan_models,advance_salary_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django.forms import modelformset_factory,formset_factory


class SuperUserCreateAdvanceSalaryForm(forms.ModelForm):
    class Meta:
        model = advance_salary_models.AdvanceSalary
        fields = '__all__'

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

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


class SuperUserUpdateAdvanceSalaryForm(forms.ModelForm):
    class Meta:
        model = advance_salary_models.AdvanceSalary
        fields = '__all__'

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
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


class MotherAdminCreateAdvanceSalaryForms(forms.ModelForm):
    class Meta:
        model = advance_salary_models.AdvanceSalary
        fields = '__all__'
        exclude = ('mother_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        if 'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminUpdateAdvanceSalaryForms(forms.ModelForm):
    class Meta:
        model = advance_salary_models.AdvanceSalary
        fields = '__all__'
        exclude = ('mother_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
        if 'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterAdminCreaetAdvanceSalaryForms(forms.ModelForm):
    class Meta:
        model = advance_salary_models.AdvanceSalary
        
        fields = "__all__"
        exclude = ('mother_organization', 'sister_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        if 'branch'in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
            self.fields['employee'].queryset = employee_models.Employees.objects.all()



class SisterAdminupdateAdvanceSalaryForms(forms.ModelForm):
    class Meta:
        model = advance_salary_models.AdvanceSalary
        
        fields = "__all__"
        exclude = ('mother_organization', 'sister_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        if 'branch'in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
            self.fields['employee'].queryset = employee_models.Employees.objects.all()
class BranchAdminCreaetAdvanceSalaryForms(forms.ModelForm):
    class Meta:
        model = advance_salary_models.AdvanceSalary
        
        fields = "__all__"
        exclude = ('mother_organization', 'sister_organization', 'branch', )
 
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"

