from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from hr_app.models import department_models, designation_models,employee_models
from . import choicess

class YearMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)

class SuperUserSearchMultipleEmployeeWiseForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all())
    designation = forms.ModelChoiceField(queryset=designation_models.Designations.objects.all())
    # employee = forms.ModelChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = get_user_model()        
        fields = ('mother_organization','sister_organization', 'branch')
        # exclude = ('department', 'designation')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['mother_organization'].required = True
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        # self.fields['employee'].required = True
        
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        # self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                # self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()