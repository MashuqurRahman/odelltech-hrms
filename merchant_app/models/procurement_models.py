from email.policy import default
from pyexpat import model
from unittest.util import _MAX_LENGTH
from django.core.exceptions import ValidationError
from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import department_models
from merchant_app.models import merchant_team_models,style_models,purchase_order_models,fabric_models,wash_models,supplier_models,fabric_unit_models,accessory_unit_models,procurement_models,budget_models
from registration_app.models import user_models
from datetime import datetime 
from datetime import date, timedelta
from .registered_department_models import UserHistory
# from . import choices
# from ..views.unit_convert import *
import time
from django.apps import apps

ts = time.time()
from django.db.models import Sum, Avg, Count, Min, Max

supplier_orgin = (
    ('', '--SELECT--'),
    ('Imported', 'Imported'),
    ('Local', 'Local'),
    ('EPZ', 'EPZ'),
)

class CompanyAddress(UserHistory):
    name = models.CharField(max_length=100)
    section_address = models.CharField(max_length=150, default=None)
    division = models.ForeignKey('mother_organization_app.Divisions', on_delete=models.PROTECT, related_name='companyaddress_division', null=True)
    district = models.ForeignKey('mother_organization_app.Districts', on_delete=models.PROTECT, related_name='companyaddress_districs', null=True)
    thana = models.ForeignKey('mother_organization_app.Thanas', on_delete=models.CASCADE, related_name='companyaddress_thana', null=True)
    email=models.EmailField(blank=True,null=True)
    phone=models.IntegerField(blank=True,null=True)

    def __str__(self):
        return str(self.name)
    
    

    
    
class Bookings(UserHistory):
    booking_number = models.CharField(max_length=100)
    btb_supplier=models.ForeignKey(supplier_models.Suppliers,on_delete=models.PROTECT,related_name='fabric_booking',null=True, blank=True)
    original_supplier=models.ForeignKey(supplier_models.Suppliers,on_delete=models.PROTECT,related_name='original_supplier_booking',null=True, blank=True)
    # fabric_unit= models.ForeignKey(fabric_unit_models.FabricUnits, related_name='booking_fabric_units', on_delete=models.PROTECT,null=True, blank=True)
    # accessory_unit= models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='accessory_booking_fabric_units', on_delete=models.PROTECT,null=True, blank=True)
    pi_address=models.ForeignKey(CompanyAddress,on_delete=models.PROTECT,related_name='booking_pi_address',)
    warehouse=models.ForeignKey(CompanyAddress,on_delete=models.PROTECT,related_name='factory_booking')
    team=models.ForeignKey(merchant_team_models.MerchantTeams,on_delete=models.PROTECT,related_name='team_booking')
    # fabric_item=models.ForeignKey('ConsolidatedFabricBudgets',on_delete=models.PROTECT,related_name='item_booking', null=True, blank=True)
    # accessory_item=models.ForeignKey('ConsolidatedAccessoryBudgets',on_delete=models.PROTECT,related_name='accessory_booking', null=True, blank=True)
    # wash_item=models.ForeignKey('ConsolidatedWashBudgets',on_delete=models.PROTECT,related_name='wash_booking', null=True, blank=True)
    # cost_per_unit=models.FloatField(null=True, blank=True) 
    # currency=models.ForeignKey('Currancyrates',on_delete=models.PROTECT,related_name = 'procurement_currancy', blank=True, null=True)
    budget=models.ForeignKey(budget_models.BudgetNames,on_delete=models.PROTECT,related_name='booking_budget')
    supplier_info=models.TextField(blank=True, null=True)
    remarks=models.TextField(blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='procurement_mother_organization',on_delete=models.PROTECT,blank=True, null=True)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='procurement_organization_branch', on_delete=models.PROTECT,blank=True, null=True)
    branch = models.ForeignKey(branch_models.Branches, related_name='procurement_department_branch', on_delete=models.PROTECT,blank=True, null=True)
    supplier_origin = models.CharField(max_length=150, choices=supplier_orgin, null=True)

    def delete(self, *args, **kwargs):

        SupplierBookingPIs = apps.get_model('merchant_app', 'SupplierBooking')
        if SupplierBookingPIs.objects.filter(booking=self).exists():
            raise ValidationError("Booking Has PI.Can not be deleted")
        super().delete(*args, **kwargs)
            
            
    def save(self, *args, **kwargs):
       
        super(Bookings, self).save(*args, **kwargs)

    def __str__(self):
        return str(self.booking_number)
class FabricBookings(UserHistory):
    bookings=models.ForeignKey(Bookings,on_delete=models.CASCADE,related_name='fabric_procurement')
    fabric_item=models.ForeignKey('ConsolidatedFabricBudgets',on_delete=models.PROTECT,related_name='item_booking', null=True, blank=True)
    cost_per_unit=models.FloatField(null=True, blank=True) 

    def save(self, *args, **kwargs):
        if self.cost_per_unit is None:
            self.cost_per_unit = 0
        super().save(*args, **kwargs)
    @property
    def booking_info(self):
        booked= FabricBookingsSpecification.objects.filter(fabric_booking__fabric_item=self.fabric_item).aggregate(total_booked=Sum('quantity'))
        qty=booked['total_booked']
        if qty == None:
            qty=0
        remaining_booking=self.fabric_item.booking_quantity-qty
        return {
            'qty':qty,
            'remaining_booking':remaining_booking
        }
    @property
    def booking_qty(self):
        booking_qty=FabricBookingsSpecification.objects.filter(fabric_booking__id=self.id).aggregate(total_booked=Sum('quantity'))
        qty=booking_qty['total_booked']
        booking_qty_obj=FabricBookingsSpecification.objects.filter(fabric_booking__id=self.id)
        total_cost=0
        for temp in booking_qty_obj:
            if temp.quantity is not None and temp.cost_per_unit:
                total_cost+=temp.cost_per_unit*temp.quantity
            else:
                total_cost=0
        booking_obj=FabricBookingsSpecification.objects.filter(fabric_booking__fabric_item=self.fabric_item)
        grand_total_cost=0
        for item in booking_obj:
            grand_total_cost+=item.fabric_booking.cost_per_unit*item.quantity
        return{
            'booking_qty':qty,
            'total_cost':total_cost,
            'grand_total_cost':grand_total_cost
        }

class AccessoryBookings(UserHistory):
    bookings=models.ForeignKey(Bookings,on_delete=models.CASCADE,related_name='accessory_procurement')
    accessory_item=models.ForeignKey('ConsolidatedAccessoryBudgets',on_delete=models.PROTECT,related_name='accessory_booking', null=True, blank=True)
    cost_per_unit=models.FloatField(null=True, blank=True) 
    def save(self, *args, **kwargs):
        if self.cost_per_unit is None:
            self.cost_per_unit = 0
        super().save(*args, **kwargs)
    @property
    def booking_info(self):
        booked= AccessoryBookingsSpecification.objects.filter(accessory_booking__accessory_item=self.accessory_item).aggregate(total_booked=Sum('quantity'))
        qty=booked['total_booked']
        if qty == None:
            qty=0
        remaining_booking=self.accessory_item.booking_quantity-qty
        return {
            'qty':qty,
            'remaining_booking':remaining_booking
        }
    @property
    def booking_qty(self):
        booking_qty=AccessoryBookingsSpecification.objects.filter(accessory_booking__id=self.id).aggregate(total_booked=Sum('quantity'))
        qty=booking_qty['total_booked']

        booking_qty_obj=AccessoryBookingsSpecification.objects.filter(accessory_booking__id=self.id)
        total_cost=0
        for temp in booking_qty_obj:
            if temp.quantity is not None and temp.cost_per_unit:
                total_cost+=temp.cost_per_unit*temp.quantity
            else:
                total_cost=0
        booking_obj=AccessoryBookingsSpecification.objects.filter(accessory_booking__accessory_item=self.accessory_item)
        grand_total_cost=0
        for item in booking_obj:
            grand_total_cost+=item.cost_per_unit*item.quantity
        return{
            'booking_qty':qty,
            'total_cost':total_cost,
            'grand_total_cost':grand_total_cost

        }


class WashBookings(UserHistory):
    bookings=models.ForeignKey(Bookings,on_delete=models.CASCADE,related_name='wash_procurement')
    wash_item=models.ForeignKey('ConsolidatedWashBudgets',on_delete=models.PROTECT,related_name='wash_booking', null=True, blank=True)
    cost_per_unit=models.FloatField(null=True, blank=True) 
    description=models.TextField(null=True, blank=True)
    process=models.CharField(max_length=300,null=True, blank=True)
    quantity=models.FloatField(null=True, blank=True,)
    delivery_date=models.DateField(null=True, blank=True)
    @property
    def booking_info(self):
        booked= WashBookings.objects.filter(wash_item=self.wash_item).aggregate(total_booked=Sum('quantity'))
        # print('booked=0',booked)
        qty=booked['total_booked']
        if qty == None:
            qty=0
        remaining_booking=self.wash_item.consolidated_base_wash.wash_qty_pc-qty
        return {
            'qty':qty,
            'remaining_booking':remaining_booking
        }
    @property
    def booking_qty(self):
        booking_qty=WashBookings.objects.filter(id=self.id).aggregate(total_booked=Sum('quantity'))
        qty=booking_qty['total_booked']
        if qty==None:
            qty=0
        if self.cost_per_unit == None:
            total_cost=0
        else:
            total_cost=self.cost_per_unit*qty
        grand_total_cost=0
        booking_obj=WashBookings.objects.filter(wash_item=self.wash_item)
        for item in booking_obj:
            if item.quantity==None:
                qty=0
            else:
                qty=item.quantity
            if item.cost_per_unit == None:
                cost=0
            else:
                cost=item.cost_per_unit
            grand_total_cost+=qty*cost
        return{
            'booking_qty':qty,
            'total_cost':total_cost,
            'grand_total_cost':grand_total_cost
        }

class PrintBookings(UserHistory):
    bookings=models.ForeignKey(Bookings,on_delete=models.CASCADE,related_name='print_procurement')
    print_item=models.ForeignKey('ConsolidatedPrintBudget',on_delete=models.PROTECT,related_name='print_booking', null=True, blank=True)
    cost_per_unit=models.FloatField(null=True, blank=True) 
    description=models.TextField(null=True, blank=True)
    process=models.CharField(max_length=300,null=True, blank=True)
    quantity=models.FloatField(null=True, blank=True)
    delivery_date=models.DateField(null=True, blank=True)
    @property
    def booking_info(self):
        booked= PrintBookings.objects.filter(print_item=self.print_item).aggregate(total_booked=Sum('quantity'))
        print('booked=0',booked)
        qty=booked['total_booked']
        if qty == None:
            qty=0
        remaining_booking=self.print_item.consolidated_base_print.gmt_qty-qty
        return {
            'qty':qty,
            'remaining_booking':remaining_booking
        }
    @property
    def booking_qty(self):
        booking_qty=PrintBookings.objects.filter(id=self.id).aggregate(total_booked=Sum('quantity'))
        qty=booking_qty['total_booked']
        if qty==None:
            qty=0
        if self.cost_per_unit == None:
            total_cost=0
        else:
            total_cost=self.cost_per_unit*qty
        return{
            'booking_qty':qty,
            'total_cost':total_cost
        }
class EmbroideryBookings(UserHistory):
    bookings=models.ForeignKey(Bookings,on_delete=models.CASCADE,related_name='embroidery_procurement')
    embroidery_item=models.ForeignKey('ConsolidatedEmbroideryBudgets',on_delete=models.PROTECT,related_name='embroidery_booking', null=True, blank=True)
    cost_per_unit=models.FloatField(null=True, blank=True) 
    description=models.TextField(null=True, blank=True)
    process=models.CharField(max_length=300,null=True, blank=True)
    quantity=models.FloatField(null=True, blank=True)
    delivery_date=models.DateField(null=True, blank=True)
    @property
    def booking_info(self):
        booked= EmbroideryBookings.objects.filter(embroidery_item=self.embroidery_item).aggregate(total_booked=Sum('quantity'))
        print('booked=0',booked)
        qty=booked['total_booked']
        if qty == None:
            qty=0
        remaining_booking=self.embroidery_item.consolidated_base_embroidery.gmt_qty-qty
        return {
            'qty':qty,
            'remaining_booking':remaining_booking
        }
    @property
    def booking_qty(self):
        booking_qty=EmbroideryBookings.objects.filter(id=self.id).aggregate(total_booked=Sum('quantity'))
        qty=booking_qty['total_booked']
        if qty==None:
            qty=0
        if self.cost_per_unit == None:
            total_cost=0
        else:
            total_cost=self.cost_per_unit*qty
        return{
            'booking_qty':qty,
            'total_cost':total_cost
        }

class FabricBookingsSpecification(UserHistory):
    fabric_booking=models.ForeignKey(FabricBookings,on_delete=models.CASCADE,related_name='fabric_booking_specification')
    color = models.CharField(max_length=100)
    description=models.TextField()
    fabric_unit= models.ForeignKey(fabric_unit_models.FabricUnits, related_name='fabric_booking_units', on_delete=models.PROTECT,null=True, blank=True)
    # accessory_unit= models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='booking_accessory_units', on_delete=models.PROTECT,null=True, blank=True)
    quantity=models.FloatField()
    delivery_date=models.DateField()
    cost_per_unit=models.FloatField(null=True, blank=True) 
    @property
    def total_cost(self):
        if self.quantity is not None and self.cost_per_unit is not None:
            cost=self.quantity*self.cost_per_unit
        else:
            cost=0
        return cost

class AccessoryBookingsSpecification(UserHistory):
    accessory_booking=models.ForeignKey(AccessoryBookings,on_delete=models.CASCADE,related_name='accessory_booking_specification')
    color = models.CharField(max_length=100)
    description=models.TextField()
    accessory_unit= models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='booking_accessory_units', on_delete=models.PROTECT,null=True, blank=True)
    quantity=models.FloatField()
    delivery_date=models.DateField()
    cost_per_unit=models.FloatField(null=True, blank=True) 
    @property
    def total_cost(self):
        if self.quantity is not None and self.cost_per_unit is not None:
            cost=self.quantity*self.cost_per_unit
        else:
            cost=0
        return cost

class BookingPOs(models.Model):
    booking = models.ForeignKey(Bookings, related_name='po_booking', on_delete=models.CASCADE)
    # budgeted_style = models.ForeignKey(budget_models.Budgets, related_name='budgeted_style_booking_pos',on_delete=models.PROTECT)
    booked_qty = models.IntegerField()
    po = models.ForeignKey(purchase_order_models.PurchaseOrders, related_name='booking_pos', on_delete=models.PROTECT)