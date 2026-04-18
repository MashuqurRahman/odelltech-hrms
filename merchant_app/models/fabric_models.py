from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from hr_app.models import employee_models
from merchant_app.models.registered_department_models import UserHistory
from merchant_app.models import registered_department_models, fabric_unit_models, supplier_models, budget_models, lot_number_models, global_functions
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.core.exceptions import ValidationError
from . import choices
class FabricApplications(UserHistory):
    name=models.CharField(max_length=150,unique=True)
    priority=models.IntegerField(default=1)
    background_color = models.CharField(max_length=50)
    class Meta:
        ordering=('priority',)

    def __str__(self):
        return self.name

class FabricCategories(UserHistory):
    name=models.CharField(max_length=150,unique=True)
    priority=models.IntegerField(default=1)
    class Meta:
        ordering=('priority',)


    def __str__(self):
        return self.name
    


class Fabrics(UserHistory):    
    fabric_name_old = models.CharField(max_length=150,blank=True, null=True)
    fabric_category = models.ForeignKey(FabricCategories,on_delete=models.PROTECT,related_name='fabric_category',blank=True, null=True)
    reference = models.CharField(max_length=150, blank=True, null=True)
    composition = models.TextField()
    construction = models.CharField(max_length=150, blank=True, null=True)
    before_wash_weight = models.CharField(max_length=150, blank=True, null=True)
    after_wash_weight = models.CharField(max_length=150, blank=True, null=True)
    shrinkage_length = models.FloatField(blank=True, null=True, validators=[MinValueValidator(0)])
    shrinkage_width = models.FloatField(blank=True, null=True, validators=[MinValueValidator(0)])
    dye_process = models.CharField(max_length=150, blank=True, null=True)
    finishing = models.CharField(max_length=150, blank=True, null=True)
    origin = models.CharField(max_length=150, blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    width = models.FloatField(blank=True, null=True, validators=[MinValueValidator(0)])
    
    def __str__(self):
        try:
            return str(self.fabric_category) + " " + str(self.composition) + " " + str(self.construction)
        except:
            return str(self.composition) + " " + str(self.construction)
    @property
    def fabric_name(self):
        if self.fabric_category:
            return self.fabric_category
        else:
            return self.fabric_name_old

class FabricMaterials(models.Model):
    fabric_application_old = models.CharField(choices=choices.fabric_type, max_length=50,blank=True, null=True)
    fabric_type = models.CharField(choices=choices.type_fabric, max_length=50)
    fabric_application_model = models.ForeignKey(FabricApplications,related_name='fabric_applications_model',on_delete=models.PROTECT,blank=True, null=True)
    style = models.ForeignKey('Styles', related_name='fabric_style', on_delete=models.PROTECT)
    fabric=models.ForeignKey(Fabrics,on_delete=models.PROTECT,related_name='materials_fabric',blank=True, null=True)
    mill_name = models.ForeignKey(supplier_models.Suppliers,on_delete=models.PROTECT,related_name='supplier_fabric',blank=True, null=True)
    mill_type = models.CharField(choices = choices.fabric_mill_type, max_length=150, blank=True, null=True)
    mill_origin = models.CharField(choices= choices.fabric_mill_orgin, max_length=100, blank=True, null=True)
    cuttable_width = models.CharField(blank=True, null=True,max_length=150,)
    unit = models.ForeignKey(fabric_unit_models.FabricUnits, related_name='fabric_units', on_delete=models.PROTECT)
    consumption = models.FloatField(validators=[MinValueValidator(0)])
    wastage = models.FloatField(validators=[MinValueValidator(0)])
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='fabric_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='fabric_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    employee = models.ForeignKey(employee_models.Employees, related_name='fabric_employee', on_delete=models.PROTECT, blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='fabric_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='fabric_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='fabric_branch',blank=True, null=True, on_delete=models.PROTECT)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='fabric_department',blank=True, null=True,on_delete=models.PROTECT)
    total_uses = models.FloatField(blank=True, null=True, validators=[MinValueValidator(0)])

    class Meta:
        unique_together = ('style','fabric', 'fabric_application_model')
    
    @property
    
    def total_uses(self):
        total=self.consumption + (self.consumption * self.wastage / 100)
        return total
    @property
    def fabric_application(self):
        # print('self.fabric_application_old',self.fabric_application_old,self.fabric_application_model)
        if self.fabric_application_old is not None:
            return self.fabric_application_old
        else:
            return self.fabric_application_model
    

    def __str__(self):

        if self.fabric_application_old:
            return '{} : {},{} '.format( self.fabric_application_old,self.fabric.fabric_name_old,self.fabric.composition)
        else:
            return '{}:{},{}'.format(self.fabric_application_model,self.fabric.fabric_category,self.fabric.composition)
           
        # return str(self.fabric.fabric_category )
    
class FabricsCostings(models.Model):
    style = models.ForeignKey('Styles', related_name='cost_fabric_style', on_delete=models.PROTECT)
    fabric = models.OneToOneField(FabricMaterials, related_name='cost_fabric', on_delete=models.PROTECT)
    cost_per_unit = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    total_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='cost_fabric_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='cost_fabric_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='cost_fabric_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='cost_fabric_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='cost_fabric_branch',blank=True, null=True, on_delete=models.PROTECT)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='cost_fabric_department',blank=True, null=True,on_delete=models.PROTECT)
    
    class Meta:
        unique_together = ('branch','department')
    def save(self, *args, **kwargs):
        if self.fabric.mill_type == 'foc':
            if int(self.cost_per_unit) > 0:
                raise ValidationError({'cost_per_unit': 'For foc this value must be 0'})
        super(FabricsCostings, self).save(*args, **kwargs)
    # def clean(self):
    #     super().clean()
    #     print('self.fabric.mill_type',self.fabric)
    #     if self.fabric.mill_type == 'foc':
    #         if int(self.cost_per_unit) > 0:
    #             raise ValidationError({'cost_per_unit': 'For foc this value must be 0'})
     
    @property

    def total_cost(self):
        cost_total=float(self.fabric.total_uses) * float(self.cost_per_unit)
        return cost_total

    def __str__(self):
        return (f"{self.fabric.fabric.fabric_name}")
    
class FabricBudgets(UserHistory):
    fabric= models.ForeignKey(FabricsCostings, related_name='fabric_budget', on_delete=models.PROTECT)
    item=models.ForeignKey(Fabrics,on_delete=models.PROTECT,related_name='item_fabric_budget')
    supplier = models.CharField(max_length=100, blank=True, null=True)
    neotiated_price = models.FloatField(blank=True, null=True,)
    negotiated_consumption = models.FloatField(blank=True, null=True,)
    negotiated_wastage=models.FloatField(blank=True, null=True,)
    negotiated_usage = models.FloatField(blank=True, null=True,)
    budget= models.ForeignKey(budget_models.Budgets, related_name='fabric_budget_po', on_delete=models.PROTECT, blank=True, null=True) 
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='fabric_budget_department', blank=True, null=True,on_delete=models.PROTECT)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True) 
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='fabric_budget_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='fabric_budget_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='fabric_budget_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='fabric_budget_branch',blank=True, null=True, on_delete=models.PROTECT)
    budget_name = models.ForeignKey(budget_models.BudgetNames, related_name='budget_name_fabric_budget', blank=True, on_delete=models.PROTECT)
    is_negotiated_price_updated = models.BooleanField(default=False)

    class Meta:
        unique_together = ('fabric','budget_name')


    @property

    def total_cost(self):
        total= float(self.negotiated_usage) * float(self.neotiated_price)
        return total

    def save(self, *args, **kwargs):
        self.item=self.fabric.fabric.fabric
        self.negotiated_usage = self.negotiated_consumption + (self.negotiated_consumption * self.negotiated_wastage / 100) 
        super(FabricBudgets, self).save(*args, **kwargs)

    def __str__(self):
        return ('{}'.format(self.item))
    
    @property
    def budgeted_unit_cost(self):
        try:
            base_fabric = ConsolidatedMergedFabrics.objects.get(consolidated_fabric=self).consolidated_base_fabric
            budgeted_value = ConsolidatedFabricBudgets.objects.get(base_fabric=base_fabric)
            return budgeted_value.cost_per_unit
        except:
            return 0
    
class ConsolidatedBaseFabrics(models.Model):
    base_fabric = models.ForeignKey(FabricBudgets, on_delete=models.PROTECT, related_name = 'consolidated_base_budget_fabrics')
    cmptw_material = models.ForeignKey(budget_models.CMPTW_Materials, on_delete=models.PROTECT, related_name='cmptw_base_fabric_material', null=True, default=None)

    def __str__(self):
        return ('{}'.format(self.base_fabric.item))
    @property

    def fabric_info(self):
        fabric_list = ConsolidatedMergedFabrics.objects.filter(consolidated_base_fabric = self)
        consumption = 0
        gmt_qty = 0
        total_gmt_qty=0
        wastage = 0
        casting_unit = fabric_unit_models.FabricUnits.objects.all()
        base_unit = fabric_unit_models.FabricUnits.objects.get(is_base_unit=True)
        


        for item in fabric_list:
             purchase_orders = list(budget_models.BudgetPOS.objects.filter(budget_name = self.base_fabric.budget_name).values_list('purchase_order', flat=True))
             

            
             temp_gmt=lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_fabric.fabric.style,purchase_number__id__in = purchase_orders).aggregate(Sum('quantity'))['quantity__sum'] or 0
             total_gmt_qty += temp_gmt
             gmt_qty = temp_gmt
             from_unit = item.consolidated_fabric .fabric.fabric.unit
             wastage += global_functions. fabric_unit_conversion((item.consolidated_fabric.negotiated_consumption*(item.consolidated_fabric.negotiated_wastage/100))*gmt_qty,from_unit,base_unit)
             consumption += global_functions. fabric_unit_conversion(item.consolidated_fabric.negotiated_consumption*gmt_qty,from_unit,base_unit)
        required_qty=consumption+wastage
 
        try:
            
            fabric_budget=ConsolidatedFabricBudgets.objects.get(base_fabric=self)
            converted_required_qty= global_functions.fabric_unit_conversion(required_qty,base_unit,fabric_budget.converted_unit)
        except:
            converted_required_qty=0

        return {
            'consumption':consumption,
            'base_unit':base_unit,
            'gmt_qty':total_gmt_qty,
            'casting_unit':casting_unit,
            'wastage':wastage,
            'required_qty':required_qty,
            'converted_required_qty':converted_required_qty
        }
    @property
    def fabric_supplier(self):
        return supplier_models.Suppliers.objects.all()       

class ConsolidatedMergedFabrics(models.Model):
    consolidated_base_fabric = models.ForeignKey(ConsolidatedBaseFabrics, related_name='consolidated_base_fabrics',on_delete=models.CASCADE)
    consolidated_fabric = models.OneToOneField(FabricBudgets, on_delete=models.CASCADE, related_name = 'consolidated_budget_fabrics')
    def delete(self, *args, **kwargs):
        # Add your custom validation conditions here
        if ConsolidatedFabricBudgets.objects.filter(base_fabric=self.consolidated_base_fabric).exists():
            raise ValidationError('This Fabric is Already Budgeted')
        # Perform the actual deletion if no validation error is raised
        super(ConsolidatedMergedFabrics, self).delete(*args, **kwargs)

class ConsolidatedFabricBudgets(models.Model):
    base_fabric = models.OneToOneField(ConsolidatedBaseFabrics,on_delete=models.PROTECT,related_name = 'consolidated_budget_base_fabric')
    converted_unit = models.ForeignKey(fabric_unit_models.FabricUnits, related_name='consolidated_budget_fabric_unit', on_delete=models.PROTECT)
    booking_quantity = models.FloatField()
    cost_per_unit = models.FloatField()
    supplier = models.ForeignKey(supplier_models.Suppliers, related_name='consolidated_budget_fabric_supplier', on_delete=models.PROTECT,null=True, blank=True)
    cmptw_item = models.ForeignKey(budget_models.CMPTW_Materials, on_delete=models.PROTECT, null=True, default=None)
    supplier_type=models.CharField(max_length=100,choices=choices.supplier_type,default='own_source(LC)')
    @property
    
    def total_cost(self):
        return  self.booking_quantity*self.cost_per_unit
    
    def __str__(self):
        return ('{}'.format(self.base_fabric.base_fabric.fabric.fabric))