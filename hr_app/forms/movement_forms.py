from django import forms
from ..models import movement_models
from ..models import choices
from ..models import department_models,employee_models
from django.utils.translation import gettext_lazy as _
from bootstrap_modal_forms.forms import BSModalModelForm
from django_select2 import forms as s2forms
import datetime
from django.forms.widgets import HiddenInput
from django.db.models import Q
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from registration_app.models import user_models
from mother_organization_app.models import sister_organization_models,mother_organization_models,branch_models
from datetime import date, timedelta,datetime 
class SuperUserMovementForm(forms.ModelForm):
    class Meta:
        model = movement_models.Movements
        fields = ('outtime','intime','destination','reason','employee','transport','mother_organization','sister_organization','branch')
        
        labels = {
            'outtime':"Out Time",
            'intime' : "Approximate(In Time)",
            'destination':"Destination",
            'reason':"Reason",
            'employee':"Employee",
            'transport':"Transport",
            'mother_organization':"Mother organization",
            'sister_organization':"Sister organization",
            'branch':"Branch",
            
            
        },
        
    def __init__(self,*args, **kwargs):

        super(SuperUserMovementForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        
        
        self.fields['employee'].required = False
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherUserMovementForm(forms.ModelForm):

    class Meta:
        model = movement_models.Movements
        fields = ('outtime','intime','destination','reason','employee','transport','sister_organization','branch')
        exclude = ('mother_organization',)
        labels = {
            'outtime':"Out Time",
            'intime' : "In Time",
            'destination':"Destination",
            'reason':"Reason",
            'employee':"Employee",
            'transport':"Transport",
            
        },
        
    def __init__(self,*args, **kwargs):

        super(MotherUserMovementForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].required = False
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch'in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()

class SisterUserMovementForm(forms.ModelForm):
    class Meta:
        model = movement_models.Movements
        fields = ('outtime','intime','destination','reason','employee','transport','branch')
        labels = {
            'outtime':"Out Time",
            'intime' : "In Time",
            'destination':"Destination",
            'reason':"Reason",
            'employee':"Employee",
            'transport':"Transport",

        },
        
    def __init__(self,*args, **kwargs):

        super(SisterUserMovementForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].required = False


class BranchUserMovementForm(forms.ModelForm):
    class Meta:
        model = movement_models.Movements
        fields = ('outtime','intime','destination','reason','employee','transport')
        labels = {
            'outtime':"Out Time",
            'intime' : "In Time",
            'destination':"Destination",
            'reason':"Reason",
            'employee':"Employee",
            'transport':"Transport",
            
        },
        
    def __init__(self,*args, **kwargs):

        super(BranchUserMovementForm, self).__init__(*args, **kwargs)
        self.fields['employee'].empty_label = "--SELECT--"
        self.fields['employee'].required = False
class UserMovementForm(forms.ModelForm):
    class Meta:
        model = movement_models.Movements
        fields = ('outtime','intime','destination','reason','transport')
        labels = {
            'outtime':"Out Time",
            'intime' : "In Time",
            'destination':"Destination",
            'reason':"Reason",
            'transport':"Transport",
            
        },
        min_datetime = (datetime.now() + timedelta(days=-3)).strftime('%Y-%m-%dT%H:%M')
        max_datetime = (datetime.now() + timedelta(days=4)).strftime('%Y-%m-%dT%H:%M')
        widgets = {
            'outtime': forms.DateTimeInput(attrs={'type': 'datetime-local', 'min': min_datetime, 'max': max_datetime}),
            'intime': forms.DateTimeInput(attrs={'type': 'datetime-local', 'min': min_datetime, 'max': max_datetime}),
            # 'outtime': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            # 'intime': forms.DateTimeInput(attrs={'type': 'datetime-local',}),
        }


class MovementManageForm(forms.Form):
    CHOICES=(
        ('','--SELECT--'),
        ('Pending','Pending'),
        ('Approved','Approved'),
        ('Rejected','Rejected'),
    )
    comment= forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 2, 'cols': 8}))
    action=forms.ChoiceField(choices=CHOICES,initial='--SELECT--',required=True)

    def __init__(self,*args, **kwargs):
        super(MovementManageForm, self).__init__(*args, **kwargs)
        self.fields['action'].required = True
    
class MovementApplicationManageForm(forms.Form):
    CHOICES=(
        ('--SELECT--','--SELECT--'),
        ('Pending','Pending'),
        ('Approved','Approved'),
        ('Rejected','Rejected'),
        
    )
    action=forms.ChoiceField(choices=CHOICES,initial='--SELECT--')