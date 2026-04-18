from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from ..models import registered_department_models, lot_number_models, supplier_models,budget_models
from django.core.validators import MinValueValidator
from django.db.models import Sum
from . import choices



class Washings(models.Model):
    style = models.OneToOneField('Styles', related_name='washing_style', on_delete=models.PROTECT)
    name = models.ForeignKey(supplier_models.Suppliers, related_name="wash_supplier", on_delete=models.PROTECT)
    plant_type = models.CharField(max_length=100, choices=choices.washing_plant_type)
    plant_origin = models.CharField(max_length=150, choices=choices.washing_plant_origin)
    process_details = models.TextField()
    supportive_documents = models.FileField(blank=True, null=True, upload_to ='washing/documents/')
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='washing_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='washing_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='washing_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='washing_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='washing_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches,blank=True, null=True, related_name='washing_branch', on_delete=models.PROTECT)

    def __str__(self):
        return str(self.name)
    
class WashingCosts(models.Model):
    style = models.OneToOneField('Styles', related_name='washing_coust_style', on_delete=models.PROTECT)
    washing = models.OneToOneField(Washings, related_name='washing_coust_washing', on_delete=models.PROTECT)
    process_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    d_crinkle = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    whisker = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    destroy = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    sand_blasting = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    pp_spray = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    tagging = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    other = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    over_dye = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    total_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='twashing_coust_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='twashing_coust_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='cost_washing_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='twashing_coust_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='twashing_coust_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='twashing_coust_branch',blank=True, null=True, on_delete=models.PROTECT)
    
    @property
    def total_cost (self):
        cost_total=self.process_cost + self.d_crinkle + self.whisker + self.destroy + self.sand_blasting + self.pp_spray + self.tagging + self.other + self.over_dye
        return cost_total
    
    def save(self, *args, **kwargs):
        self.process_cost = 0 if self.process_cost == None else self.process_cost
        self.d_crinkle = 0 if self.d_crinkle == None else self.d_crinkle
        self.whisker = 0 if self.whisker == None else self.whisker
        self.destroy = 0 if self.destroy == None else self.destroy
        self.sand_blasting = 0 if self.sand_blasting == None else self.sand_blasting
        self.pp_spray = 0 if self.pp_spray == None else self.pp_spray
        self.tagging = 0 if self.tagging == None else self.tagging
        self.other = 0 if self.other == None else self.other
        self.over_dye = 0 if self.over_dye == None else self.over_dye
        super(WashingCosts, self).save(*args, **kwargs)
    
    def __str__(self):
        return str(self.washing.name)
    
class ConsolidatedBaseWashes(models.Model):
    base_wash = models.ForeignKey(WashingCosts, on_delete=models.CASCADE, related_name = 'consolidated_base_cost_wash')
    budget  = models.ForeignKey('BudgetNames', on_delete=models.CASCADE, related_name = 'consolitaed_wash_budget')
    cmptw_material = models.ForeignKey(budget_models.CMPTW_Materials, on_delete=models.PROTECT, related_name='cmptw_base_wash_material', null=True, default=None)
    def __str__(self):
        return '{}:{}' .format(self.base_wash,self.base_wash.washing.process_details)
    class Meta:
        unique_together=('base_wash','budget',)
    

    @property

    def wash_qty_dzn(self):
        gmt_qty = 0
        merged_washes = ConsolidatedMergedWashes.objects.filter(consolidated_base_wash = self)
        for wash in merged_washes:
            budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=self.budget.id,purchase_order__style=wash.consolidated_wash.style)
            for item in budget_lot:
                temp_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.purchase_order.style,purchase_number__id=item.purchase_order.id).aggregate(Sum('quantity'))['quantity__sum']
                if temp_qty is not None and temp_qty !=0:
                    gmt_qty+= temp_qty
        return gmt_qty/12
    
    @property

    def wash_qty_pc(self):
        gmt_qty = 0
        merged_washes = ConsolidatedMergedWashes.objects.filter(consolidated_base_wash = self)
        for wash in merged_washes:
            budget_lot=budget_models.BudgetPOS.objects.filter(budget_name__id=self.budget.id,purchase_order__style=wash.consolidated_wash.style)
            for item in budget_lot:
                temp = lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.purchase_order.style,purchase_number__id=item.purchase_order.id).aggregate(Sum('quantity'))['quantity__sum']
                if temp is None:
                    temp = 0
                gmt_qty+= temp
        return gmt_qty
    
    @property
    def wash_plant(self):
        return supplier_models.Suppliers.objects.all()   

    @property
    def budgeted_styles(self):
        styles = ConsolidatedMergedWashes.objects.filter(consolidated_base_wash=self)
        str_style = []
        for item in styles:
            str_style.append(item.consolidated_wash.style.style_number)
        return {
            'styles': str_style,           
            }    

class ConsolidatedMergedWashes(models.Model):
    consolidated_base_wash = models.ForeignKey(ConsolidatedBaseWashes, related_name='consolidated_base_wash',on_delete=models.CASCADE)
    consolidated_wash = models.ForeignKey(WashingCosts, on_delete=models.CASCADE, related_name = 'consolidated_cost_wash')

class ConsolidatedWashBudgets(models.Model):
    consolidated_base_wash = models.ForeignKey(ConsolidatedBaseWashes,related_name='budget_consolidated_base_wash', on_delete=models.PROTECT)
    process_details = models.TextField()
    process_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    d_crinkle = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    whisker = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    destroy = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    sand_blasting = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    pp_spray = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    tagging = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    other = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    over_dye = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    plant = models.ForeignKey(supplier_models.Suppliers, on_delete=models.CASCADE,related_name='consolidated_wash_budget_plant')
    plant_type=models.CharField(max_length=100,choices=choices.supplier_type,default='own_source(LC)')
    @property
    def total_price(self):
        return((self.process_cost+self.d_crinkle+self.whisker+self.destroy+self.sand_blasting+self.pp_spray+self.tagging+self.other+self.over_dye )* self.consolidated_base_wash.wash_qty_pc)
    
    @property
    
    def dzn_price(self):
        return((self.process_cost+self.d_crinkle+self.whisker+self.destroy+self.sand_blasting+self.pp_spray+self.tagging+self.other+self.over_dye )* 12)
    @property
    def unit_price(self):
        return((self.process_cost+self.d_crinkle+self.whisker+self.destroy+self.sand_blasting+self.pp_spray+self.tagging+self.other+self.over_dye ))
    
    
    
    def __str__(self):
        return str(self.process_details)