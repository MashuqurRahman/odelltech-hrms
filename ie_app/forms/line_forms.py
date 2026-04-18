from django import forms

from ..models import line_models,floor_models
from hr_app.models import working_place_models
class lineForm(forms.ModelForm):
    class Meta:
        model = line_models.Lines
        fields = "__all__"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['production_unit'].empty_label = "--SELECT--"
        self.fields['floor'].empty_label = "--SELECT--"
        self.fields['hr_line'].empty_label = "--SELECT--"
        self.fields['production_unit'].label = "Production Unit"
        self.fields['hr_line'].label = "HR Corresponding Line"
        # self.fields['floor'].queryset = floor_models.Floor.objects.none()
        self.fields['hr_line'].queryset = working_place_models.WorkingPlace.objects.none()
        if 'hr_line' in self.data and 'floor' in self.data:
            try:
                self.fields['hr_line'].queryset = working_place_models.WorkingPlace.objects.all()
                self.fields['floor'].queryset = floor_models.Floor.objects.all()
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
            self.fields['hr_line'].queryset = working_place_models.WorkingPlace.objects.all()