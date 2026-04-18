from django.db import models
from sample_app.models import sample_models

class SampleSizes(models.Model):
    sample = models.ForeignKey('Samples', on_delete=models.PROTECT, related_name='sample_sizes_samples')
    color = models.CharField(max_length=20)
    size = models.CharField(max_length=20)
    quantity = models.IntegerField()
    submission_quantity = models.IntegerField(null=True,blank=True,)

    @property
    def chnage_log(self):
        chnage= sample_models.SampleChangeLog.objects.filter(object_id=self.id)
        return chnage