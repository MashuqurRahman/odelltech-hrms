from django import forms
from support.models import support_models, choices as status_choice
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from hr_app.models import employee_models
from odelltech_app.models import development_planning_models, choices

class SuperUserCreateSupportForm(forms.ModelForm):
    class Meta:
        model = support_models.Support
        fields = '__all__'
        exclude = ('status','odelltech_comment','expected_delivery_date','odelltech_support_id','request_id')

        # labels = {
        #     'name_en' : "Department Name (English)",
        #     'name_bn' : "Department Name (Bengali)",
        #     'code' :"Department Code",
        #     'short_name' : 'Department Short Name',            

        # }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['on_behalf_of'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['on_behalf_of'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id=int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['on_behalf_of'].queryset=employee_models.Employees.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class MotherUserCreateSupportForm(forms.ModelForm):
    class Meta:
        model = support_models.Support
        fields = '__all__'

        exclude = ('mother_organization','status','odelltech_comment','expected_delivery_date','odelltech_support_id','request_id')
        # labels = {
        #     'name_en' : "Department Name (English)",
        #     'name_bn' : "Department Name (Bengali)",
        #     'code' :"Department Code",
        #     'short_name' : 'Department Short Name',            

        # }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['on_behalf_of'].empty_label = "--SELECT--"
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['on_behalf_of'].queryset = employee_models.Employees.objects.none()
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id=int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['on_behalf_of'].queryset=employee_models.Employees.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SisterUserCreateSupportForm(forms.ModelForm):
 
    class Meta:
        model = support_models.Support
        fields = '__all__'
       
        exclude = ('mother_organization','sister_organization','status','odelltech_comment','expected_delivery_date','odelltech_support_id','request_id')
        # labels = {
        #     'name_en' : "Department Name (English)",
        #     'name_bn' : "Department Name (Bengali)",
        #     'code' :"Department Code",
        #     'short_name' : 'Department Short Name',            

        # }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['on_behalf_of'].empty_label = "--SELECT--"
        self.fields['on_behalf_of'].queryset = employee_models.Employees.objects.none()
        if 'branch' in self.data:
            try:
                branch_id=int(self.data.get('branch'))
                self.fields['on_behalf_of'].queryset=employee_models.Employees.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
    
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class UserCreateSupportForm(forms.ModelForm):
    
    class Meta:
        model = support_models.Support
        fields = '__all__'
        #exclude = ('status','created_by','mother_organization','sister_organization','branch',)
        exclude = ('mother_organization','sister_organization','branch','status','odelltech_comment','expected_delivery_date','odelltech_support_id','request_id')
        # labels = {
        #     'name_en' : "Department Name (English)",
        #     'name_bn' : "Department Name (Bengali)",
        #     'code' :"Department Code",
        #     'short_name' : 'Department Short Name',            

        # }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)


class SupportManageForm(forms.Form):
    CHOICES=(

        ('','--SELECT--'),
        ('pending','Pending'),
        ('acknowledged','Acknowledged'),
        ('need_authority_approval','Need Authority Approval'),
        ('processing','Processing'),
        ('testing','Testing'),
        ('completed','Completed'),
        ('closed','Closed'),
    )
    action=forms.ChoiceField(required=True,choices=CHOICES,initial='--SELECT--', label='Status')
    comment= forms.CharField(required=True, widget=forms.Textarea(attrs={'rows': 1, 'cols': 2}))
    why_this_req = forms.CharField(required=False, label='Why This Req.', widget=forms.TextInput())
    send_to_requirements = forms.BooleanField(required=False, label="Add to Requirements")
    tentative_release_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), label="Tentative Release Date", required=False)



class SupportUserManageForm(forms.Form):
    CHOICES=(

        ('','--SELECT--'),
        ('acknowledged','Acknowledged'),
        ('processing','Processing'),
        ('testing','Testing'),
        ('completed','Completed'),
        ('closed','Closed'),
    )
    action=forms.ChoiceField(required=True,choices=CHOICES,initial='--SELECT--')
    comment= forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 1, 'cols': 2}))


class SupportForm(forms.ModelForm):
    brief_discirption = forms.CharField(widget=forms.HiddenInput(), required=False)
    supportive_Documents = forms.FileField(widget=forms.ClearableFileInput(attrs={'multiple': True}), required=False, label="Supportive Documents")
    class Meta:
        model = support_models.Support
        fields = ('module_name' ,'sub_module_name', 'support_type', 'contact_no', 'on_behalf_of', 'brief_discirption',)
        labels = {
            'module_name': "Module Name",
            'sub_module_name': "Sub Module Name",
            'support_type': "Support Type",
            'contact_no': "Whatsapp No/Contact No",
            'on_behalf_of': "On Behalf Of",
            'brief_discirption': "Brief Discription"
        }
        widgets = {
            'brief_discirption': forms.Textarea(
                attrs={'id': 'id_brief_discirption'}
            ),
        }

    # def clean(self):
    #     cleaned_data = super().clean()
    #     contact_no = cleaned_data.get('contact_no')

    #     if contact_no:
    #         if not contact_no.isdigit():
    #             self.add_error('contact_no', "Please enter numbers only.")
    #         else:
    #             if int(contact_no) < 0:
    #                 self.add_error('contact_no', "Please enter a valid contact number.")

    #     return cleaned_data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['module_name'].empty_label = "--SELECT--"
        self.fields['sub_module_name'].empty_label = "--SELECT--"
        self.fields['on_behalf_of'].empty_label = "--SELECT--"
        self.fields['brief_discirption'].required = True
        self.fields['contact_no'].required = True


class SupportFilterForm(forms.Form):
    module = forms.ModelChoiceField(queryset= development_planning_models.Module.objects.all(), required=False, empty_label="--SELECT--")
    sub_module = forms.ModelChoiceField(queryset= development_planning_models.SubModule.objects.all(), required=False, label="Sub Module", empty_label="--SELECT--")
    support_type = forms.ChoiceField(choices=choices.task_type_choices, required=False, label="Support Type")
    status = forms.ChoiceField(choices=status_choice.status, required=False)