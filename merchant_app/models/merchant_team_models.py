from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from merchant_app.models import registered_department_models

class MerchantTeams(registered_department_models.UserHistory):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='team_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='team_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='team_department_branch', on_delete=models.PROTECT)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='team_department',blank=True,on_delete=models.PROTECT)
    team=models.CharField(max_length=150,unique=True)
    team_code=models.CharField(max_length=150,unique=True)
    responsible_person=models.CharField(max_length=150,blank=True,null=True)
    def __str__(self):
        return  str(self.team)