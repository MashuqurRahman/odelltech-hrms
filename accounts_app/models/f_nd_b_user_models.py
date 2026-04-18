from django.db import models
from accounts_app.models import organization_models
from . import choices
from hr_app.models import department_models
from registration_app.models import user_models

class AccountAllUsers(models.Model):   
    mother_organization = models.ForeignKey(organization_models.Accounts_MotherOrganizations, related_name='accounts_organization_f_nd_b_user',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(organization_models.Accounts_SisterOrganizations, related_name='accounts_sister_organization_depart_f_nd_b_user', on_delete=models.PROTECT,blank=True,null=True,)
    branch = models.ForeignKey(organization_models.Accounts_Branches, related_name='accounts_depart_branch_f_nd_b_user', on_delete=models.PROTECT,blank=True,null=True,)
    department = models.ForeignKey(organization_models.Accounts_Departments, related_name='account_department_f_nd_b_user', on_delete=models.PROTECT, blank=True, null=True)
    user_type = models.CharField(choices=choices.user_role, max_length=100)
    module=models.ForeignKey(organization_models.Accounts_Modules, related_name='user_accounts_module', on_delete=models.PROTECT)
    user=models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name = 'account_user_f_nd_b_user')
    class Meta:
        ordering = ['-id']
        unique_together = ('user','module')
    def __str__(self):
        return str(self.user)