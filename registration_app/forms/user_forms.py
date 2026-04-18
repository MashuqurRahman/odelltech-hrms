from django import forms
from django.utils.translation import gettext_lazy as _
from bootstrap_modal_forms.forms import BSModalModelForm
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm,UserChangeForm
from . import choices
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from registration_app.models import user_models

class UserCreateForm(BSModalModelForm, UserCreationForm):
    user_type = forms.ChoiceField(choices=choices.regular_organization_forms_type)
    class Meta:
        model = get_user_model()
        fields = ('first_name','username', 'email','user_type', 'mother_organization', 'sister_organization', 'branch','signature',)
        

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user_type'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].required = False
        self.fields['sister_organization'].required = False
        self.fields['branch'].required = False
        
        if self.request.user.is_superuser == False:
            self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.filter(id = self.request.user.mother_organization_id)

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.all()
        
        if self.request.user.user_type == 'Sister_Organization_admin':
            self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.filter(id = self.request.user.mother_organization.id)
            self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(id = self.request.user.sister_organization.id)
            self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = self.request.user.sister_organization.id)

        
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




class SuperUserUpdateForm(BSModalModelForm, UserChangeForm):
    user_type = forms.ChoiceField(choices=choices.super_admin_type_form)
    password = None
    class Meta:
        model = get_user_model()
        fields = ('first_name','username', 'email','user_type', 'mother_organization', 'sister_organization', 'branch','signature',)

        labels = {
            'first_name' : "Full Name ",
        }
        # exclude = ('password',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user_type'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['sister_organization'].required = False
        self.fields['branch'].required = False

        
        self.fields['mother_organization'].widget.attrs.update({'id': 'id_mother_organization_update_super_admin_list'})
        self.fields['sister_organization'].widget.attrs.update({'id': 'id_sister_organization_update_super_admin_list'})
        self.fields['branch'].widget.attrs.update({'id': 'id_branch_update_super_admin_list'})

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=self.initial['mother_organization'])
        # sister_org = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=self.instance.id)
        # print(self.__dict__)
        # print(self.initial['sister_organization'])

        self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization=self.initial['sister_organization'])
        # print('Mother organization update form data : ',self.instance)
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherAdminUserUpdateForm(BSModalModelForm, UserChangeForm):
    user_type = forms.ChoiceField(choices=choices.mother_organization_admin_Update_type_form)
    password = None
    class Meta:
        model = get_user_model()
        fields = ('first_name','username', 'email','user_type', 'mother_organization', 'sister_organization', 'branch')

        labels = {
            'first_name' : "Full Name",
        }
  

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user_type'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].required = False

        
        self.fields['mother_organization'].widget.attrs.update({'id': 'id_mother_organization_update_mother_organization_admin_list'})
        self.fields['sister_organization'].widget.attrs.update({'id': 'id_sister_organization_update_mother_organization_admin_list'})
        self.fields['branch'].widget.attrs.update({'id': 'id_branch_update_mother_organization_admin_list'})

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=self.initial['mother_organization'])

        self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization=self.initial['sister_organization'])
        # print('Mother organization update form data : ',self.instance)
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SisterAdminUserUpdateForm(BSModalModelForm, UserChangeForm):
    user_type = forms.ChoiceField(choices=choices.sister_organization_admin_Update_type_form)
    password = None
    class Meta:
        model = get_user_model()
        fields = ('first_name','username', 'email','user_type', 'mother_organization', 'sister_organization', 'branch')

        labels = {
            'first_name' : "Full Name2",
        }
  

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user_type'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].required = False

        
        self.fields['mother_organization'].widget.attrs.update({'id': 'id_mother_organization_update_branch_admin_list'})
        self.fields['sister_organization'].widget.attrs.update({'id': 'id_sister_organization_update_branch_admin_list'})
        self.fields['branch'].widget.attrs.update({'id': 'id_branch_update_branch_admin_list'})

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=self.initial['mother_organization'])

        self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization=self.initial['sister_organization'])
        # print('Mother organization update form data : ',self.instance)
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherOrganizationAdminCreateForm(BSModalModelForm, UserCreationForm):
    # mother_organization_create = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    user_type = forms.ChoiceField(choices=choices.mother_organization_forms_type)
    class Meta:
        model = get_user_model()
        fields = ('first_name','username', 'email', 'user_type', 'mother_organization')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user_type'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['mother_organization'].widget.attrs.update({'id': 'id_mother_organization_create'})


class MotherOrganizationAdminUpdateForm(BSModalModelForm, UserCreationForm):
    user_type = forms.ChoiceField(choices=choices.mother_organization_forms_type)
    class Meta:
        model = get_user_model()
        fields = ('first_name','username', 'email', 'user_type', 'mother_organization')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user_type'].empty_label = "--SELECT--"
        self.fields['mother_organization'].widget.attrs.update({'id': 'id_mother_organization_update'})
        


class SisterOrganizationAdminCreateForm(BSModalModelForm, UserCreationForm):
    user_type = forms.ChoiceField(choices=choices.sister_organization_forms_type)
    class Meta:
        model = get_user_model()
        fields = ('first_name','username', 'email', 'user_type', 'mother_organization','sister_organization')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user_type'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].required = False
        
        self.fields['mother_organization'].widget.attrs.update({'id': 'id_mother_organization_list'})
        self.fields['sister_organization'].widget.attrs.update({'id': 'id_sister_organization_list'})


        if self.request.user.is_superuser == True:
            self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
            self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()

            
        elif self.request.user.user_type == 'Mother_Organization_admin':
            self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = self.request.user.mother_organization.id)
        
        if 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
            self.fields['branch'].queryset = sister_organization_models.SisterOrganizations.objects.all()




class BranchOrganizationAdminCreateForm(BSModalModelForm, UserCreationForm):

    user_type = forms.ChoiceField(choices=choices.branch_organization_forms_type)
    
    class Meta:
        model = get_user_model()
        fields = ('first_name','username', 'email', 'user_type', 'mother_organization','sister_organization', 'branch')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user_type'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['mother_organization'].required = False
        self.fields['sister_organization'].required = False
        self.fields['branch'].required = False

        self.fields['mother_organization'].widget.attrs.update({'id': 'id_mother_organization_branch_list'})
        self.fields['sister_organization'].widget.attrs.update({'id': 'id_sister_organization_branch_list'})
        self.fields['branch'].widget.attrs.update({'id': 'id_branch_admin_list'})

        if self.request.user.is_superuser == True:
            self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
            self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
            self.fields['branch'].queryset = branch_models.Branches.objects.none()
            
        elif self.request.user.user_type == 'Mother_Organization_admin':
            self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.filter(id = self.request.user.mother_organization.id)
            self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = self.request.user.mother_organization.id)
            self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        elif self.request.user.user_type == 'Sister_Organization_admin':
            self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.filter(id = self.request.user.mother_organization.id)
            self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(id = self.request.user.sister_organization.id)
            self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = self.request.user.sister_organization.id)

        if 'branch' in self.data:
            try:
                if self.request.user.is_superuser == True:
                    mother_organization_id = int(self.data.get('mother_organization'))
                    sister_organization_id = int(self.data.get('sister_organization'))
                    self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                    self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                    
                elif self.request.user.user_type == 'Mother_Organization_admin':
                    sister_organization_id = int(self.data.get('sister_organization'))
                    self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=self.request.user.mother_organization.id).order_by('name_en')
                    self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                    
                elif self.request.user.user_type == 'Sister_Organization_admin':
                    self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = self.request.user.sister_organization.id).order_by('name_en')
                    
                
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()





class UserChangeForm(BSModalModelForm, UserChangeForm):
    
    class Meta:
        model = get_user_model()

        # fields = ('first_name','username')
        fields = ('first_name','username', 'email','signature',)
        
        
class CustomUserCreationForm(BSModalModelForm,UserCreationForm):
    # email = forms.EmailField(require  
    class Meta:
        model = get_user_model()
        fields = ('first_name','username')



class SuperUserSearchForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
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


class SuperUserManagementCreateForms(forms.ModelForm):
    user_type = forms.ChoiceField(choices=choices.marchant_user)
    class Meta:
        model = user_models.ManagementUsers
        fields = ('user','user_type')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['user'].empty_label = "--SELECT--"

        self.fields['user'].queryset = user_models.Users.objects.all()
        
     




class SuperUserSpecialUserRolesForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    class Meta:
        model = user_models.SpecialUserRoles
        
        fields = '__all__'
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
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

class SuperUserSpecialUserRolesUpdateForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    class Meta:
        model = user_models.SpecialUserRoles
        
        fields = '__all__'
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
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


# class SuperUserSearchForms(forms.ModelForm):
#     mother_organizations = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
#     sister_organizations = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
#     branch_organizations = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())

#     class Meta:
#         model = get_user_model()
        
#         fields = ('mother_organizations','sister_organizations', 'branch_organizations')
 
#     def __init__(self, *args, **kwargs):
        
#         super().__init__(*args, **kwargs)

#         self.fields['mother_organizations'].empty_label = "--SELECT--"
#         self.fields['sister_organizations'].empty_label = "--SELECT--"
#         self.fields['branch_organizations'].empty_label = "--SELECT--"

#         self.fields['mother_organizations'].queryset = mother_organization_models.MotherOrganizations.objects.all()

#         self.fields['sister_organizations'].queryset = sister_organization_models.SisterOrganizations.objects.none()
#         self.fields['branch_organizations'].queryset = branch_models.Branches.objects.none()
        
#         if 'mother_organizations' in self.data and 'sister_organizations' in self.data:
#             try:
#                 mother_organization_id = int(self.data.get('mother_organizations'))
#                 sister_organization_id = int(self.data.get('sister_organizations'))

#                 self.fields['sister_organizations'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
#                 self.fields['branch_organizations'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
#             except (ValueError, TypeError):
#                 pass  # invalid input from the client; ignore and fallback to empty City queryset
        
#         elif self.instance.pk:
#                 self.fields['branch_organizations'].queryset = branch_models.Branches.objects.all()



class MotherOrganizationSearchForms(forms.ModelForm):
    # sister_organizations = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
    # branch_organizations = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())
    class Meta:
        model = get_user_model()
        fields = ('sister_organization', 'branch')


    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

    


class SisterOrganizationSearchForms(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ('branch',)




class BranchAdminUserModeForms(forms.ModelForm):
    class Meta:
        model = user_models.UserModes
        
        fields = "__all__"
        labels = {
            'holiday_ot' : "Holiday OT",
            'max_ot_hour' : "Max OT Hour",
            'ot_proces' :"OT Proces",
            'max_ot_perday_minute':'Max OT Perday Minute',
        }
       
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)

        self.fields['user'].empty_label = "--SELECT--"

class BranchAdminUserModeUpdateForms(forms.ModelForm):
    class Meta:
        model = user_models.UserModes
        
        fields = "__all__"
        labels = {
            'holiday_ot' : "Holiday OT",
            'max_ot_hour' : "Max OT Hour",
            'ot_proces' :"OT Process",
            'max_ot_perday_minute':'Max OT Perday Minute',
        }
       
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)

        self.fields['user'].empty_label = "--SELECT--"










# from django import forms
# from django.utils.translation import gettext_lazy as _
# from bootstrap_modal_forms.forms import BSModalModelForm
# from django.contrib.auth import get_user_model
# from django.contrib.auth.forms import UserCreationForm,UserChangeForm
# from . import choices
# from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models


# class UserCreateForm(BSModalModelForm, UserCreationForm):
#     mother_organization_regular_form = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
#     sister_organization_regular_form = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
#     branch_regular_form = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
#     user_type = forms.ChoiceField(choices=choices.regular_organization_forms_type)
#     class Meta:
#         model = get_user_model()
#         fields = ('first_name','username', 'email','user_type', 'mother_organization_regular_form', 'sister_organization_regular_form', 'branch_regular_form')

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields['user_type'].empty_label = "--SELECT--"
#         self.fields['mother_organization_regular_form'].empty_label = "--SELECT--"
#         self.fields['sister_organization_regular_form'].empty_label = "--SELECT--"
#         self.fields['branch_regular_form'].empty_label = "--SELECT--"
        
#         if self.request.user.is_superuser == False:
#             self.fields['mother_organization_regular_form'].queryset = mother_organization_models.MotherOrganizations.objects.filter(id = self.request.user.mother_organization_id)

#         self.fields['sister_organization_regular_form'].queryset = sister_organization_models.SisterOrganizations.objects.none()
#         self.fields['branch_regular_form'].queryset = branch_models.Branches.objects.none()
        
#         if 'mother_organization_regular_form' in self.data and 'sister_organization_regular_form' in self.data:
#             try:
#                 mother_organization_id = int(self.data.get('mother_organization_regular_form'))
#                 sister_organization_id = int(self.data.get('sister_organization_regular_form'))

#                 self.fields['sister_organization_regular_form'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
#                 self.fields['branch_regular_form'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
#             except (ValueError, TypeError):
#                 pass  # invalid input from the client; ignore and fallback to empty City queryset
        
#         elif self.instance.pk:
#                 self.fields['branch_regular_form'].queryset = branch_models.Branches.objects.all()



# class MotherOrganizationAdminCreateForm(BSModalModelForm, UserCreationForm):
#     mother_organizations = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
#     # sister_organizations = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
#     # branchs = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())

#     user_type = forms.ChoiceField(choices=choices.mother_organization_forms_type)
#     class Meta:
#         model = get_user_model()
#         fields = ('first_name','username', 'email', 'user_type', 'mother_organizations')

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields['user_type'].empty_label = "--SELECT--"
#         self.fields['mother_organizations'].empty_label = "--SELECT--"
        
#         # self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()


# class SisterOrganizationAdminCreateForm(BSModalModelForm, UserCreationForm):
#     mother_organization_sister_form = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
#     sister_organization_sister_form = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
#     user_type = forms.ChoiceField(choices=choices.sister_organization_forms_type)
#     class Meta:
#         model = get_user_model()
#         fields = ('first_name','username', 'email', 'user_type', 'mother_organization_sister_form','sister_organization_sister_form')

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields['user_type'].empty_label = "--SELECT--"
#         self.fields['mother_organization_sister_form'].empty_label = "--SELECT--"
#         self.fields['sister_organization_sister_form'].empty_label = "--SELECT--"
        
#         if self.request.user.is_superuser == False:
#             self.fields['mother_organization_sister_form'].queryset = mother_organization_models.MotherOrganizations.objects.filter(id = self.request.user.mother_organization_id)

#         # self.fields['mother_organization_sister_form'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        
#         if 'mother_organization_sister_form' in self.data and 'sister_organization_sister_form' in self.data:
#             try:
#                 mother_organization_id = int(self.data.get('mother_organization_sister_form'))
#                 self.fields['sister_organization_sister_form'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
            
#             except (ValueError, TypeError):
#                 pass  # invalid input from the client; ignore and fallback to empty City queryset
        




# class BranchOrganizationAdminCreateForm(BSModalModelForm, UserCreationForm):
#     mother_organization_branch_form = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
#     sister_organization_branch_form = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
#     branch_branch_form = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
#     user_type = forms.ChoiceField(choices=choices.branch_organization_forms_type)
    
#     class Meta:
#         model = get_user_model()
#         fields = ('first_name','username', 'email', 'user_type', 'mother_organization_branch_form','sister_organization_branch_form', 'branch_branch_form')
        
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields['user_type'].empty_label = "--SELECT--"
#         self.fields['mother_organization_branch_form'].empty_label = "--SELECT--"
#         self.fields['sister_organization_branch_form'].empty_label = "--SELECT--"
#         self.fields['branch_branch_form'].empty_label = "--SELECT--"
        
#         # if self.request.user.is_superuser == False:
#         #     self.fields['mother_organization_branch_form'].queryset = mother_organization_models.MotherOrganizations.objects.filter(id = self.request.user.mother_organization_id)
#         # else:
#         self.fields['mother_organization_branch_form'].queryset = mother_organization_models.MotherOrganizations.objects.all()

#         self.fields['sister_organization_branch_form'].queryset = sister_organization_models.SisterOrganizations.objects.none()
#         self.fields['branch_branch_form'].queryset = branch_models.Branches.objects.none()
        
#         if 'mother_organization_branch_form' in self.data and 'sister_organization_branch_form' in self.data:
#             try:
#                 mother_organization_id = int(self.data.get('mother_organization_branch_form'))
#                 sister_organization_id = int(self.data.get('sister_organization_branch_form'))

#                 self.fields['sister_organization_branch_form'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
#                 self.fields['branch_branch_form'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
#             except (ValueError, TypeError):
#                 pass  # invalid input from the client; ignore and fallback to empty City queryset
        
#         elif self.instance.pk:
#                 self.fields['branch_branch_form'].queryset = branch_models.Branches.objects.all()



# class UserChangeForm(BSModalModelForm, UserChangeForm):
    
#     class Meta:
#         model = get_user_model()

#         # fields = ('first_name','username')
#         fields = ('first_name','username', 'email')
        
        
# class CustomUserCreationForm(BSModalModelForm,UserCreationForm):
#     # email = forms.EmailField(require  
#     class Meta:
#         model = get_user_model()
#         fields = ('first_name','username')



# class SuperUserSearchForms(forms.ModelForm):
#     mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
#     class Meta:
#         model = get_user_model()
        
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


# # class SuperUserSearchForms(forms.ModelForm):
# #     mother_organizations = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
# #     sister_organizations = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
# #     branch_organizations = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())

# #     class Meta:
# #         model = get_user_model()
        
# #         fields = ('mother_organizations','sister_organizations', 'branch_organizations')
 
# #     def __init__(self, *args, **kwargs):
        
# #         super().__init__(*args, **kwargs)

# #         self.fields['mother_organizations'].empty_label = "--SELECT--"
# #         self.fields['sister_organizations'].empty_label = "--SELECT--"
# #         self.fields['branch_organizations'].empty_label = "--SELECT--"

# #         self.fields['mother_organizations'].queryset = mother_organization_models.MotherOrganizations.objects.all()

# #         self.fields['sister_organizations'].queryset = sister_organization_models.SisterOrganizations.objects.none()
# #         self.fields['branch_organizations'].queryset = branch_models.Branches.objects.none()
        
# #         if 'mother_organizations' in self.data and 'sister_organizations' in self.data:
# #             try:
# #                 mother_organization_id = int(self.data.get('mother_organizations'))
# #                 sister_organization_id = int(self.data.get('sister_organizations'))

# #                 self.fields['sister_organizations'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
# #                 self.fields['branch_organizations'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
# #             except (ValueError, TypeError):
# #                 pass  # invalid input from the client; ignore and fallback to empty City queryset
        
# #         elif self.instance.pk:
# #                 self.fields['branch_organizations'].queryset = branch_models.Branches.objects.all()



# class MotherOrganizationSearchForms(forms.ModelForm):
#     sister_organizations = forms.ModelChoiceField(queryset=sister_organization_models.SisterOrganizations.objects.all())
#     branch_organizations = forms.ModelChoiceField(queryset=branch_models.Branches.objects.all())
#     class Meta:
#         model = get_user_model()
#         fields = ('sister_organizations', 'branch_organizations')

    


# class SisterOrganizationSearchForms(forms.ModelForm):
#     class Meta:
#         model = get_user_model()
#         fields = ('branch',)

