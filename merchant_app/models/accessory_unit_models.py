from django.db import models
from . import choices
class AccessoryUnitTypes(models.Model):
    type = models.CharField(max_length=150, unique=True)
    base_unit = models.ForeignKey('AccessoryUnits', on_delete=models.CASCADE, related_name = 'base_unit_type', blank=True, null=True)

    def __str__(self):
        return self.type
    
class AccessoryUnits(models.Model):
    type = models.ForeignKey(AccessoryUnitTypes, on_delete=models.CASCADE, related_name='accessory_units_accessory_unit_types')
    name = models.ForeignKey('GlobalUnits', on_delete=models.CASCADE, related_name = 'base_unit_type', blank=True, null=True)
    class Meta:
        unique_together=('name','type')
    def __str__(self):
        # return "{} {} {}".format(self.type, self.name.name,self.name.unit_category)
        return "{}".format (self.name.name)
 
class AccessoryUnitConversions(models.Model):
    type = models.ForeignKey(AccessoryUnitTypes, on_delete=models.CASCADE, related_name='accessory_unit_conversions_accessory_unit_types')
    from_unit = models.ForeignKey(AccessoryUnits, on_delete=models.CASCADE, related_name='from_unit_accessory_unit_conversions_accessory_units')
    to_unit = models.ForeignKey(AccessoryUnits, on_delete=models.CASCADE, related_name='to_unit_accessory_unit_conversions_accessory_units')
    co_efficient_multiply_factor = models.FloatField()
    
    class Meta:
        unique_together=('from_unit','to_unit','type')
        
    def __str__(self):
        return f'Coefficient Multiply Factor: {self.co_efficient_multiply_factor}, From Unit: {self.from_unit.name}, To Unit: {self.to_unit.name}, Type: {self.type.type}'   


class GlobalUnits(models.Model):
    name = models.CharField(max_length=100)
    unit_category=models.CharField(choices=choices.unit_categary,max_length=100)

    def __str__(self):
        return "{} {}".format(self.unit_category,self.name)
    
class GlobalConversion(models.Model):
    from_unit = models.ForeignKey(GlobalUnits, on_delete=models.CASCADE, related_name='from_unit_conversions_accessory_units')
    to_unit = models.ForeignKey(GlobalUnits, on_delete=models.CASCADE, related_name='to_unit_conversions_accessory_units')
    co_efficient_multiply_factor = models.FloatField()
    unit_category=models.CharField(choices=choices.unit_categary,max_length=100)