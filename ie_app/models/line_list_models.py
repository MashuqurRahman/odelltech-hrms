from django.db import models
from hr_app.models import working_place_models
from ..models import ie_organization_models

class Line(models.Model):
    name = models.CharField(max_length=140)
    working_place = models.ForeignKey(working_place_models.WorkingPlace, on_delete=models.PROTECT,related_name='line_branch_user',)
    branch = models.ForeignKey(ie_organization_models.ProductionUnits, on_delete=models.PROTECT, related_name='line_branch_user', blank=True, null=True)
    sister_organization = models.ForeignKey(ie_organization_models.SisterOrganizations, on_delete=models.PROTECT, related_name='line_sister_organization_user', blank=True, null=True)
    mother_organization = models.ForeignKey(ie_organization_models.MotherOrganizations, on_delete=models.PROTECT, related_name='line_mother_organization_user', blank=True, null=True)

    def __str__(self):
        return self.name
    