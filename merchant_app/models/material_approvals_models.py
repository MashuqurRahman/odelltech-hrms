from django.db import models
from merchant_app.models import fabric_models, accessory_models

fabric_color_checklist = (
    ('', '--SELECT--'),
    ('not_submitted', 'Not Submitted'),
    ('under_development', 'Under Development'),
    ('developed', 'Developed'),
    ('dispatched', 'Dispatched'),
)

buyer_status_fabric_check_list = (
    ('', '--SELECT--'),
    ('Dispatched', 'Dispatched'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
    ('Not Submitted', 'Not Submitted')
)

class FabricOrderCheckLists(models.Model):
    item = models.ForeignKey(fabric_models.FabricMaterials, on_delete=models.PROTECT, related_name='fabric_order_check_lists_fabric_materials')
    style = models.ForeignKey('Styles', on_delete=models.PROTECT, related_name='fabric_order_check_lists_styles')
    color = models.CharField(max_length=50)
    development_status = models.CharField(max_length=50, choices=fabric_color_checklist, default = 'not_submitted' )
    buyer_status = models.CharField(max_length=50, choices=buyer_status_fabric_check_list,default='Not Submitted')
    buyer_feedback = models.CharField(max_length=250, blank=True, null=True)
    buyer_feedback_date = models.DateField( blank=True, null=True)
    tentative_feedback_date = models.DateField()
    number_of_attempts = models.IntegerField(null=True, blank=True)
    feedback_dead_line = models.DateField()

class AccessoryOrderCheckLists(models.Model):
    item = models.ForeignKey(accessory_models.AccesoriesMaterials, on_delete=models.PROTECT, related_name='accessory_order_check_lists_accessory_materials')
    style = models.ForeignKey('Styles', on_delete=models.PROTECT, related_name='accessory_order_check_lists_styles')
    color = models.CharField(max_length=50)
    development_status = models.CharField(max_length=50, choices=fabric_color_checklist,default='not_submitted')
    buyer_status = models.CharField(max_length=50, choices=buyer_status_fabric_check_list,default='Not Submitted')
    buyer_feedback = models.CharField(max_length=250)
    buyer_feedback_date = models.DateField()
    tentative_feedback_date = models.DateField()
    number_of_attempts = models.IntegerField(null=True, blank=True)
    feedback_dead_line = models.DateField()