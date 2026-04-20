
from django import forms
from ..models import mother_organization_models
from django.utils.translation import gettext_lazy as _
from bootstrap_modal_forms.forms import BSModalModelForm
class MotherOrganizationForm(BSModalModelForm):
    choicess = (
        ('True', 'Yes'),
        ('False', 'No')
    )
    has_sister_concern = forms.ChoiceField(choices=choicess, widget=(forms.RadioSelect(attrs={'class': 'inline'})))

    def clean_has_sister_concern(self):
        return self.cleaned_data['has_sister_concern'] == 'True'

    class Meta:
        model = mother_organization_models.MotherOrganizations
        fields = ('__all__')
        labels = {
            'name_en' : "Name (English)",
            'name_bn' : "Name (Bengali)",
         }
        widgets = {
            "has_sister_concern": forms.RadioSelect(attrs={"class": "inline"}),
        }
        error_messages = {
            'name_en': {
                'unique': _("Mother Organization Name Already Exists"),
            },
            'name_bn': {
                'unique': _("Mother Organization Already Exists"),
            },

        }



