from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from hr_app.models import employee_models
from ..models import roaster_group_models


class SuperUserRoasterGroupCreateForm(forms.ModelForm):
    class Meta:
        model = roaster_group_models.RoasterGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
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


class SuperUserRoasterGroupUpdateForm(forms.ModelForm):
    class Meta:
        model = roaster_group_models.RoasterGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        # self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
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

class MotherUserRoasterGroupCreateForm(forms.ModelForm):
    class Meta:
        model = roaster_group_models.RoasterGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SisterUserRoasterGroupCreateForm(forms.ModelForm):
    class Meta:
        model = roaster_group_models.RoasterGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization','sister_organization',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].queryset = branch_models.Branches.objects.all()


class BranchUserRoasterGroupCreateForm(forms.ModelForm):
    class Meta:
        model = roaster_group_models.RoasterGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization','sister_organization','branch',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    # def __init__(self, *args, **kwargs):

    #     super().__init__(*args, **kwargs)

    #     self.fields['branch'].empty_label = "--SELECT--"
    #     self.fields['branch'].queryset = branch_models.Branches.objects.all()

class SuperUserEmployeeGroupUpdateForm(forms.ModelForm):
    class Meta:
        model = roaster_group_models.EmployeeGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].label = "Mother Organization"
        
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['group'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        # self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        # self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        # self.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id,duty_mode='roasting')
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SuperUserEmployeeGroupCreateForm(forms.ModelForm):
    employee=forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = roaster_group_models.EmployeeGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','employee',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].label = "Mother Organization"
        
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['group'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        self.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id,duty_mode='roasting')
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()




class MotherUserEmployeeGroupCreateForm(forms.ModelForm):
    employee=forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = roaster_group_models.EmployeeGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','employee','mother_organization')
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

       
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['group'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

  

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        self.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id,duty_mode='roasting')
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class MotherUserEmployeeGroupUpdateForm(forms.ModelForm):
    # employee=forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = roaster_group_models.EmployeeGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization')
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

       
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['group'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

  
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id,duty_mode='roasting')
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()




class SisterUserEmployeeGroupCreateForm(forms.ModelForm):
    employee=forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = roaster_group_models.EmployeeGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','employee','mother_organization','sister_organization',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)


        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['group'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

  
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        self.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.none()
        
        if 'branch' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id,duty_mode='roasting')
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class SisterUserEmployeeGroupUpdateForm(forms.ModelForm):
    class Meta:
        model = roaster_group_models.EmployeeGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization','sister_organization',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)


        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['group'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

  
        
        if 'branch' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id,duty_mode='roasting')
                self.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class BranchUserEmployeeGroupCreateForm(forms.ModelForm):
    employee=forms.ModelMultipleChoiceField(queryset=employee_models.Employees.objects.all())
    class Meta:
        model = roaster_group_models.EmployeeGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','employee','mother_organization','sister_organization','branch',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)


        self.fields['group'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['employee'].queryset = employee_models.Employees.objects.all()
        self.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.all()



class BranchUserEmployeeGroupUpdateForm(forms.ModelForm):

    class Meta:
        model = roaster_group_models.EmployeeGroups
        fields = '__all__'
        exclude = ('create_by_user', 'updated_by_user','mother_organization','sister_organization','branch',)
        # labels = {
        #     'overtime_counting_mintue' : "Floor Mintue",
        # }
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)


        self.fields['group'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        # self.fields['employee'].queryset = employee_models.Employees.objects.all()
        # self.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.all()
