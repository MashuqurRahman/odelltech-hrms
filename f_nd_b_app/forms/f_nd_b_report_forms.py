from django import forms
from hr_app.models import department_models
from django.utils.translation import gettext_lazy as _
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from accounts_app.models import organization_models,f_nd_b_user_models
from f_nd_b_app.models import files_models,back_to_back_models
from merchant_app.models import budget_models,style_models,procurement_models,purchase_order_models,finance_companies_models



# class BranchUserPaymentReportForm(forms.ModelForm):
#     class Meta:
#         model = back_to_back_models.FabricBTBLCS
#         fields = '__all__'
#         exclude = ('created_date','mother_organization','sister_organization','branch','lc_no','lc_date','tenor','item')
#         # labels = {
#         #     'bank_branch' : "Bank Branch",
#         #     'branch':"Beneficiary Company"
#         #     # 'user_type' : "User Type",
#         # }
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
        
      
#         self.fields['budget_name'].empty_label = "--SELECT--"
#         self.fields['file'].empty_label = "--SELECT--"
#         self.fields['budget_name'].required = False
#         self.fields['supplier'].required = False
#         # self.fields['branch'].empty_label = "--SELECT--"
    