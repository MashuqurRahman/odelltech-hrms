
from mother_organization_app.models import mother_organization_models,sister_organization_models,branch_models
from django.db import models

class MotherOrganizations(models.Model):
    mother_organization=models.OneToOneField(mother_organization_models.MotherOrganizations,on_delete=models.PROTECT,related_name='ie_mother_organization')

    def __str__(self):
        return self.mother_organization.name_en
class SisterOrganizations(models.Model):
    mother_organization=models.ForeignKey(MotherOrganizations,on_delete=models.PROTECT,related_name='ie_mother_organization_sister')
    sister_organization=models.OneToOneField(sister_organization_models.SisterOrganizations,on_delete=models.PROTECT,related_name='ie_sister_organizations')
    def __str__(self):
        return self.sister_organization.name_en
class ProductionUnits(models.Model):
    mother_organization=models.ForeignKey(MotherOrganizations,on_delete=models.PROTECT,related_name='ie_mother_organization_branch')
    sister_organization=models.ForeignKey(SisterOrganizations,on_delete=models.PROTECT,related_name='ie_sister_organizations_branch')
    branch=models.OneToOneField(branch_models.Branches,on_delete=models.PROTECT,related_name='ie_branch')
    short_name=models.CharField(max_length=200)
    class Meta:
        unique_together = ('branch', 'short_name')
    def __str__(self):
        return self.branch.name_en
