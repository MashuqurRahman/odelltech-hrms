from django.db import models
from ie_app.models import ie_organization_models
class Floor(models.Model):
    production_unit=models.ForeignKey(ie_organization_models.ProductionUnits,on_delete=models.PROTECT,related_name='ie_floor_branch')
    name=models.CharField(max_length=200,)
    def __str__(self):
        return self.name