from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from . import choices
from django.db import models
from registration_app.models import user_models
from hr_app.models import employee_models
from ..models import registered_department_models,merchant_team_models,style_models, purchase_order_models, lot_number_models,fabric_models
from .registered_department_models import UserHistory
from django.core.validators import MinValueValidator
from django.apps import apps
from django.db.models import Sum
class SizeScales(UserHistory):
    style_number = models.ForeignKey(style_models.Styles, on_delete = models.PROTECT, related_name='size_style_number')
    purchase_order_number = models.ForeignKey("PurchaseOrders", on_delete = models.PROTECT,  related_name='size_po_number')
    lot_number = models.ForeignKey("LotNumbers", on_delete = models.PROTECT,  related_name='size_lot_number', null=True, blank=True)
    color = models.CharField(max_length = 120, null=True, blank=True)
    size = models.CharField(max_length = 120, null=True, blank=True)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(0)], null=True, blank=True)
    unit_price = models.FloatField(blank=True, null=True)
    inseam=models.PositiveIntegerField(validators=[MinValueValidator(0)], null=True, blank=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='size_department', blank=True, null=True,on_delete=models.PROTECT)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)    
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='size_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='size_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='size_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='size_branch',blank=True, null=True, on_delete=models.PROTECT)
    sku_no = models.CharField(blank=True, null=True,max_length=200)

    # class Meta:
    #     unique_together = ('lot_number','color','size','quantity','unit_price')
    @property
    def fabrication(self):
        fabric_costing_obj = fabric_models.FabricsCostings.objects.filter(style=self.style_number)
        if not fabric_costing_obj:
            return "N/A"
        
        parts = [f"{i+1}. {fabric.fabric}" for i, fabric in enumerate(fabric_costing_obj)]
        return " | ".join(parts)

    @property
    def balance(self):
        ExportSizewiseQuantity = apps.get_model('merchant_app', 'ExportSizewiseQuantity')
        result = ExportSizewiseQuantity.objects.filter(size_scales=self).aggregate(total=Sum('export_qty'))
        total_exported = result['total'] or 0
        return int((self.quantity or 0) - total_exported)
