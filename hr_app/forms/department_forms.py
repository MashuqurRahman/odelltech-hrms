from django import forms
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models

class SuperUserCreateDepartmentForm(forms.ModelForm):
    class Meta:
        model = department_models.Departments
        fields = '__all__'
        labels = {
            'name_en' : "Department Name (English)",
            'name_bn' : "Department Name (Bengali)",
            'code' :"Department Code",
            'short_name' : 'Department Short Name',            

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SuperUserUpdateDepartmentForm(forms.ModelForm):
    class Meta:
        model = department_models.Departments
        fields = '__all__'
        labels = {
            'name_en' : "Department Name (English)",
            'name_bn' : "Department Name (Bengali)",
            'code' :"Department Code",
            'short_name' : 'Department Short Name',
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        # self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        # self.fields['branch'].queryset = branch_models.Branches.objects.all()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminCreateDepartmentForms(forms.ModelForm):
    class Meta:
        model = department_models.Departments
        fields = '__all__'
        labels = {
            'name_en' : "Department Name (English)",
            'name_bn' : "Department Name (Bengali)",
            'code' :"Department Code",
            'short_name' : 'Department Short Name',            

        }
        exclude = ('mother_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminUpdateDepartmentForms(forms.ModelForm):
    class Meta:
        model = department_models.Departments
        fields = '__all__'
        labels = {
            'name_en' : "Department Name (English)",
            'name_bn' : "Department Name (Bengali)",
            'code' :"Department Code",
            'short_name' : 'Department Short Name',            

        }
        exclude = ('mother_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterAdminCreaetDepartmentForms(forms.ModelForm):
    class Meta:
        model = department_models.Departments
        
        fields = "__all__"
        labels = {
            'name_en' : "Department Name (English)",
            'name_bn' : "Department Name (Bengali)",
            'code' :"Department Code",
            'short_name' : 'Department Short Name',            

        }
        exclude = ('mother_organization', 'sister_organization', )
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()

class BranchAdminCreaetDepartmentForms(forms.ModelForm):
    class Meta:
        model = department_models.Departments
        
        fields = "__all__"
        labels = {
            'name_en' : "Department Name (English)",
            'name_bn' : "Department Name (Bengali)",
            'code' :"Department Code",
            'short_name' : 'Department Short Name',            

        }
        exclude = ('mother_organization', 'sister_organization', 'branch', )
 



# class SuperUserSearchDepartmentForms(forms.ModelForm):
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



# class MotherAdminSearchDepartmentForms(forms.ModelForm):
#     class Meta:
#         model = department_models.Departments
        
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




# class SisterAdminSearchDepartmentForms(forms.ModelForm):
#     class Meta:
#         model = department_models.Departments
        
#         fields = ('branch',)
 
#     def __init__(self, *args, **kwargs):
        
#         super().__init__(*args, **kwargs)
#         self.fields['branch'].empty_label = "--SELECT--"
        


# def __init__(self, *args, **kwargs):
#         user = kwargs.pop('user','')
#         super(DocumentForm, self).__init__(*args, **kwargs)
#         self.fields['user_defined_code']=forms.ModelChoiceField(queryset=UserDefinedCode.objects.filter(owner=user))