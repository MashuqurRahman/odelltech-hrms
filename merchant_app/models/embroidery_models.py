from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from ..models import registered_department_models,budget_models,lot_number_models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from . import choices
from django.db.models import Sum
class Embroideries(models.Model):
    style = models.OneToOneField('Styles', related_name='embroidery_style', on_delete=models.PROTECT)
    name = models.CharField(max_length=100)
    process_details = models.TextField()
    supportive_documents = models.FileField(blank=True, null=True, upload_to ='embroidery/documents/')
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='embroidery_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='embroidery_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='embroidery_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='embroidery_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='embroidery_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches,blank=True, null=True, related_name='embroidery_branch', on_delete=models.PROTECT)

    def __str__(self):
        return str(self.name)
    
class EmbroideryCosts(models.Model):
    style = models.OneToOneField('Styles', related_name='embroidery_cost_style', on_delete=models.PROTECT)
    embroidery = models.OneToOneField(Embroideries, related_name='embroidery_cost_embroidery', on_delete=models.PROTECT)
    embroidery_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='embroidery_cost_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='embroidery_cost_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='cost_embroidery_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='embroidery_cost_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='embroidery_cost_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='embroidery_cost_branch',blank=True, null=True, on_delete=models.PROTECT)
    
    def save(self, *args, **kwargs):
        self.embroidery_cost = 0 if self.embroidery_cost == None else self.embroidery_cost
        super(EmbroideryCosts, self).save(*args, **kwargs)

    def __str__(self):
        return str(self.embroidery.name)
    
class ConsolidatedBaseEmbroideries(models.Model):
    base_embroidery = models.ForeignKey(EmbroideryCosts, on_delete=models.CASCADE, related_name = 'consolidated_base_cost_embroidery')
    budget  = models.ForeignKey('BudgetNames', on_delete=models.CASCADE, related_name = 'consolitaed_embroidery_budget')
    cmptw_material = models.ForeignKey(budget_models.CMPTW_Materials, on_delete=models.PROTECT, related_name='cmptw_base_embroidery_material', null=True, default=None)
    def __str__(self):
        return '{}:{}'.format(self.base_embroidery,self.base_embroidery.embroidery.process_details)
    class Meta:
        unique_together=('base_embroidery','budget',)
    @property
    def gmt_qty(self):
        gmt_qty = 0
        merged_embroidery=ConsolidatedMergedEmbroideries.objects.filter(consolidated_base_embroidery=self)
        for embroidery in merged_embroidery:
            budget_lot= budget_models.BudgetPOS.objects.filter(budget_name__id=self.budget.id,purchase_order__style=embroidery.consolidated_embroidery.style)
            for item in budget_lot:
                temp_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.purchase_order.style,purchase_number__id=item.purchase_order.id).aggregate(Sum('quantity'))['quantity__sum']
                if temp_qty is not None and temp_qty!=0:           
                
                    gmt_qty+=temp_qty
                    
        return gmt_qty
    
    @property
    def budgeted_styles(self):
        styles = ConsolidatedMergedEmbroideries.objects.filter(consolidated_base_embroidery=self)
        str_style = []
        for item in styles:
            str_style.append(item.consolidated_embroidery.style.style_number)
        return {
            'styles': str_style,           
            }
 
class ConsolidatedMergedEmbroideries(models.Model):
    consolidated_base_embroidery = models.ForeignKey(ConsolidatedBaseEmbroideries, related_name='consolidated_base_embroidery',on_delete=models.CASCADE)
    consolidated_embroidery = models.ForeignKey(EmbroideryCosts, on_delete=models.CASCADE, related_name = 'consolidated_cost_embroidery')

    def delete(self, *args, **kwargs):
        # Add your custom validation conditions here
        if  ConsolidatedEmbroideryBudgets.objects.filter(consolidated_base_embroidery = self.consolidated_base_embroidery).exists():
            raise ValidationError('Object is merged in Budget')

        # Perform the actual deletion if no validation error is raised
        super(ConsolidatedMergedEmbroideries, self).delete(*args, **kwargs)


class ConsolidatedEmbroideryBudgets(models.Model):
    consolidated_base_embroidery = models.OneToOneField('ConsolidatedBaseEmbroideries', related_name='budget_consolidated_base_embroidery', on_delete=models.PROTECT)
    #embroidery = models.ForeignKey(Embroideries, related_name='embroidery_material_embroidery', on_delete=models.PROTECT)
    embroidery_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    supplier_type=models.CharField(max_length=100,choices=choices.supplier_type,default='by_cash')
    # created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    # create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='embroidery_cost_create_by_user', blank=True, null=True)
    # updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    # updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    # entry_provider_user = models.ForeignKey(user_models.Users, related_name='embroidery_cost_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    # department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='cost_embroidery_department',blank=True, null=True,on_delete=models.PROTECT)
    # mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='embroidery_cost_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    # sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='embroidery_cost_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    # branch = models.ForeignKey(branch_models.Branches, related_name='embroidery_cost_branch',blank=True, null=True, on_delete=models.PROTECT)
    
    
    @property

    def total_price(self):
        return((self.embroidery_cost)* self.consolidated_base_embroidery.gmt_qty)
    
    
    
    def save(self, *args, **kwargs):
        self.embroidery_cost = 0 if self.embroidery_cost == None else self.embroidery_cost
        super(ConsolidatedEmbroideryBudgets, self).save(*args, **kwargs)

    def __str__(self):
        return str(self.consolidated_base_embroidery.base_embroidery.embroidery)
    