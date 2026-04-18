from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models
from . import choices

class MercyTime(models.Model):
    year=models.CharField(max_length=150,choices=choices.year_list,default=None)
    month=models.CharField(max_length=150,choices=choices.month,default=None)
    minute=models.IntegerField(default=None)
    on_which_penalty=models.CharField(max_length=150, choices=choices.on_which_penalty,default=None)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='mercy_time_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='mercy_time_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='mercy_time_branch', on_delete=models.PROTECT)
    

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return str(self.month)