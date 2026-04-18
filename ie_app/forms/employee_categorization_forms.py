from django import forms
from ..models import employee_categorization_models,ie_organization_models
from hr_app.models import designation_models,department_models

class EmployeeCategorizationsForm(forms.ModelForm):
    production_unit = forms.ModelChoiceField(queryset=ie_organization_models.ProductionUnits.objects.all(), empty_label="--SELECT--")
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all(), empty_label="--SELECT--")

    class Meta:
        model = employee_categorization_models.EmployeeCategorizations
        fields = '__all__'
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        if 'department' in self.data and 'designation' in self.data:
            try:

                self.fields['department'].queryset = department_models.Departments.objects.all().order_by('name_en')
                self.fields['designation'].queryset=designation_models.Designations.objects.all().order_by('name_en')

            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
            self.fields['designation'].queryset=designation_models.Designations.objects.all().order_by('name_en')
class EmployeeCategorizationsUpdateForm(forms.ModelForm):
    production_unit = forms.ModelChoiceField(queryset=ie_organization_models.ProductionUnits.objects.all(), empty_label="--SELECT--")
    department = forms.ModelChoiceField(queryset=department_models.Departments.objects.all(), empty_label="--SELECT--")

    class Meta:
        model = employee_categorization_models.EmployeeCategorizations
        fields = '__all__'
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['designation'].empty_label = "--SELECT--"
        # self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['department'].queryset = department_models.Departments.objects.none()
        if 'department' in self.data and 'designation' in self.data:
            try:

                self.fields['department'].queryset = department_models.Departments.objects.all().order_by('name_en')
                self.fields['designation'].queryset=designation_models.Designations.objects.all().order_by('name_en')

            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
            self.fields['designation'].queryset=designation_models.Designations.objects.all().order_by('name_en')