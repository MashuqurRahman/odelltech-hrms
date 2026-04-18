from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models

class WorkingPlace(models.Model):
    working_place = models.CharField(max_length=150)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='working_place_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='working_place_sister_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='working_place_branch', on_delete=models.PROTECT)
    
        
    class Meta:
        ordering = ['-id']
        unique_together = ('working_place','branch')
    def __str__(self):
        return "Working Place: {} ".format(self.working_place)

