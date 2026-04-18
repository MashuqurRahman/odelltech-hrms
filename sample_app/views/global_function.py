from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from sample_app.models import sample_models, sample_size_quantity_models, sample_department_models, fabric_samples_models, accessory_samples_models, wash_sample_models, embroidery_sample_models, print_sample_models,sample_user_management_models
from merchant_app.models import wash_models, embroidery_models, print_models,accessory_unit_models,fabric_models,accessory_models
from sample_app.forms import sample_forms
from django.forms import formset_factory
from datetime import datetime, timedelta
from django.utils import timezone
from django.http import JsonResponse


def sample__material_rcv_status(sample):
    material_rcv_status_check_date=datetime.now() + timedelta(days=3)
    material_rcv_status_check_date2=datetime.now() + timedelta(days=2)
    material_rcv_status_check_date3=datetime.now() + timedelta(days=1)
    rcv_status=False
    if sample.planned_sewing_date == material_rcv_status_check_date.date() or sample.planned_sewing_date == material_rcv_status_check_date2.date()  or sample.planned_sewing_date == material_rcv_status_check_date3.date():
        if fabric_samples_models.FabricSamples.objects.filter(sample=sample):
            fabric_material_rcv_status=fabric_samples_models.FabricSamples.objects.filter(sample=sample,material_receive_date_sample=None)|fabric_samples_models.FabricSamples.objects.filter(sample=sample).exclude(remarks='N/A').exclude(remarks=None)
            if fabric_material_rcv_status:
                rcv_status=True
        else:
           fabric_package_rcv_status = sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='fabric_package',material_receive_date_sample=None)|sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='fabric_package').exclude(remarks='N/A').exclude(remarks=None)
           if fabric_package_rcv_status:
                rcv_status=True
        if accessory_samples_models.AccessorySamples.objects.filter(sample=sample):
            accessory_material_rcv_status=accessory_samples_models.AccessorySamples.objects.filter(sample=sample,material_receive_date_sample=None)|accessory_samples_models.AccessorySamples.objects.filter(sample=sample).exclude(remarks='N/A').exclude(remarks=None)
            if accessory_material_rcv_status:
                rcv_status=True
        else:
            accessory_package_rcv_status = sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='accessory_package',material_receive_date_sample=None)|sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='accessory_package').exclude(remarks='N/A').exclude(remarks=None)
            if accessory_package_rcv_status:
                rcv_status=True  
    else:
        if fabric_samples_models.FabricSamples.objects.filter(sample=sample):
            
            fabric_material_rcv_status=fabric_samples_models.FabricSamples.objects.filter(sample=sample).exclude(remarks='N/A').exclude(remarks=None)
            if fabric_material_rcv_status:
                rcv_status=True
        else:
           
           fabric_package_rcv_status = sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='fabric_package').exclude(remarks='N/A').exclude(remarks=None)
           if fabric_package_rcv_status:
                rcv_status=True
        if accessory_samples_models.AccessorySamples.objects.filter(sample=sample):
           
            accessory_material_rcv_status=accessory_samples_models.AccessorySamples.objects.filter(sample=sample).exclude(remarks='N/A').exclude(remarks=None)
            if accessory_material_rcv_status:
                rcv_status=True
        else:
            accessory_package_rcv_status = sample_models.SampleCombinedMaterialDetails.objects.filter(sample=sample,material_type='accessory_package').exclude(remarks='N/A').exclude(remarks=None)
            if accessory_package_rcv_status:
                rcv_status=True  
    return rcv_status