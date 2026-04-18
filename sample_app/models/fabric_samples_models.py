from django.db import models
from merchant_app.models import fabric_models, fabric_unit_models, choices
from sample_app.models import sample_models
import datetime
from datetime import timedelta
from django.utils import timezone
acknowledgement_status = (
    ("", "--SELECT--"),
    ('YES', 'YES'),
    ('NO', 'NO')
)

class FabricSamples(models.Model):
    sample = models.ForeignKey(sample_models.Samples, on_delete=models.CASCADE, related_name='fabric_samples_samples')
    fabric = models.ForeignKey(fabric_models.Fabrics, on_delete=models.PROTECT, related_name='fabric_samples_fabric_materials',null=True, blank=True)
    fabric_application = models.ForeignKey(fabric_models.FabricApplications,on_delete=models.PROTECT,related_name='fabric_application_for_sample',null=True)
    fabric_category = models.ForeignKey(fabric_models.FabricCategories,on_delete=models.PROTECT,related_name='fabric_category_sample',blank=True, null=True)
    fabric_composition=models.TextField(null=True, blank=True)
    receiving_status = models.CharField(max_length=20, choices=acknowledgement_status, null=True, blank=True)
    deliverable_quantity_merchant = models.FloatField(null=True, blank=True)
    unit_merchant = models.ForeignKey(fabric_unit_models.FabricUnits, on_delete=models.PROTECT, related_name='fabric_samples_merchant_fabric_unit', null=True, blank=True)
    received_quantity_sample = models.FloatField(null=True, blank=True, default=0)
    unit_sample = models.ForeignKey(fabric_unit_models.FabricUnits, on_delete=models.PROTECT, related_name='fabric_samples_fabric_sample_unit', null=True, blank=True)
    quality_used = models.TextField(null=True, blank=True)
    edd = models.DateField(default=datetime.date.today)
    consumption = models.FloatField()
    wastage = models.FloatField()
    material_receive_date_sample=models.DateField(null=True, blank=True)
    remarks=models.CharField(null=True, blank=True,max_length=250,default='N/A')
    class Meta:
        unique_together = ('sample','fabric','fabric_application')
    @property
    def fabric_material_rcv_status(self):
        if self.received_quantity_sample is  None or self.received_quantity_sample == 0:
            return "Not Received"
        elif  (self.received_quantity_sample is not None or self.received_quantity_sample!=0) and (self.received_quantity_sample < self.deliverable_quantity_merchant) :
            return 'Partial'
        elif self.received_quantity_sample >= self.deliverable_quantity_merchant:
            return 'Received'
        
        else:
            return '#Error'
    
    @property
    def total_uses(self):
        total=self.consumption + (self.consumption * self.wastage / 100)
        return total
    @property
    def status(self):
        temp=False
        material_rcv_status_check_date=timezone.now().date()  + timedelta(days=3)
        material_rcv_status_check_date2=timezone.now().date()  + timedelta(days=2)
        material_rcv_status_check_date3=timezone.now().date()  + timedelta(days=1)
        if self.sample.planned_sewing_date:
            if self.sample.planned_sewing_date == material_rcv_status_check_date or self.sample.planned_sewing_date == material_rcv_status_check_date2  or self.sample.planned_sewing_date == material_rcv_status_check_date3:
                if self.material_receive_date_sample == None:
                    temp=True
                else:
                    temp=False
        return temp

    @property
    def chnage_log(self):
        chnage= sample_models.SampleChangeLog.objects.filter(object_id=self.id,model_name='FabricSamples')
        return chnage