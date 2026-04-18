from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models
from . import choices
from datetime import datetime 


class GraceTime(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='grace_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='grace_sister_organization', on_delete=models.PROTECT)
    branch = models.OneToOneField(branch_models.Branches, related_name='grace_branch', on_delete=models.PROTECT)
    minute= models.IntegerField(default=0)
    
