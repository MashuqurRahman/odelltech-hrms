
from django import forms




class DateInput(forms.DateInput):
    input_type = 'date'

class AttendanceGeneralReportForm(forms.Form):
    from_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    to_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))