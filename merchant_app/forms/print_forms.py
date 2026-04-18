from django import forms
from ..models import print_models,material_test_models

class PrintForm(forms.ModelForm):
    
    class Meta:
        model = print_models.Prints
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch', 'style')


class PrintBudgetForm(forms.ModelForm):
    class Meta:
        model = print_models.ConsolidatedPrintBudget
        fields = ['consolidated_base_print', 'print_cost', 'supplier_type']
        widgets = {
            'consolidated_base_print': forms.Select(attrs={'class': 'form-control select2'}),
            'print_cost': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'supplier_type': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['consolidated_base_print'].empty_label = '--SELECT--'
        self.fields['consolidated_base_print'].label = 'Print'
        self.fields['print_cost'].required=True
class PrintBudgetUpdateForm(forms.ModelForm):
    class Meta:
        model = print_models.ConsolidatedPrintBudget
        fields = ['consolidated_base_print', 'print_cost', 'supplier_type']
        widgets = {
            'consolidated_base_print': forms.Select(attrs={'class': 'form-control select2'}),
            'print_cost': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'supplier_type': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['consolidated_base_print'].empty_label = '--SELECT--'
        self.fields['consolidated_base_print'].disabled=True
        self.fields['consolidated_base_print'].label = 'Print'
        self.fields['print_cost'].required=True
class ConsolidatedTestBudgetForm(forms.ModelForm):
    class Meta:
        model = material_test_models.ConsolidatedTestBudget
        fields = '__all__'
        widgets = {
            'fabric_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Fabric Test Description'}),
            'fabric_test_cost': forms.NumberInput(attrs={'placeholder': 'Fabric Cost','min': '0'}),
            'trim_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Trim Test Description'}),
            'trim_test_cost': forms.NumberInput(attrs={'placeholder': 'Trim Cost','min': '0'}),
            'thread_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Thread Test Description'}),
            'thread_test_cost': forms.NumberInput(attrs={'placeholder': 'Thread Cost','min': '0'}),
            'wash_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Wash Test Description'}),
            'wash_test_cost': forms.NumberInput(attrs={'placeholder': 'Wash Cost','min': '0'}),
            'embroidery_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Embroidery Test Description'}),
            'embroidery_test_cost': forms.NumberInput(attrs={'placeholder': 'Embroidery Cost','min': '0'}),
            'print_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Print Test Description'}),
            'print_test_cost': forms.NumberInput(attrs={'placeholder': 'Print Cost','min': '0'}),
            'supplier_type': forms.Select(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['base_test'].empty_label = '--SELECT--'
        for field_name, field in self.fields.items():
            field.label = field.label.replace('_', ' ').title()
        self.fields['base_test'].label = 'Test'
    def clean(self):
            cleaned_data = super().clean()

            cost_fields = [
                'fabric_test_cost',
                'trim_test_cost',
                'thread_test_cost',
                'wash_test_cost',
                'embroidery_test_cost',
                'print_test_cost',
            ]

            # Require at least ONE
            if not any(cleaned_data.get(field) for field in cost_fields):
                raise forms.ValidationError("At least one test cost field is required.")

            return cleaned_data
class ConsolidatedTestBudgetUpdateForm(forms.ModelForm):
    class Meta:
        model = material_test_models.ConsolidatedTestBudget
        fields = '__all__'
        widgets = {
            'fabric_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Fabric Test Description'}),
            'fabric_test_cost': forms.NumberInput(attrs={'placeholder': 'Fabric Cost','min': '0'}),
            'trim_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Trim Test Description'}),
            'trim_test_cost': forms.NumberInput(attrs={'placeholder': 'Trim Cost','min': '0'}),
            'thread_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Thread Test Description'}),
            'thread_test_cost': forms.NumberInput(attrs={'placeholder': 'Thread Cost','min': '0'}),
            'wash_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Wash Test Description'}),
            'wash_test_cost': forms.NumberInput(attrs={'placeholder': 'Wash Cost','min': '0'}),
            'embroidery_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Embroidery Test Description'}),
            'embroidery_test_cost': forms.NumberInput(attrs={'placeholder': 'Embroidery Cost','min': '0'}),
            'print_test_description': forms.Textarea(attrs={'rows': 1, 'placeholder': 'Print Test Description'}),
            'print_test_cost': forms.NumberInput(attrs={'placeholder': 'Print Cost','min': '0'}),
            'supplier_type': forms.Select(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['base_test'].empty_label = '--SELECT--'
        for field_name, field in self.fields.items():
            field.label = field.label.replace('_', ' ').title()
        self.fields['base_test'].label = 'Test'
        self.fields['base_test'].disabled=True