from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from hr_app.models import department_models, designation_models
from . import choicess
from payroll_app.models import benefites_models,promotion_models,payroll_models
class DateInput(forms.DateInput):
    input_type = 'date'

class DateWiseForm(forms.Form):
    date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    
     
class SuperUserAttendanceSummaryReportForm(forms.ModelForm):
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

 
class MotherUserAttendanceSummaryReportForm(forms.ModelForm):
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('sister_organization','branch')
    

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



class SisterUserAttendanceSummaryReportForm(forms.ModelForm):
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('branch',)
        exclude = ('mother_organization','sister_organization',)
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()




class SuperUserTodayAttendanceSummaryReportForm(forms.ModelForm):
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


class MotherUserTodayAttendanceSummaryReportForm(forms.ModelForm):
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('sister_organization','branch')
    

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

class SisterUserTodayAttendanceSummaryReportForm(forms.ModelForm):
    class Meta:
        model = payroll_models.SalarySheets
        fields = ('branch',)
        exclude = ('mother_organization','sister_organization',)
    

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()

