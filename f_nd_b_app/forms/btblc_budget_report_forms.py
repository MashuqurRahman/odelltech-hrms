from django import forms
from django.forms import widgets
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models,back_to_back_models
from merchant_app.models import budget_models,supplier_models,style_models,procurement_models,purchase_order_models,btb_opening_request_models,pi_upload_models

# class BTBLCBudgetReportForm(forms.Form):
#     file = forms.ModelChoiceField(queryset=files_models.Files.objects.all())
#     budget = forms.ModelChoiceField(queryset=budget_models.BudgetNames.objects.all())

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields['file'].empty_label = "--SELECT--"
#         self.fields['budget'].empty_label = "--SELECT--"


class BTBLCBudgetReportForm(forms.Form):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all())
    budget = forms.ModelChoiceField(queryset = budget_models.BudgetNames.objects.filter(file_budget_merchant_app__isnull=False, management_budget_submit_status='Approved'))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['budget'].empty_label = "--SELECT--"

        self.fields['budget'].queryset = budget_models.BudgetNames.objects.none()
        if 'file' in self.data:
            try:
                file_id = int(self.data.get('file'))
                budget_id=files_models.FileBudgets.objects.filter(file_id=file_id).values_list('budget',flat=True)
                self.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id__in=list(budget_id))
            except (ValueError, TypeError):
                # Invalid input for 'file', set queryset to none
                self.fields['budget'].queryset = budget_models.BudgetNames.objects.none()
        else:
            # Default case: no budgets available
            self.fields['budget'].queryset = budget_models.BudgetNames.objects.all()



class DeptAdminBTBLCBudgetReportForm(forms.Form):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all())
    budget = forms.ModelChoiceField(queryset = budget_models.BudgetNames.objects.filter(file_budget_merchant_app__isnull=False, management_budget_submit_status='Approved'))
    def __init__(self, *args, **kwargs):
        self.user_obj = kwargs.pop('user_obj', None)
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"
        self.fields['budget'].empty_label = "--SELECT--"
        self.fields['budget'].queryset = budget_models.BudgetNames.objects.none()
        if 'file' in self.data:
            try:
                file_id = int(self.data.get('file'))
                budget_id=files_models.FileBudgets.objects.filter(file_id=file_id).values_list('budget',flat=True)
                self.fields['budget'].queryset = budget_models.BudgetNames.objects.filter(id__in=list(budget_id))
            except (ValueError, TypeError):
                # Invalid input for 'file', set queryset to none
                self.fields['budget'].queryset = budget_models.BudgetNames.objects.none()
        else:
            # Default case: no budgets available
            self.fields['budget'].queryset = budget_models.BudgetNames.objects.all()

#         if self.user_obj.user_type == 'dept_admin':
#             self.fields['file'].queryset = files_models.Files.objects.filter(department=self.user_obj.department)
