from django.db import models
from merchant_app.models import embroidery_models
from sample_app.models import sample_models
from registration_app.models import user_models 
acknowledgement_status = (
    ("", "--SELECT--"),
    ('YES', 'YES'),
    ('NO', 'NO')
)

class EmbroiderySamples(models.Model):
    sample = models.OneToOneField(sample_models.Samples, on_delete=models.PROTECT, related_name='embroidery_samples_samples')
    name = models.CharField(max_length=100)
    process_details = models.TextField()
    supportive_documents = models.FileField(blank=True, null=True, upload_to ='sample/embroidery/documents/')
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='embroidery_samples_create_by_user',)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, null=True, blank=True, related_name='embroidery_samples_updated_user')
    
    @property
    def chnage_log(self):
        chnage= sample_models.SampleChangeLog.objects.filter(object_id=self.id)
        return chnage