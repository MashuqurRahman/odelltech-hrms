from email.policy import default
from pyexpat import model
from unittest.util import _MAX_LENGTH
from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import department_models

from merchant_app.models import merchant_team_models,style_models,purchase_order_models,fabric_models,wash_models,supplier_models,fabric_unit_models,accessory_unit_models,procurement_models,accessory_models,budget_models,sales_contract_models,terms_condition_models,merchant_team_user_models,merchant_team_models,print_models,embroidery_models

from f_nd_b_app.models import files_models
from merchant_app.models import merchant_team_models,style_models,purchase_order_models,fabric_models,wash_models,supplier_models,fabric_unit_models,accessory_unit_models,procurement_models,accessory_models,budget_models,sales_contract_models,terms_condition_models,merchant_team_user_models,merchant_team_models,print_models

from registration_app.models import user_models
from datetime import datetime 
from datetime import date, timedelta
from .registered_department_models import UserHistory
# from . import choices
# from ..views.unit_convert import *
from django.db.models import Sum, Avg, Count, Min, Max

supplier_type=(
    ("", "--SELECT--"),
    ("nominated","Nominated"),
    ("own_source","Own Source"),
    ("foc","FOC"),
    # ('by_cash','*By Cash'),
)
class SupplierPIs(UserHistory):
    pi_no = models.CharField(max_length=150,unique=True)
    pi_value = models.FloatField()
    pi_receive_date = models.DateField()
    supplier=models.ForeignKey(supplier_models.Suppliers,on_delete=models.PROTECT,related_name='pi_supplier_create')
    supplier_type=models.CharField(max_length=150,choices=supplier_type)
    tenor=models.ForeignKey(terms_condition_models.PaymentTerms,related_name='pi_tenor',on_delete=models.PROTECT)
    team=models.ForeignKey(merchant_team_models.MerchantTeams,related_name='pi_team',on_delete=models.PROTECT)
    def __str__(self):
        return str(self.pi_no)
    


class SupplierPiFabrics(UserHistory):
    fabric=models.ForeignKey(procurement_models.FabricBookings,on_delete=models.PROTECT,related_name='fabric_booking', null=True)
    fabric_specification=models.ForeignKey(procurement_models.FabricBookingsSpecification,on_delete=models.PROTECT,related_name='fabric_booking_specification',null=True)
    budgeted_fabric=models.ForeignKey(fabric_models.ConsolidatedFabricBudgets,on_delete=models.PROTECT,related_name="fabric_budget_booking")
    pi=models.ForeignKey(SupplierPIs,on_delete=models.PROTECT,related_name="pi_supplier_booking")
    received_qty=models.FloatField()
    unit = models.ForeignKey(fabric_unit_models.FabricUnits, related_name='fabric_units_pi', on_delete=models.PROTECT)


    def __str__(self):
        return str(self.pi)
    
    @property
    def fabric_pi_value(self):
        return self.received_qty*self.budgeted_fabric.cost_per_unit
    
class SupplierPIAccessories(UserHistory):
    accessory=models.ForeignKey(procurement_models.AccessoryBookings,on_delete=models.PROTECT,related_name='accessory_booking', null=True)
    accessory_specification=models.ForeignKey(procurement_models.AccessoryBookingsSpecification,on_delete=models.PROTECT,related_name="specification_accsory")
    budgeted_accessory=models.ForeignKey(accessory_models.ConsolidatedAccessoryBudgets,on_delete=models.PROTECT,related_name="accessory_budget_booking")
    pi=models.ForeignKey(SupplierPIs,on_delete=models.PROTECT,related_name="pi_supplier_accessory_booking")
    received_qty=models.FloatField()
    unit = models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='accessory_units_pi', on_delete=models.PROTECT)


    def __str__(self):
        return str(self.pi)
    
    @property
    def accessory_pi_value(self):
        return self.received_qty*self.budgeted_accessory.cost_per_unit
class SupplierPIWash(UserHistory):
    wash=models.ForeignKey(procurement_models.WashBookings,on_delete=models.PROTECT,related_name='wash_booking_create',)
    pi=models.ForeignKey(SupplierPIs,on_delete=models.PROTECT,related_name="pi_supplier_wash_booking")
    gmts_qty=models.FloatField()
    budgeted_wash=models.ForeignKey(wash_models.ConsolidatedWashBudgets,on_delete=models.PROTECT,related_name="wash_booking_budget")
    # unit = models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='accessory_units_pi', on_delete=models.PROTECT)
    def __str__(self):
        return str(self.pi)
class SupplierPIPrint(UserHistory):
    print=models.ForeignKey(procurement_models.PrintBookings,on_delete=models.PROTECT,related_name='print_booking_create',)
    pi=models.ForeignKey(SupplierPIs,on_delete=models.PROTECT,related_name="pi_supplier_print_booking")
    gmts_qty=models.FloatField()
    budgeted_print=models.ForeignKey(print_models.ConsolidatedPrintBudget,on_delete=models.PROTECT,related_name="print_booking_budget")
    # unit = models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='accessory_units_pi', on_delete=models.PROTECT)
    def __str__(self):
        return str(self.pi)
class SupplierPIEmbroidery(UserHistory):
    embroidery=models.ForeignKey(procurement_models.EmbroideryBookings,on_delete=models.PROTECT,related_name='embroidery_booking_create',)
    pi=models.ForeignKey(SupplierPIs,on_delete=models.PROTECT,related_name="pi_supplier_embroidery_booking")
    gmts_qty=models.FloatField()
    budgeted_embroidery=models.ForeignKey(embroidery_models.ConsolidatedEmbroideryBudgets,on_delete=models.PROTECT,related_name="embroidery_booking_budget")
    # unit = models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='accessory_units_pi', on_delete=models.PROTECT)
    def __str__(self):
        return str(self.pi)

class SupplierDocuments(UserHistory):
    pi=models.ForeignKey(SupplierPIs,on_delete=models.PROTECT,related_name="pi_supplier_document_booking")
    documents=models.FileField(blank=True, null=True, upload_to ='merchandising/pi/')
class SupplierBudget(UserHistory):
    pi=models.OneToOneField(SupplierPIs,on_delete=models.PROTECT,related_name="pi_supplier_budget")
    budget=models.ForeignKey(budget_models.BudgetNames,on_delete=models.PROTECT,related_name='budget_supplier')
class SupplierSalesContract(UserHistory):
    pi=models.ForeignKey(SupplierPIs,on_delete=models.PROTECT,related_name="pi_supplier_sales_contract")
    sales_contract=models.ForeignKey(sales_contract_models.BuyerSalesContracts,on_delete=models.PROTECT,related_name='pi_sales_contract')
class SupplierBooking(UserHistory):
    pi=models.ForeignKey(SupplierPIs,on_delete=models.PROTECT,related_name="pi_booking")
    booking=models.ForeignKey(procurement_models.Bookings,on_delete=models.PROTECT,related_name='pi_booking')


