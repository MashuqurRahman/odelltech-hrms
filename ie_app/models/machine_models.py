from django.db import models
from django.core.exceptions import ValidationError
from decimal import Decimal
from django.core.validators import MinValueValidator
from ie_app.models import ie_organization_models, outside_machine_lending_models
from . import choices

class ActiveMachinesManager(models.Manager):
    def get_queryset(self):
        # Override the default queryset to filter by is_active=True
        return super().get_queryset().filter(is_running=True)

class MachineTypes(models.Model):
    name = models.CharField(max_length=200,unique=True)
    working_type=models.CharField("Working Type", max_length=100, choices=choices.CATEGORY_CHOICES)
    short_name=models.CharField("Short Name",max_length=200)
    def __str__(self):
        return self.name
class MachineBrands(models.Model):
    name = models.CharField(max_length=200,unique=True)
    remarks = models.CharField(max_length=200,blank=True,null=True)
   
    def __str__(self):
        return self.name
 
class Machines(models.Model):
    production_unit = models.ForeignKey(ie_organization_models.ProductionUnits, on_delete=models.PROTECT, related_name='machines_production_unit')
    type = models.ForeignKey(MachineTypes, on_delete=models.PROTECT, related_name='machines_machine_type')
    brand=models.ForeignKey(MachineBrands,on_delete=models.PROTECT,related_name="machine_brand")
    buying_date = models.DateField(blank=True, null=True)
    warranty_finish_date = models.DateField(blank=True, null=True)
    sl_no = models.CharField(max_length=150, blank=True, null=True)
    supplier = models.CharField(max_length=200, blank=True, null=True)
    invoice = models.FileField(blank=True, null=True)
    buying_price = models.FloatField(blank=True, null=True)
    machine_code = models.IntegerField()
    model=models.CharField(blank=True, null=True, max_length=150)
    remarks=models.TextField(blank=True, null=True)

    is_running=models.BooleanField(default=True)
    all_objects = models.Manager() 
    objects = ActiveMachinesManager()

    @property
    def is_lended(self):
        if IntraMachine.objects.filter(machine=self, is_returned=False).exists() or outside_machine_lending_models.Outsidemachies.objects.filter(machine=self, is_returned=False).exists():
            return True
        else:
            return False

    class Meta:
        unique_together = ('production_unit', 'machine_code','type')
        ordering = ['-id']
        
    def __str__(self):
        return f"{self.production_unit.short_name} - {self.type.short_name} - {self.machine_code} "
    
class IntraMachineLendings(models.Model):
    lended_from = models.ForeignKey(ie_organization_models.ProductionUnits, on_delete=models.PROTECT, related_name='intra_machine_land_from')
    lended_to = models.ForeignKey(ie_organization_models.ProductionUnits, on_delete=models.PROTECT, related_name='intra_machine_lended_to')
    rent_per_day = models.FloatField(default=0, blank=True, null=True)
    hand_over_date = models.DateField(blank=True, null=True)
    tentative_return_date = models.DateField(blank=True, null=True)
    actual_return_date = models.DateField(blank=True, null=True)

    def clean(self):
        super().clean()

        errors = {}
       
        if getattr(self, 'tentative_return_date', None) and getattr(self, 'hand_over_date', None) and self.tentative_return_date < self.hand_over_date:
            errors['tentative_return_date'] = 'Tentative date should be greater than Handover date'
           
        if getattr(self, 'actual_return_date', None) and getattr(self, 'hand_over_date', None) and self.actual_return_date < self.hand_over_date:
            errors['actual_return_date'] = 'Actual date should be greater than Handover date'
           
        
        if getattr(self, 'lended_from', None) is not None and getattr(self, 'lended_to', None) is not None and self.lended_from == self.lended_to:

            #errors['lended_from'] = "Source and Destination should not be same."
            errors['lended_to'] = "Source and Destination should not be same."

        if errors:
            raise ValidationError(errors)

        
    def save(self, *args, **kwargs):
      
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.lended_to
    
class IntraMachine(models.Model):
    machine = models.ForeignKey(Machines, on_delete=models.PROTECT, related_name='machine_intra_machine')
    intra_machine = models.ForeignKey(IntraMachineLendings, on_delete=models.PROTECT, related_name='intra_machine_lendings_machine')
    is_returned = models.BooleanField(default=False)

class MachineSupplier(models.Model):
    name = models.CharField(max_length=250)
    address = models.CharField(max_length=250)
    contact_no = models.CharField(max_length=250)
    email = models.EmailField(blank=True, null=True)
    contact_person = models.CharField(max_length=250)

    def __str__(self):
        return f"{self.name}"
    
class MachineRentChart(models.Model):
    supplier = models.ForeignKey(MachineSupplier, on_delete=models.PROTECT, related_name="machine_rent_chart_supplier")
    machine_type = models.ForeignKey(MachineTypes, on_delete=models.PROTECT, related_name="machine_rent_char_machine_type", verbose_name="Machine Type")
    rent = models.DecimalField(decimal_places=4, max_digits=10, validators=[MinValueValidator(Decimal('1'))])

    class Meta:
        unique_together = ('supplier', 'machine_type')

    def __str__(self):
        return f"{self.supplier.name}-{self.machine_type.name}"


