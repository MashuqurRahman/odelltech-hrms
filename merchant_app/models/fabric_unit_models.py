from django.db import models

class FabricUnits(models.Model):
    name = models.CharField(max_length=150)
    is_base_unit = models.BooleanField(default=False)

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        
        if self.is_base_unit == True:
            units = FabricUnits.objects.filter(is_base_unit = True).exclude(id=self.id).update(is_base_unit=False)
        
        super(FabricUnits, self).save(*args, **kwargs)

class FabricUnitConversion(models.Model):
    from_unit = models.ForeignKey(FabricUnits, on_delete=models.PROTECT, related_name='fabric_from_unit')
    to_unit = models.ForeignKey(FabricUnits, on_delete=models.PROTECT, related_name='fabric_to_unit')
    measurement = models.FloatField()

    class Meta:
        unique_together = ('from_unit','to_unit',)

    def __str__(self):
        return f'{self.from_unit} to {self.to_unit}'