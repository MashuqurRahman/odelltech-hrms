from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models
from . import choices

class OverTimeSetup(models.Model):
    working_hours=models.IntegerField(default=None)
    working_days=models.IntegerField(default=None)
    multification_time=models.IntegerField(default=None)
    is_active = models.BooleanField(default=False)
    which_amount=models.CharField(max_length=150, choices=choices.which_amount,default=None)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='over_time_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='over_time_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='over_time_branch', on_delete=models.PROTECT)
    

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return str(self.which_amount)
    
    def save(self, *args, **kwargs):
        if self.is_active == True:
            if OverTimeSetup.objects.filter(branch = self.branch).exists():
                OverTimeSetup.objects.filter(branch = self.branch).update(is_active=False)
        return super(OverTimeSetup, self).save(*args, **kwargs)