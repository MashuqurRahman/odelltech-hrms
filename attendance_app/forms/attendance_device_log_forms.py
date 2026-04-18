from django import forms
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from django.contrib.auth import get_user_model
from attendance_app.models import attendance_divice_log_models
from hr_app.models import attendance_device_models

class SuperUserUploadFileForm(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    file = forms.FileField()
    device = forms.ModelChoiceField(queryset=attendance_device_models.AttendanceDevices.objects.none())
    
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch', 'file', 'device',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['device'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.none()
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()
        
        
        
class SuperUserUploadRecoveryFileForm(forms.ModelForm):
    mother_organization = forms.ModelChoiceField(queryset=mother_organization_models.MotherOrganizations.objects.all())
    file = forms.FileField()

    
    class Meta:
        model = get_user_model()
        
        fields = ('mother_organization','sister_organization', 'branch', 'file',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].required= True
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['branch'].required = True


        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()
        
        
        

class MotherAdminUploadFileForm(forms.ModelForm):
    file = forms.FileField()
    device = forms.ModelChoiceField(queryset=attendance_device_models.AttendanceDevices.objects.none())
    
    class Meta:
        model = get_user_model()
        
        fields = ('sister_organization', 'branch', 'file', 'device',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['device'].empty_label = "--SELECT--"

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.none()
        if 'sister_organization' in self.data and 'branch' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
            
            
            
class SisterAdminUploadFileForm(forms.ModelForm):
    file = forms.FileField()
    device = forms.ModelChoiceField(queryset=attendance_device_models.AttendanceDevices.objects.none())
    
    class Meta:
        model = get_user_model()
        
        fields = ('branch', 'file', 'device',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['device'].empty_label = "--SELECT--"

        self.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.none()
        if 'branch' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
            



class BranchAdminUploadFileForm(forms.ModelForm):
    file = forms.FileField()
    device = forms.ModelChoiceField(queryset=attendance_device_models.AttendanceDevices.objects.all())
    
    class Meta:
        model = get_user_model()
        
        fields = ('file', 'device',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['device'].empty_label = "--SELECT--"

        if 'branch' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                self.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass 

