from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models
from . import choices
from datetime import datetime 


class NightOTDeductionTime(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='night_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='night_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='night_branch', on_delete=models.PROTECT)
    night_ot_time_deduct = models.IntegerField(default=0,blank=True)

    class Meta:
        ordering = ['-id']
        unique_together = ('branch','night_ot_time_deduct')
    def __str__(self):
        return str(self.branch) + '  ' + str(self.night_ot_time_deduct)