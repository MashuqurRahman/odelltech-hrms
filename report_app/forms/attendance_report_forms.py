from django import forms
from django.utils.translation import gettext_lazy as _
from hr_app.models import department_models, designation_models
from mother_organization_app.models import mother_organization_models,sister_organization_models,branch_models
from . import choicess

class SupperUserAttendenceReportForms(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)


    # def __init__(self, *args, **kwargs):
    #     super(SupperUserAttendenceReportForms, self).__init__(*args, **kwargs)
    #     self.fields['mother_organization'].empty_label = "--SELECT--"
    #     self.fields['sister_organization'].empty_label = "--SELECT--"
    #     self.fields['branch'].empty_label = "--SELECT--"
    #     self.fields['department'].empty_label = "--SELECT--"
    #     self.fields['designations'].empty_label = "--SELECT--" 
    #     self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

    #     self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
    #     self.fields['department'].queruset=department_models.Departments.objects.none()
    #     self.fields['branch'].queryset = branch_models.Branches.objects.none()
    #     self.fields['designations'].queryset = designation_models.Designations.objects.none()
    #     try:
    #         if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
    #             try:
    #                 mother_organization_id = int(self.data.get('mother_organization'))
    #                 sister_organization_id = int(self.data.get('sister_organization'))
    #                 branch_id=int(self.data.get('branch'))
    #                 department_id = int(self.data.get('department'))
    #                 self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
    #                 self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
    #                 self.fields['department'].queryset=department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
    #                 self.fields['designations'].queryset = designation_models.Designations.objects.filter(department__id=department_id)
    #             except (ValueError, TypeError):
    #                 pass  # invalid input from the client; ignore and fallback to empty City queryset
            

    #         elif self.instance.pk:
    #             self.fields['designations'].queryset =  designation_models.Designations.objects.all()
    #     except:
    #         pass
                