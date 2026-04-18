from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from merchant_app.models import registered_department_models, merchant_team_models
from registration_app.models import user_models

merchant_user = (
    ('merchant_not_user', "Merchant Not User"),
    ('merchant_sister_admin', "Merchant Sister Admin"),
    ('merchant_mother_admin', "Merchant Mother Admin"),
    ('merchant_team_admin', "Merchant Team Admin"),
    ('merchant_team_regular_user', "Merchant Team Regular User")
)

class MerchantTeamsUsers(registered_department_models.UserHistory):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='team_user_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='team_user_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='team_user_department_branch', on_delete=models.PROTECT)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='team_user_department',on_delete=models.PROTECT)
    team=models.ForeignKey(merchant_team_models.MerchantTeams,related_name='taem_user',on_delete=models.PROTECT)
    user=models.ForeignKey(user_models.Users,related_name='user_team',on_delete=models.PROTECT)
    user_type = models.CharField(choices=merchant_user,null=True, max_length=100)
    
    class Meta:
        unique_together = ('team','user')
    
    def __str__(self):
        return str(self.team) +'-'+ str(self.user)