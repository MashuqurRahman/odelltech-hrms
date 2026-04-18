from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from . import purchase_order_models, registered_department_models
from .registered_department_models import UserHistory
from django.core.validators import MinValueValidator
from datetime import datetime
from . import size_scale_models
from django.db.models import Sum
from . import budget_models
from django.apps import apps
class LotNumbers(UserHistory):
    purchase_number = models.ForeignKey('PurchaseOrders', related_name='lot_numbers_purchange_order', on_delete=models.CASCADE)
    shipment_date = models.DateField()
    fri_date = models.DateField()
    quantity = models.IntegerField(validators=[MinValueValidator(0)])
    lot_number = models.IntegerField()
    value = models.FloatField(validators=[MinValueValidator(0)])
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='lot_number_department', blank=True, null=True,on_delete=models.PROTECT)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)    
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='lot_number_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='lot_number_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='lot_number_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='lot_number_branch',blank=True, null=True, on_delete=models.PROTECT)

   
    
    def __str__(self):
        return ("PO :{} Lot :{} ".format(self.purchase_number, self.lot_number))
    
    class Meta:
        unique_together = ('purchase_number', 'lot_number',)

    @property
    def calculate_value(self):
        return self.quantity * self.purchase_number.confirm_unit_price
    @property
    def till_now_shiped(self):
        from . import export_request_models
        shipped = (
            export_request_models.ExportSizewiseQuantity.objects
            .filter(size_scales__lot_number=self)
            .aggregate(total=Sum("com_qty"))
            .get("total")
        )
        return shipped or 0 
    @property
    def till_now_shiped_value(self):
        from . import export_request_models
        shipped = export_request_models.ExportSizewiseQuantity.objects.filter(size_scales__lot_number=self)
        now_shiped_value=0
        for item in shipped:
            now_shiped_value+=item.com_qty*item.adjustment_price
        
        return now_shiped_value or 0 

    @property
    def balance_qty(self):
        qty = self.quantity or 0
        return qty - self.till_now_shiped

    @property
    def budget_names(self):
        return budget_models.Budgets.objects.filter(style__id=self.purchase_number.style.id).values_list('budget_name__name', flat=True).first()
    
    @property
    def has_sizescale(self):
        obj = size_scale_models.SizeScales.objects.filter(lot_number=self)
        if len(obj) > 0:
            sizescale = True
        else:
            sizescale = False
        return sizescale
