from django.db import models
from ie_app.models import ie_organization_models,floor_models
from . import choices
from hr_app.models import working_place_models
class Lines(models.Model):
    production_unit=models.ForeignKey(ie_organization_models.ProductionUnits,on_delete=models.PROTECT,related_name='ie_line_branch')
    floor=models.ForeignKey(floor_models.Floor,on_delete=models.PROTECT,related_name='ie_floor')
    line=models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=choices.CATEGORY_CHOICES)
    hr_line=models.OneToOneField(working_place_models.WorkingPlace,on_delete=models.PROTECT,related_name="hr_line")

    class Meta:
        unique_together = ('production_unit', 'floor', 'line', 'category')
        
    def __str__(self):
        return f"{self.line} - {self.get_category_display()}"
