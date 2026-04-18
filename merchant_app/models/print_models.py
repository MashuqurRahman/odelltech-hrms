from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from ..models import registered_department_models, style_models,budget_models,lot_number_models
from django.core.validators import MinValueValidator
from django.db.models import Sum
from . import choices

class Prints(models.Model):
    style = models.OneToOneField(style_models.Styles, related_name='print_style', on_delete=models.PROTECT)
    name = models.CharField(max_length=100)
    process_details = models.TextField()
    supportive_documents = models.FileField(blank=True, null=True, upload_to ='print/documents/')
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='print_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='print_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='print_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='print_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='print_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches,blank=True, null=True, related_name='print_branch', on_delete=models.PROTECT)

    def __str__(self):
        return str(self.name)
    
class PrintCosts(models.Model):
    style = models.OneToOneField(style_models.Styles, related_name='print_cost_style', on_delete=models.PROTECT)
    print_object = models.OneToOneField(Prints, related_name='print_cost_print', on_delete=models.PROTECT)
    print_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='print_cost_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='print_cost_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='cost_print_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='print_cost_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='print_cost_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='print_cost_branch',blank=True, null=True, on_delete=models.PROTECT)
    
    def save(self, *args, **kwargs):
        self.print_cost = 0 if self.print_cost == None else self.print_cost
        super(PrintCosts, self).save(*args, **kwargs)

    def __str__(self):
        return str(self.print_object.name)
    
class ConsolidatedBasePrints(models.Model):
    base_print = models.ForeignKey(PrintCosts, on_delete=models.CASCADE, related_name = 'consolidated_base_cost_print')
    budget  = models.ForeignKey('BudgetNames', on_delete=models.CASCADE, related_name = 'consolitaed_print_budget')
    cmptw_material = models.ForeignKey(budget_models.CMPTW_Materials, on_delete=models.PROTECT, related_name='cmptw_base_print_material', null=True, default=None)
    def __str__(self):
        return '{}:{}'.format(self.base_print,self.base_print.print_object.name)
    class Meta:
        unique_together=('base_print','budget')

    @property
    def gmt_qty(self):
        gmt_qty = 0
        merged_print=ConsolidatedMergedPrints.objects.filter(consolidated_base_print=self)
        for print_item in merged_print:
            budget_lot= budget_models.BudgetPOS.objects.filter(budget_name__id=self.budget.id,purchase_order__style=print_item.consolidated_print.style)
            for item in budget_lot:
                
                gmt_qty+=lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.purchase_order.style,purchase_number__id=item.purchase_order.id).aggregate(Sum('quantity'))['quantity__sum'] or 0
        return gmt_qty
    
    @property
    def budgeted_styles(self):
        styles = ConsolidatedMergedPrints.objects.filter(consolidated_base_print=self)
        str_style = []
        for item in styles:
            str_style.append(item.consolidated_print.style.style_number)
        return {
            'styles': str_style,           
            }
 
class ConsolidatedMergedPrints(models.Model):
    consolidated_base_print = models.ForeignKey(ConsolidatedBasePrints, related_name='consolidated_base_print',on_delete=models.CASCADE)
    consolidated_print = models.ForeignKey(PrintCosts, on_delete=models.CASCADE, related_name = 'consolidated_cost_print')



class ConsolidatedPrintBudget(models.Model):
    consolidated_base_print = models.ForeignKey('ConsolidatedBasePrints', related_name='budget_consolidated_base_print', on_delete=models.PROTECT)
    #print_object = models.ForeignKey(Prints, related_name='print_cost_print', on_delete=models.PROTECT)
    print_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    supplier_type=models.CharField(max_length=100,choices=choices.supplier_type,default='by_cash')
    # created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    # create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='print_cost_create_by_user', blank=True, null=True)
    # updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    # updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    # entry_provider_user = models.ForeignKey(user_models.Users, related_name='print_cost_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    # department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='cost_print_department',blank=True, null=True,on_delete=models.PROTECT)
    # mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='print_cost_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    # sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='print_cost_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    # branch = models.ForeignKey(branch_models.Branches, related_name='print_cost_branch',blank=True, null=True, on_delete=models.PROTECT)
    @property

    def total_price(self):
        return((self.print_cost)* self.consolidated_base_print.gmt_qty)
    
    
    
    def save(self, *args, **kwargs):
        self.print_cost = 0 if self.print_cost == None else self.print_cost
        super(ConsolidatedPrintBudget, self).save(*args, **kwargs)

    def __str__(self):
        return str(self.consolidated_base_print.base_print.print_object.name)