from django import forms
from django.forms import widgets
from . import choicess
from ..models import daily_productions_models, line_plans_models
import datetime

class DailyProductionsForms(forms.ModelForm):
    class Meta:
        model = daily_productions_models.DailyProductions
        fields = '__all__'
        widgets = {
            'date': forms.DateInput(attrs={'type':'date'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['date'].initial = datetime.date.today()
        self.fields['line'].empty_label = "--SELECT--"
        self.fields['qc'].label = "QC"
        self.fields['finished_goods'].label = "Finished Goods"
        self.fields['finished_goods_unit'].label = "Finished Goods Unit"
        self.fields['defected_unit'].label = "Defected Unit"
        self.fields['rejected_unit'].label = "Rejected Unit"



class YearMonthDateWiseForm(forms.Form):
    date = forms.DateField(widget=widgets.DateInput(attrs={'type':'date'}), required=False )
    month = forms.ChoiceField(choices=choicess.select_month, required=False )
    year = forms.ChoiceField(choices=choicess.CHOICES, required=False )