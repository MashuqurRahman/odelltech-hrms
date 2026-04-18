from django.db import models
from registration_app.models import user_models
from . import choices
from . import accessory_models, lot_number_models, fabric_models
from datetime import timedelta,date


class TnaHeads(models.Model):
    name = models.CharField(max_length = 150)

class TnaCalulations(models.Model):
    item_type = models.CharField(choices=choices.materiral_type, max_length=150)
    item_origin = models.CharField(choices=choices.supplier_origin, max_length=150)
    material_production_req_days = models.IntegerField()
    material_production_warning_days = models.IntegerField()
    material_production_deadline = models.IntegerField()
    material_transit_req_days = models.IntegerField()
    material_transit_warning_days = models.IntegerField()
    material_transit_deadline = models.IntegerField()
    inventory_req_days=models.IntegerField()
    inventory_warning_days=models.IntegerField()
    inventory_deadline = models.IntegerField()
    production_start_day = models.IntegerField()
    production_warning_day = models.IntegerField()
    production_deadline = models.IntegerField()
    material_approval_req_days = models.IntegerField()
    material_approval_warning_days = models.IntegerField()
    material_approval_deadline = models.IntegerField()


mat_production_choices = (
    ('complete', 'Complete'),
    ('incomplete', 'Incomplete')
)
mat_transit_choices = (
    ('shipped', 'Shipped'),
    ('unshipped', 'Unshipped')
)
mat_inventory_status=(
    ('received','Received'),
    ('checked', 'Checked'),
    ('not_received', 'Not Received'),
    ('partially_recieved','Partially Received'),
    
)
production_status_choices = (
    ('started_all_mat_received','Started With All Mat. Received'),
    ('started_partial_mat_received','Started With Partial Mat. Received'),
    ('queued','Queued'),
)
shipment_status_choices = (
    ('shipped','Shipped'),
    ('not_shipped', 'Not Shipped')
    )
class AccessoriesTNAStatus(models.Model):
    lot = models.ForeignKey(lot_number_models.LotNumbers, on_delete=models.CASCADE, related_name = 'tna_accessories_lot')
    accessories = models.ForeignKey(accessory_models.AccesoriesMaterials, on_delete=models.CASCADE, related_name='tna_status_accessory')
    material_production = models.CharField(choices=mat_production_choices, max_length=150)
    material_transit = models.CharField(choices=mat_transit_choices, max_length=150)
    inventory_status = models.CharField(choices=mat_inventory_status, max_length=150)
   
    mat_production_date = models.DateField()
    mat_transit_date = models.DateField()
    inventory_date = models.DateField()
    

class FabricTNAStatus(models.Model):
    lot = models.ForeignKey(lot_number_models.LotNumbers, on_delete=models.CASCADE, related_name = 'tna_fabric_lot')
    fabric = models.ForeignKey(fabric_models.FabricMaterials, on_delete=models.CASCADE, related_name='tna_status_fabric')
    material_production = models.CharField(choices=mat_production_choices, max_length=150)
    material_transit = models.CharField(choices=mat_transit_choices, max_length=150)
    inventory_status = models.CharField(choices=mat_inventory_status, max_length=150)
   
    mat_production_date = models.DateField()
    mat_transit_date = models.DateField()
    inventory_date = models.DateField()
    
class TNAStatus(models.Model):
    lot = models.ForeignKey(lot_number_models.LotNumbers, on_delete=models.CASCADE, related_name = 'tna_lot')
    shipment_status = models.CharField(choices=shipment_status_choices,max_length=150)
    production_status = models.CharField(choices = production_status_choices, max_length=150)
    shipment_date = models.DateField()
    production_start_date = models.DateField()

    