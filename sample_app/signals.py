from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from .models import sample_models,fabric_samples_models,accessory_samples_models,embroidery_sample_models,print_sample_models,sample_size_quantity_models,wash_sample_models
from sample_app.models.fabric_samples_models import FabricSamples
from sample_app.models.accessory_samples_models import AccessorySamples
from sample_app.models.embroidery_sample_models import EmbroiderySamples
from sample_app.models.print_sample_models import PrintSamples
from sample_app.models.sample_size_quantity_models import SampleSizes
from sample_app.models.wash_sample_models import WashSamples
from .middleware import sample_middleware
from django.apps import apps
# not_submitted
import datetime

@receiver(post_save, sender=fabric_samples_models.FabricSamples)
@receiver(post_save, sender=accessory_samples_models.AccessorySamples)
@receiver(post_save, sender=embroidery_sample_models.EmbroiderySamples)
@receiver(post_save, sender=print_sample_models.PrintSamples)
@receiver(post_save, sender=sample_size_quantity_models.SampleSizes)
@receiver(post_save, sender=wash_sample_models.WashSamples)
def track_new_object(sender, instance, created, **kwargs):
    control = instance.sample
    # print('instance',instance.__class__.__name__)
    if control.sample_status_merchant_end == 'not_submitted':
        return
    # print('sender',sender.__name__)
    if sender.__name__ == FabricSamples:
        obj=FabricSamples.objects.get(id=instance.id)
    request=sample_middleware.get_current_request()
    if created:  # New object created
        print('sender2',sender)
        print('instance2',instance.__class__.__name__)
        sample_models.SampleChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name='N/A',old_value='N/A',new_value='N/A',changed_at=datetime.datetime.now(),changed_by=request.user,action='created')

# @receiver(post_delete, sender=fabric_samples_models.FabricSamples)
# @receiver(post_delete, sender=accessory_samples_models.AccessorySamples)
# @receiver(post_delete, sender=embroidery_sample_models.EmbroiderySamples)
# @receiver(post_delete, sender=print_sample_models.PrintSamples)
# @receiver(post_delete, sender=sample_size_quantity_models.SampleSizes)
# @receiver(post_delete, sender=wash_sample_models.WashSamples)
# def track_deleted_object(sender, instance, **kwargs):
#     control = instance.sample
#     print('instance',instance.__class__.__name__)
#     if control.sample_status_merchant_end == 'not_submitted':
#         return
#     # print('sender',sender.__name__)object_id=int(instance.id),
#     if sender.__name__ == FabricSamples:
#         obj=FabricSamples.objects.get(id=instance.id)
#     request=sample_middleware.get_current_request()
#     # New object created
#     print('sender2',sender)
#     print('instance2',instance.__class__.__name__)
#     sample_models.SampleChangeLog.objects.create(model_name=sender.__name__,object_id=int(instance.id),field_name='N/A',old_value='N/A',new_value='N/A',changed_at=datetime.datetime.now(),changed_by=request.user,action='created')