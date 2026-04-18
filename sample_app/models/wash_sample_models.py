from django.db import models
from merchant_app.models import wash_models,supplier_models,choices
from sample_app.models import sample_models
from registration_app.models import user_models
acknowledgement_status = (
    ("", "--SELECT--"),
    ('YES', 'YES'),
    ('NO', 'NO')
)

class WashSamples(models.Model):
    sample = models.OneToOneField(sample_models.Samples, on_delete=models.PROTECT, related_name='wash_samples_samples')
    name = models.ForeignKey(supplier_models.Suppliers, related_name="wash_samples_supplier", on_delete=models.PROTECT)
    plant_type = models.CharField(max_length=100, choices=choices.washing_plant_type, null=True, blank=True)
    plant_origin = models.CharField(max_length=150, choices=choices.washing_plant_origin,null=True, blank=True)
    process_details = models.TextField()
    supportive_documents = models.FileField(blank=True, null=True, upload_to ='sample/washing/documents/')
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='wash_samples_create_by_user',)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, null=True, blank=True, related_name='wash_samples_updated_user')

    @property
    def chnage_log(self):
        chnage= sample_models.SampleChangeLog.objects.filter(object_id=self.id)
        return chnage


    