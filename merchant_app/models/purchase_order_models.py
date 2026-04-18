from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from . import registered_department_models
from .registered_department_models import UserHistory
from . import lot_number_models
from . import choices
import os
from django.db.models import Sum
from django.apps import apps

class PurchaseOrders(UserHistory):
    style = models.ForeignKey('Styles', related_name='purchase_order_style', on_delete=models.PROTECT)
    purchase_order_number = models.CharField(max_length=150, unique=True)
    purchase_order_file = models.FileField(upload_to ='merchandising/purchase_order_file/')    
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    # fri_date = models.DateField(default=None,blank=True,null=True)
    po_receive_date = models.DateField(default=None)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='purchase_order_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='purchase_order_department', blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='purchase_order_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='purchase_order_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='purchase_order_branch',blank=True, null=True, on_delete=models.PROTECT)
    confirm_unit_price=models.FloatField(max_length=150, blank=True, null=True)
    def __str__(self):
        return str(self.purchase_order_number)
    
    @property
    def po_qty(self):
       return lot_number_models.LotNumbers.objects.filter(purchase_number=self).aggregate(Sum('quantity'))['quantity__sum'] or 0

    @property
    def total_booked_qty(self):
       BookingPOS = apps.get_model('merchant_app', 'BookingPOs')

       return BookingPOS.objects.filter(po=self).aggregate(Sum('booked_qty'))['booked_qty__sum'] or 0
    
    @property
    def booking_balance(self):
       BookingPOS = apps.get_model('merchant_app', 'BookingPOs')
       return (self.po_qty- (BookingPOS.objects.filter(po=self).aggregate(Sum('booked_qty'))['booked_qty__sum'] or 0))
    
    @property
    def purchase_order_files_property(self):
        
        return PurchaseOrderFiles.objects.filter(po=self)
    
class PurchaseOrderFiles(models.Model):
    po = models.ForeignKey(PurchaseOrders, related_name = 'purchase_order_files', on_delete=models.CASCADE)
    file = models.FileField(upload_to ='merchandising/purchase_order_file/') 

    def delete(self, *args, **kwargs):
        # Delete the associated file from the filesystem
        if self.file:
            # Get the file path
            file_path = self.file.path
            # Check if the file exists before attempting to delete it
            if os.path.exists(file_path):
                os.remove(file_path)
        
        # Call the delete method of the parent class to delete the model instance from the database
        super().delete(*args, **kwargs)
    
    


    