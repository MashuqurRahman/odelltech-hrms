from django import forms
from ..models import movement_models
from ..models import choices
from ..models import department_models,employee_models,production_models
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
from . import choicess

class BranchMonthlySewingProductionForm(forms.ModelForm):
    # month = forms.ChoiceField(choices=choicess.select_month)
    year = forms.ChoiceField(choices=choicess.CHOICES)
    class Meta:
        model = production_models.MonthlySewingProductions
        exclude=('branch','created_date')

