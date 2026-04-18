
from mother_organization_app.models import mother_organization_models,sister_organization_models,branch_models
from ..models import ie_organization_models,floor_models,line_models
from django.db import models
from registration_app.models import user_models
from . import choices


class IEUsers(models.Model):
    user=models.OneToOneField(user_models.Users,on_delete=models.PROTECT,related_name='ie_user_management')
    user_type=models.CharField(max_length=250,choices=choices.user_admin)
    mother_organization=models.ForeignKey(ie_organization_models.MotherOrganizations,on_delete=models.PROTECT,related_name='ie_mother_organization_user',blank=True,null=True)
    sister_organization=models.ForeignKey(ie_organization_models.SisterOrganizations,on_delete=models.PROTECT,related_name='ie_sister_organization_user',blank=True,null=True)
    production_unit=models.ForeignKey(ie_organization_models.ProductionUnits,on_delete=models.PROTECT,related_name='ie_branch_user',blank=True,null=True)
    floor=models.ForeignKey(floor_models.Floor,on_delete=models.PROTECT,related_name="ie_user_floor",blank=True,null=True)
    line=models.ForeignKey(line_models.Lines,on_delete=models.PROTECT,related_name="ie_user_line",blank=True,null=True)
    def __str__(self):
        return self.user