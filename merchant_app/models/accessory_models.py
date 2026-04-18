from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from django.core.validators import MinValueValidator
from merchant_app.models import accessory_unit_models, registered_department_models, style_models, supplier_models, purchase_order_models,budget_models, lot_number_models, global_functions
from django.db.models import Sum
from . import choices
from django.core.exceptions import ValidationError

class Accesories(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.CharField(max_length=200,default='Not Applicable',blank=True,)
    reference = models.CharField(max_length=150, blank=True, null=True)
    category = models.CharField(max_length=50, choices= choices.category_type, default='General Type')
    unit_type = models.ForeignKey(accessory_unit_models.AccessoryUnitTypes, related_name='Accesories_UnitTypes', on_delete=models.CASCADE)
    types = models.CharField(max_length=150, choices=choices.items_type)
    def __str__(self):
        if self.description!='Not Applicable':
            return f'{self.name}:{self.description}'
        else:
            return f'{self.name}'

    

class AccesoriesMaterials(models.Model):
    style = models.ForeignKey(style_models.Styles, related_name='AccesoriesMaterials_style', on_delete=models.PROTECT)
    accesory=models.ForeignKey(Accesories,related_name='AccesoriesMaterials_Accesories',on_delete=models.PROTECT)
    supplier = models.ForeignKey(supplier_models.Suppliers,on_delete=models.PROTECT,related_name='supplier_AccesoriesMaterials',blank=True, null=True)
    supplier_type = models.CharField(max_length=50, choices= choices.accessory_supplier_type, blank=True, null=True)
    supplier_origin = models.CharField(max_length=50, choices=choices.supplier_origin, blank=True, null=True)
    material_description = models.CharField(max_length=200, blank=True, null=True)
    unit = models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='Materials_Units', on_delete=models.PROTECT)
    consumption = models.FloatField(validators=[MinValueValidator(0)])
    wastage = models.FloatField(validators=[MinValueValidator(0)])
    total_uses = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='AccesoriesMaterials_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='AccesoriesMaterials_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='AccesoriesMaterials_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='AccesoriesMaterials_mother_organization',blank=True, null=True,  on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='AccesoriesMaterials_sister_organization', blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='AccesoriesMaterials_branch', blank=True, null=True, on_delete=models.PROTECT)
    
    


    def save(self, *args, **kwargs):
        self.total_uses = self.consumption + (self.consumption * self.wastage / 100)
        super(AccesoriesMaterials, self).save(*args, **kwargs)

    def __str__(self):
        return f'{self.accesory.name}'
    
class AccessoryCostings(models.Model):
    style = models.ForeignKey(style_models.Styles, related_name='cost_accessory_style', on_delete=models.PROTECT)
    accessory = models.OneToOneField(AccesoriesMaterials, related_name='cost_accessory', on_delete=models.PROTECT)
    cost_per_unit = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    total_cost = models.FloatField(blank=True, null=True, validators=[MinValueValidator(0)])
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='cost_accessory_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='cost_accessory_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='cost_accessory_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='cost_accessory_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='cost_accessory_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='cost_accessory_branch',blank=True, null=True, on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        if self.accessory.supplier_type == 'FOC':
            if int(self.cost_per_unit) > 0:
                raise ValidationError({'cost_per_unit': 'For foc this value must be 0'})
        super(AccessoryCostings, self).save(*args, **kwargs)



    @property

    def total_cost (self):
        if self.cost_per_unit:
            cost_total=float(self.accessory.total_uses) * float(self.cost_per_unit)
        else:
            cost_total = 0

        return cost_total

    def __str__(self):
        return str(self.accessory.accesory.name)
    
class AccessoryBudgets(models.Model):
    budget= models.ForeignKey('Budgets', related_name='accessory_budget_po', on_delete=models.PROTECT, blank=True, null=True)
    item=models.ForeignKey(Accesories,on_delete=models.PROTECT,related_name='item_accessory_budget')
    accessory = models.ForeignKey(AccessoryCostings, related_name='accessory_budget', on_delete=models.PROTECT)
    supplier = models.CharField(max_length=100, blank=True, null=True,)
    negotiated_consumption = models.FloatField(null=True, blank=True)
    negotiated_wastage=models.FloatField(null=True, blank=True)
    negotiated_usage = models.FloatField(null=True, blank=True)
    negotiated_price = models.FloatField(blank=True, null=True,)
    total_cost_per = models.FloatField(blank=True, null=True,) 
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='accessory_budget_department', blank=True, null=True,on_delete=models.PROTECT)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)   
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)   
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='accessory_budget_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='accessory_budget_mother_organization', blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='accessory_budget_sister_organization', blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='accessory_budget_branch', blank=True, null=True, on_delete=models.PROTECT)
    budget_name = models.ForeignKey('BudgetNames', related_name='budget_name_accessory_budget', blank=True, null=True, on_delete=models.PROTECT)
    is_negotiated_price_updated = models.BooleanField(default=False)
    class Meta:
        unique_together = ('accessory','budget_name')
    @property

    def total_cost(self):
        total= float(self.negotiated_usage) * float(self.negotiated_price)
        return total
    
    @property
    def budgeted_unit_cost(self):
        try:
            base_accessory = ConsolidatedMergedAccessories.objects.get(consolidated_accessories=self).consolidated_base_accessory
            budgeted_value = ConsolidatedAccessoryBudgets.objects.get(base_accessory=base_accessory)
            return budgeted_value.cost_per_unit
        except:
            return 0
        

    def save(self, *args, **kwargs):
        self.negotiated_usage = self.negotiated_consumption + (self.negotiated_consumption * self.negotiated_wastage / 100)
        self.item=self.accessory.accessory.accesory
        super(AccessoryBudgets, self).save(*args, **kwargs)

    def __str__(self):
        return ('ITEM : {} Price : {}'.format(self.item,self.negotiated_price))
    
class ConsolidatedBaseAccessories(models.Model):
    base_accessory = models.OneToOneField(AccessoryBudgets, on_delete=models.PROTECT, related_name = 'consolidated_base_budget_accessorie')
    cmptw_material = models.ForeignKey('CMPTW_Materials', on_delete=models.PROTECT, related_name='cmptw_base_accessory_material', null=True, default=None)
    def __str__(self):
        return ('{}'.format(self.base_accessory.item))
    @property

    # def accessory_info(self):
    #     accessory_list = accessory_list(self)
    #     consumption = 0
    #     gmt_qty = 0
    #     wastage = 0
    #     casting_unit = accessory_unit_models.AccessoryUnits.objects.filter(type= self.base_accessory.item.unit_type)

    #     try:
    #         base_unit = accessory_unit_models.AccessoryUnitTypes.objects.get(id = self.base_accessory.item.unit_type.id)

    #     except:
    #         base_unit = 0           
    #         pass 

    #     for item in accessory_list:
    #         gmt_qty += lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_accessories.accessory.style).aggregate(Sum('quantity'))['quantity__sum']
    #         from_unit = item.consolidated_accessories.accessory.accessory.unit            
    #         to_unit = item.consolidated_accessories.item.unit_type.base_unit
    #         # print("ITEM Late Check", item.consolidated_accessories,"from_unit",from_unit, 'To unit',to_unit)
    #         wastage += global_functions. accessory_unit_converion((item.consolidated_accessories.negotiated_consumption*(1+item.consolidated_accessories.negotiated_wastage/100))*gmt_qty,from_unit,to_unit)
    #         consumption += global_functions. accessory_unit_converion(item.consolidated_accessories.negotiated_consumption*gmt_qty,from_unit,to_unit)
            
    #     return {
    #         'consumption':consumption,
    #         'base_unit':base_unit,
    #         'gmt_qty':gmt_qty,
    #         'casting_unit':casting_unit,
    #         'wastage':wastage,
    #         'required_qty':consumption+wastage
    #     }

    def accessory_info(self):
        # accessory_list = accessory_list(self)-- > this line is only changed
        accessory_list = ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory = self)
        
        consumption = 0
        total_gmt_qty = 0
        wastage = 0
        casting_unit = accessory_unit_models.AccessoryUnits.objects.filter(type= self.base_accessory.item.unit_type)

        try:
            base_unit = accessory_unit_models.AccessoryUnitTypes.objects.get(id = self.base_accessory.item.unit_type.id)

        except:
            base_unit = 0           
            pass 

        count = 0
        for item in accessory_list:
            count+=1
            purchase_orders = list(budget_models.BudgetPOS.objects.filter(budget_name = self.base_accessory.budget_name).values_list('purchase_order', flat=True))
            
            gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_accessories.accessory.style,purchase_number__id__in = purchase_orders).aggregate(Sum('quantity'))['quantity__sum'] or 0
            total_gmt_qty += lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_accessories.accessory.style,purchase_number__id__in = purchase_orders).aggregate(Sum('quantity'))['quantity__sum'] or 0
            from_unit = item.consolidated_accessories.accessory.accessory.unit            
            to_unit = item.consolidated_accessories.item.unit_type.base_unit
            acc_type = accessory_unit_models.AccessoryUnitTypes.objects.get(id = item.consolidated_accessories.item.unit_type.id)
            # print("ITEM Late Check", item.consolidated_accessories,"from_unit",from_unit, 'To unit',to_unit)
            wastage += global_functions. accessory_unit_converion((item.consolidated_accessories.negotiated_consumption*(item.consolidated_accessories.negotiated_wastage/100))*gmt_qty,from_unit,to_unit,acc_type)
            consumption += global_functions. accessory_unit_converion(item.consolidated_accessories.negotiated_consumption*gmt_qty,from_unit,to_unit,acc_type) or 0

        return {
            'consumption':consumption,
            'base_unit':base_unit,
            'gmt_qty':total_gmt_qty,
            'casting_unit':casting_unit,
            'wastage':wastage,
            'required_qty':consumption+wastage
        }
    
    @property

    def consumption_info(self):
        accessory_list = ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=self)
        # print(f"accessory_list: {accessory_list}")
        consumption = 0
        gmt_qty = 0

        for item in accessory_list:
            gmt_qty += lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_accessories.accessory.style).aggregate(Sum('quantity'))['quantity__sum']
            from_unit = item.consolidated_accessories.accessory.accessory.unit            
            to_unit = item.consolidated_accessories.item.unit_type.base_unit
            # print(f"From unit: {from_unit}, To Unit: {to_unit}")
            consumption += global_functions.accessory_unit_converion(item.consolidated_accessories.negotiated_consumption*gmt_qty,from_unit,to_unit)

        # print(f"consumption: {consumption}")
        return consumption
    
    @property

    def base_unit_info(self):
        
        try:
            base_unit = accessory_unit_models.AccessoryUnitTypes.objects.get(id = self.base_accessory.item.unit_type.id)
        
        except:
            base_unit = 0
           
            pass

        return base_unit
    
    @property

    def gmt_qty_info(self):
        accessory_list = ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=self)
        gmt_qty = 0

        for item in accessory_list:
            gmt_qty += lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_accessories.accessory.style).aggregate(Sum('quantity'))['quantity__sum']

        return gmt_qty
    
    @property

    def casting_unit_info(self):
        casting_unit = accessory_unit_models.AccessoryUnits.objects.filter(type= self.base_accessory.item.unit_type)
        return casting_unit
    
    @property

    def wastage_info(self):
        accessory_list = ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=self)
        gmt_qty = 0
        wastage = 0

        for item in accessory_list:
            gmt_qty += lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_accessories.accessory.style).aggregate(Sum('quantity'))['quantity__sum']
            from_unit = item.consolidated_accessories.accessory.accessory.unit            
            to_unit = item.consolidated_accessories.item.unit_type.base_unit
            wastage += global_functions. accessory_unit_converion((item.consolidated_accessories.negotiated_consumption*(1+item.consolidated_accessories.negotiated_wastage/100))*gmt_qty,from_unit,to_unit)

        return wastage
    
    @property

    def required_qty_info(self):
        accessory_list = ConsolidatedMergedAccessories.objects.filter(consolidated_base_accessory=self)
        consumption = 0
        gmt_qty = 0
        wastage = 0

        for item in accessory_list:
            gmt_qty += lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.consolidated_accessories.accessory.style).aggregate(Sum('quantity'))['quantity__sum']
            from_unit = item.consolidated_accessories.accessory.accessory.unit            
            to_unit = item.consolidated_accessories.item.unit_type.base_unit
            wastage += global_functions. accessory_unit_converion((item.consolidated_accessories.negotiated_consumption*(1+item.consolidated_accessories.negotiated_wastage/100))*gmt_qty,from_unit,to_unit)
            consumption += global_functions. accessory_unit_converion(item.consolidated_accessories.negotiated_consumption*gmt_qty,from_unit,to_unit)
            
        return consumption + wastage

    @property

    def accessory_base_unit(self):
        if not self.base_accessory.item.unit_type.base_unit.id:
            print(self.base_accessory)
            raise ValidationError('Validation error. Add Base Unit of {}'.format(self.base_accessory))
        else:
            return  accessory_unit_models.AccessoryUnits.objects.get(id = self.base_accessory.item.unit_type.base_unit.id)
    
    @property

    def supplier(self):
        return supplier_models.Suppliers.objects.all()
    
class ConsolidatedMergedAccessories(models.Model):
    consolidated_base_accessory = models.ForeignKey(ConsolidatedBaseAccessories, related_name='consolidated_base_accessories',on_delete=models.CASCADE)
    consolidated_accessories = models.OneToOneField(AccessoryBudgets, on_delete=models.CASCADE, related_name = 'consolidated_budget_accessories')

    def delete(self, *args, **kwargs):
        # Add your custom validation conditions here
        if ConsolidatedAccessoryBudgets.objects.filter(base_accessory=self.consolidated_base_accessory).exists():
            raise ValidationError('Object is merged in Budget')

        # Perform the actual deletion if no validation error is raised
        super(ConsolidatedMergedAccessories, self).delete(*args, **kwargs)




class ConsolidatedAccessoryBudgets(models.Model):
    base_accessory = models.OneToOneField(ConsolidatedBaseAccessories,on_delete=models.PROTECT,related_name = 'consolidated_budget_base_accessories')
    converted_unit = models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='consolidated_budget_unit', on_delete=models.PROTECT)
    booking_quantity = models.FloatField()
    cost_per_unit = models.FloatField()
    supplier = models.ForeignKey(supplier_models.Suppliers, related_name='consolidated_budget_supplier', on_delete=models.PROTECT)
    cmptw_item = models.ForeignKey('CMPTW_Materials', on_delete=models.PROTECT,related_name='budget_cmptw_item_accessories', null=True, default=None, blank=True)
    supplier_type = models.CharField(max_length=100,choices=choices.supplier_type,default='own_source(LC)')
    @property

    def total_cost(self):
        return  self.booking_quantity*self.cost_per_unit
    
    def __str__(self):
        return ('{}'.format(self.base_accessory.base_accessory.item))