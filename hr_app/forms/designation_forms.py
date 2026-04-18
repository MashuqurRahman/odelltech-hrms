from django import forms
from hr_app.models import department_models, designation_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models

class DesignationForm(forms.ModelForm):
    class Meta:
        model = designation_models.Designations
        fields = '__all__'
        labels = {
            'name_en' : "Designation Name (English)",
            'name_bn' : "Designation Name (Bengali)",
            'code' :"Designation Code",
            'working_type':"Working type",
            'ot_type':"OT Type",
            'employee_type':"Employee Type",

        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['productivity'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
            


class SuperAdminUpdateDesignationForm(forms.ModelForm):
    class Meta:
        model = designation_models.Designations
        fields = '__all__'
        labels = {
            'name_en' : "Designation Name (English)",
            'name_bn' : "Designation Name (Bengali)",
            'code' :"Designation Code",
            'working_type':"Working type",
            'ot_type':"OT Type",
            'employee_type':"Employee Type",
         

        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"

        # self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        # self.fields['branch'].queryset = branch_models.Branches.objects.all()
        # self.fields['department'].queryset = department_models.Departments.objects.all()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class BranchAdminCreateDesignationForm(forms.ModelForm):
    class Meta:
        model = designation_models.Designations
        fields = '__all__'
        exclude = ('mother_organization', 'sister_organization', 'branch',)
        labels = {
            'name_en' : "Designation Name (English)",
            'name_bn' : "Designation Name (Bengali)",
            'code' :"Designation Code",
            'working_type':"Working type",
            'ot_type':"OT Type",
            'employee_type':"Employee Type",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].empty_label = "--SELECT--"

class SisterAdminCreateDesignationForm(forms.ModelForm):
    class Meta:
        model = designation_models.Designations
        fields = '__all__'
        labels = {
            'name_en' : "Designation Name (English)",
            'name_bn' : "Designation Name (Bengali)",
            'code' :"Designation Code",
            'working_type':"Working type",
            'ot_type':"OT Type",
            'employee_type':"Employee Type",
         

        }
        exclude = ('mother_organization', 'sister_organization',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"

        self.fields['department'].queryset = department_models.Departments.objects.none()

class SisterAdminUpdateDesignationForm(forms.ModelForm):
    class Meta:
        model = designation_models.Designations
        fields = '__all__'
        labels = {
            'name_en' : "Designation Name (English)",
            'name_bn' : "Designation Name (Bengali)",
            'code' :"Designation Code",
            'working_type':"Working type",
            'ot_type':"OT Type",
            'employee_type':"Employee Type",

        }
        exclude = ('mother_organization', 'sister_organization',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"

        



class MotherAdminCreateDesignationForm(forms.ModelForm):
    class Meta:
        model = designation_models.Designations
        fields = '__all__'
        exclude = ('mother_organization',)
        labels = {
                'name_en' : "Designation Name (English)",
                'name_bn' : "Designation Name (Bengali)",
                'code' :"Designation Code",
                'working_type':"Working type",
                'ot_type':"OT Type",
                'employee_type':"Employee Type",

            }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # self.fields['department'].queryset = department_models.Departments.objects.none()

        # self.fields['branch'].queryset = branch_models.Branches.objects.all()
        # self.fields['department'].queryset = department_models.Departments.objects.none()
        
        # if 'branch' in self.data:
        #     try:
        #         branch_id = int(self.data.get('branch'))
        #         self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
            
        #     except (ValueError, TypeError):
        #         pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['department'].queryset = department_models.Departments.objects.all()


class MotherAdminUpdateDesignationForm(forms.ModelForm):
    class Meta:
        model = designation_models.Designations
        fields = '__all__'
        exclude = ('mother_organization',)
        labels = {
            'name_en' : "Designation Name (English)",
            'name_bn' : "Designation Name (Bengali)",
            'code' :"Designation Code",
            'working_type':"Working type",
            'ot_type':"OT Type",
            'employee_type':"Employee Type",

        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"


class SisterAdminSearchDesignationForms(forms.ModelForm):
    class Meta:
        model = designation_models.Designations
        fields = ['branch']
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"


# class MotherAdminSearchDesignationForms(forms.ModelForm):
#     class Meta:
#         model = designation_models.Designations
        
#         fields = ('sister_organization', 'branch')
 
#     def __init__(self, *args, **kwargs):
        
#         super().__init__(*args, **kwargs)

#         self.fields['sister_organization'].empty_label = "--SELECT--"
#         self.fields['branch'].empty_label = "--SELECT--"

#         self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
#         if 'sister_organization' in self.data:
#             try:
#                 sister_organization_id = int(self.data.get('sister_organization'))
#                 self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
#             except (ValueError, TypeError):
#                 pass  # invalid input from the client; ignore and fallback to empty City queryset
        
#         elif self.instance.pk:
#                 self.fields['branch'].queryset = branch_models.Branches.objects.all()


# class SuperUserSearchDesignationForms(forms.ModelForm):
#     mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
#     class Meta:
#         model = department_models.Departments
        
#         fields = ('mother_organization','sister_organization', 'branch')
 
#     def __init__(self, *args, **kwargs):
        
#         super().__init__(*args, **kwargs)

#         self.fields['mother_organization'].empty_label = "--SELECT--"
#         self.fields['sister_organization'].empty_label = "--SELECT--"
#         self.fields['branch'].empty_label = "--SELECT--"

#         self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

#         self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
#         self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
#         if 'mother_organization' in self.data and 'sister_organization' in self.data:
#             try:
#                 mother_organization_id = int(self.data.get('mother_organization'))
#                 sister_organization_id = int(self.data.get('sister_organization'))

#                 self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
#                 self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
#             except (ValueError, TypeError):
#                 pass  # invalid input from the client; ignore and fallback to empty City queryset
        
#         elif self.instance.pk:
#                 self.fields['branch'].queryset = branch_models.Branches.objects.all()
