from django import forms

from ..models import salary_rules_models

class SalaryRulesForms(forms.ModelForm):
    class Meta:
        model = salary_rules_models.SalaryRules
        fields = "__all__"
        labels = {
            'mother_organization': "Mother Organization",
            'sister_organization': "Sister Organization",
            'on_which_penalty_permanent': "Penalty Permanent",
            'on_which_penalty_provision': "Penalty Provision",
            'grace_period_time': "Grace Period Time",
            'grace_period_day': "Grace Period Day",
            'stamp': "Stamp",
            'deduction_process': "Deduction Process",
            'time_based_remuneration': "Time Based Remuneration"
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['deduction_process'].empty_label = "--SELECT--"