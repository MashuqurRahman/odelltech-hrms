from django import forms
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models,f_nb_b_teams_models,beneficiary_companies,roman_numbers_models
from merchant_app.models import budget_models,finance_companies_models

class SuperUserRomanNumberCreateForm(forms.ModelForm):
    class Meta:
        model = roman_numbers_models.RomansNumbers
        fields = '__all__'
        labels = {
            # 'branch':'Branch',
            'roman_no': "Roman No"
        }
        exclude = ('created_date',)

