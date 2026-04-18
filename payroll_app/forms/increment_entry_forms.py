from django.contrib.auth import get_user_model
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django import forms
from . import choicess
from payroll_app.models import increment_models
from django.core.exceptions import ValidationError

class IncrementCreateForm(forms.ModelForm):
    class Meta:
        model = increment_models.Increments
        fields = ('increment_amount',)


class DateInput(forms.DateInput):
    input_type = 'date'

class AttendenceLogFilterForm(forms.Form):
    from_date= forms.DateField(required = False, widget=DateInput(attrs={'type':'date'}))
    to_date=forms.DateField(required = False, widget=DateInput(attrs={'type':'date'}))


class SisterAdminIncrementForms(forms.ModelForm):
    class Meta:
        model = get_user_model()
        
        fields = ('branch',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"


class MotherAdminIncrementForms(forms.ModelForm):
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['sister_organization'].required =True
        self.fields['branch'].required = True
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



class SuperUserIncrementForms(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['sister_organization'].required =True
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




class YearMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
class YearMonthWiseApprovalForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month,required=False)
    year = forms.ChoiceField(choices=choicess.CHOICES,required=False)

class YearMonthWiseStatusForm(forms.Form):
    month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
    status=forms.ChoiceField(choices=choicess.increment_type)
class IncreamentApprovalLevelForm(forms.ModelForm):
    class Meta:
        model = increment_models.IncreamentApprovalLevel
        fields = '__all__'
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['previous_level'].label = "Previous Level"
        self.fields['is_active'].label = "Is Active"
        self.fields['is_management'].label = "Is Management"
        self.fields['is_central_user'].label = "Is Central Level"
        self.fields['is_branch'].label = "Is Branch"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].label = "Mother Organization"

        self.fields['previous_level'].empty_label = "--SELECT--"
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()

        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

    def clean(self):
        cleaned_data = super().clean()
        branch = cleaned_data.get("branch")
        is_management = cleaned_data.get("is_management")
        name=cleaned_data.get("name")
        if is_management:
            existing = increment_models.IncreamentApprovalLevel.objects.filter(branch=branch, is_management=True)
            if self.instance.pk:  # Exclude self if updating
                existing = existing.exclude(pk=self.instance.pk)

            if existing.exists():
                raise ValidationError({"is_management": "Only one management level is allowed per branch."})
        if name:
            existing = increment_models.IncreamentApprovalLevel.objects.filter(branch=branch,name=name)
            if self.instance.pk:  # Exclude self if updating
                existing = existing.exclude(pk=self.instance.pk)

            if existing.exists():
                raise ValidationError({"name": "This name already exists for the selected branch."})
        return cleaned_data
class IncreamentApprovalLevelUpdateForm(forms.ModelForm):
    class Meta:
        model = increment_models.IncreamentApprovalLevel
        fields = '__all__'
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['previous_level'].empty_label = "--SELECT--"
        self.fields['previous_level'].label = "Previous Level"
        self.fields['is_active'].label = "Is Active"
        self.fields['is_management'].label = "Is Management"
        self.fields['is_central_user'].label = "Is Central Level"
        self.fields['is_branch'].label = "Is Branch"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].label = "Mother Organization"
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
    def clean(self):
        cleaned_data = super().clean()
        branch = cleaned_data.get("branch")
        is_management = cleaned_data.get("is_management")
        name=cleaned_data.get("name")
        if is_management:
            existing = increment_models.IncreamentApprovalLevel.objects.filter(branch=branch, is_management=True)
            if self.instance.pk:  # Exclude self if updating
                existing = existing.exclude(pk=self.instance.pk)

            if existing.exists():
                raise ValidationError({"is_management": "Only one management level is allowed per branch."})
        if name:
            existing = increment_models.IncreamentApprovalLevel.objects.filter(branch=branch,name=name)
            if self.instance.pk:  # Exclude self if updating
                existing = existing.exclude(pk=self.instance.pk)

            if existing.exists():
                raise ValidationError({"name": "This name already exists for the selected branch."})
        return cleaned_data
class IncrementApprovalUsersForm(forms.ModelForm):
    class Meta:
        model = increment_models.IncrementApprovalUsers
        fields = '__all__'
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['approval_level'].empty_label = "--SELECT--"
        self.fields['approval_level'].label = "Approval Level"

        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['approval_level'].queryset = increment_models.IncreamentApprovalLevel.objects.none()

        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['approval_level'].queryset = increment_models.IncreamentApprovalLevel.objects.filter(branch__id=branch_id)
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class IncrementApprovalUsersUpdateForm(forms.ModelForm):
    class Meta:
        model = increment_models.IncrementApprovalUsers
        fields = '__all__'
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['approval_level'].empty_label = "--SELECT--"
       
        self.fields['approval_level'].label = "Approval Level"

        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].label = "Mother Organization"
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['approval_level'].queryset = increment_models.IncreamentApprovalLevel.objects.filter(branch__id=branch_id)
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class ApprovalForm(forms.ModelForm):
    class Meta:
        model = increment_models.IncrementApprovalStatus
        fields = ["approved_amount"]
    
    approved_amount = forms.DecimalField(
        max_digits=10, decimal_places=2,
        widget=forms.NumberInput(attrs={"class": "form-control"}),
        label="Increment Amount"
    )




class IncrementApprovalUsersSisterForm(forms.ModelForm):
    class Meta:
        model = increment_models.IncreamentSisterOrganizationEnlistment
        fields = '__all__'
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['approval_level'].empty_label = "--SELECT--"
        self.fields['approval_level'].required=True
        self.fields['approval_level'].label = "Approval Level"

        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['approval_level'].label = "Approval Level"
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
       

        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
        
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
              
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
 
class IncrementApprovalUsersSisterUpdateForm(forms.ModelForm):
    class Meta:
        model = increment_models.IncreamentSisterOrganizationEnlistment
        fields = '__all__'
    def __init__(self, *args, **kwargs):
            
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['sister_organization'].label = "Sister Organization"
        self.fields['mother_organization'].label = "Mother Organization"
        self.fields['approval_level'].empty_label = "--SELECT--"
        self.fields['approval_level'].required=True
        self.fields['approval_level'].label = "Approval Level"
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
        
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
 