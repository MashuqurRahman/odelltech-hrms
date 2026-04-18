from django.db import models
from merchant_app.models import accessory_models, accessory_unit_models
from sample_app.models import sample_models
import datetime
acknowledgement_status = (
    ("", "--SELECT--"),
    ('YES', 'YES'),
    ('NO', 'NO')
)

class AccessorySamples(models.Model):
    sample = models.ForeignKey(sample_models.Samples, on_delete=models.PROTECT, related_name='accessory_samples_samples')
    accessory = models.ForeignKey(accessory_models.Accesories, on_delete=models.PROTECT, related_name='accessory_samples_fabric_materials')
    accessory_receiving_status = models.CharField(max_length=20, choices=acknowledgement_status, null=True, blank=True)
    accessory_deliverable_quantity_merchant = models.FloatField(null=True, blank=True)
    accessory_unit_merchant = models.ForeignKey(accessory_unit_models.AccessoryUnits, on_delete=models.PROTECT, related_name='accessory_samples_merchant_accessory_unit',)
    accessory_required_quantity_sample = models.FloatField(null=True, blank=True)
    accessory_unit_sample = models.ForeignKey(accessory_unit_models.AccessoryUnits, on_delete=models.PROTECT, related_name='accessory_samples_accessory_sample_unit', null=True, blank=True)
    accessory_quality_used = models.TextField(null=True, blank=True)
    edd = models.DateField(default=datetime.date.today)
    consumption = models.FloatField()
    wastage = models.FloatField()
    accessory_description = models.CharField(max_length=150,null=True, blank=True) 
    material_receive_date_sample=models.DateField(null=True, blank=True)
    remarks=models.CharField(null=True, blank=True,max_length=250,default='N/A')
    class Meta:
        unique_together = ('sample','accessory','accessory_description')


    @property
    def total_uses(self): 
        total=self.consumption + (self.consumption * self.wastage / 100)
        return total

    @property
    def accessory_material_rcv_status(self):

        if self.accessory_required_quantity_sample is  None or self.accessory_required_quantity_sample == 0:
            return "Not Received"
        
        elif  (self.accessory_required_quantity_sample is not None or self.accessory_required_quantity_sample!=0) and (self.accessory_required_quantity_sample< self.accessory_deliverable_quantity_merchant) :

            return 'Partial'
        
        elif self.accessory_required_quantity_sample >= self.accessory_deliverable_quantity_merchant:
            return 'Received'
        
        else:
            return '#Error'


    @property
    def chnage_log(self):
        chnage= sample_models.SampleChangeLog.objects.filter(object_id=self.id,model_name='AccessorySamples')
        return chnage
   
    