from django.core.validators import MinValueValidator
from registration_app.models import user_models
from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from merchant_app.models import registered_department_models, lot_number_models,budget_models
from django.db.models import Sum
from django.core.exceptions import ValidationError

class CMCosts(models.Model):
    style = models.OneToOneField('Styles', related_name='cost_cm_style', on_delete=models.PROTECT)
    smv = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    efficiency = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    number_of_machine = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    man_power = models.PositiveIntegerField(validators=[MinValueValidator(0)], blank=True, null=True)
    target_production_per_minute = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    machine_cost_per_minute = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    others = models.FloatField(blank=True, null=True)
    total_cost_per_gmts = models.FloatField(blank=True, null=True)

    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='cost_cm_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='cost_cm_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='cost_cm_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='cost_cm_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='cost_cm_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='cost_cm_branch', blank=True, null=True,on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        
        if self.others:
            self.smv = 0 if self.smv == None else self.smv
            self.efficiency = 0 if self.efficiency == None else self.efficiency
            self.number_of_machine = 0 if self.number_of_machine == None else self.number_of_machine
            self.man_power = 0 if self.man_power == None else self.man_power
            self.target_production_per_minute = 0 if self.target_production_per_minute == None else self.target_production_per_minute
            self.machine_cost_per_minute = 0 if self.machine_cost_per_minute == None else self.machine_cost_per_minute
            self.total_cost_per_gmts = self.others
            super(CMCosts, self).save(*args, **kwargs)
        
        else:
            
            try:
                self.machine_cost_per_minute = 0 if self.machine_cost_per_minute == None else self.machine_cost_per_minute
                self.number_of_machine = 0 if self.number_of_machine == None else self.number_of_machine
                self.total_cost_per_gmts = (self.machine_cost_per_minute * self.number_of_machine) / 1
                super(CMCosts, self).save(*args, **kwargs)

            except ZeroDivisionError:
                self.total_cost_per_gmts = 0
                super(CMCosts, self).save(*args, **kwargs)

class ConsolidatedBaseCMs(models.Model):
    base_cm = models.ForeignKey(CMCosts, on_delete=models.CASCADE, related_name = 'consolidated_base_cost_cm')
    budget = models.ForeignKey('BudgetNames', on_delete=models.CASCADE, related_name='consolidated_base_cm_budget')
    cmptw_cm = models.ForeignKey(budget_models.CMPTW_CMS, on_delete=models.PROTECT,related_name='cmptw_consolidated_base_cm', default=None, null=True)
    
    @property
    def gmt_qty(self):
        gmt_qty = 0
        merged_cm=ConsolidatedMergedCMs.objects.filter(consolidated_base_cm=self)
        for cm in merged_cm:
            budget_lot= budget_models.BudgetPOS.objects.filter(budget_name__id=self.budget.id,purchase_order__style=cm.consolidated_cm.style)
            for item in budget_lot:
                temp_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.purchase_order.style,purchase_number__id=item.purchase_order.id).aggregate(Sum('quantity'))['quantity__sum']
                if temp_qty is not None and temp_qty!=0:
                    gmt_qty+=temp_qty
        return gmt_qty
    
    @property
    def budgeted_styles(self):
        styles = ConsolidatedMergedCMs.objects.filter(consolidated_base_cm=self)
        str_style = []
        for item in styles:
            str_style.append(item.consolidated_cm.style.style_number)
        return {
            'styles': str_style,           
            }
 
class ConsolidatedMergedCMs(models.Model):
    consolidated_base_cm = models.ForeignKey(ConsolidatedBaseCMs, related_name='consolidated_base_cm',on_delete=models.CASCADE)
    consolidated_cm = models.ForeignKey(CMCosts, on_delete=models.CASCADE, related_name = 'consolidated_cost_cm')
    def delete(self, *args, **kwargs):
        # Add your custom validation conditions here
        if  ConsolidatedCMBudgets.objects.filter(consolidated_base_cm=self.consolidated_base_cm).exists():
            raise ValidationError('Object is merged in Budget')

        # Perform the actual deletion if no validation error is raised
        super(ConsolidatedMergedCMs, self).delete(*args, **kwargs)

class ConsolidatedCMBudgets(models.Model):   
    consolidated_base_cm = models.ForeignKey(ConsolidatedBaseCMs, on_delete = models.CASCADE, related_name = 'consolidated_base_cm_budget')
    smv = models.FloatField(validators=[MinValueValidator(0)], blank=True, default=0)
    efficiency = models.FloatField(validators=[MinValueValidator(0)], blank=True, default=0)
    number_of_machine = models.FloatField(validators=[MinValueValidator(0)], blank=True, default=0)
    man_power = models.PositiveIntegerField(validators=[MinValueValidator(0)], blank=True, default=1)
    target_production_per_minute = models.FloatField(validators=[MinValueValidator(0)], blank=True, default=0)
    machine_cost_per_minute = models.FloatField(validators=[MinValueValidator(0)], blank=True, default=0)
    others = models.FloatField(blank=True, default=0)

    def save(self, *args, **kwargs):
        
        if self.others:
            self.smv = 0 if self.smv == None else self.smv
            self.efficiency = 0 if self.efficiency == None else self.efficiency
            self.number_of_machine = 0 if self.number_of_machine == None else self.number_of_machine
            self.man_power = 0 if self.man_power == None else self.man_power
            self.target_production_per_minute = 0 if self.target_production_per_minute == None else self.target_production_per_minute
            self.machine_cost_per_minute = 0 if self.machine_cost_per_minute == None else self.machine_cost_per_minute
            self.total_cost_per_gmts = self.others
            super(ConsolidatedCMBudgets, self).save(*args, **kwargs)
        
        else:
            
            try:
                self.machine_cost_per_minute = 0 if self.machine_cost_per_minute == None else self.machine_cost_per_minute
                self.number_of_machine = 0 if self.number_of_machine == None else self.number_of_machine
                self.total_cost_per_gmts = (self.machine_cost_per_minute * self.number_of_machine) / 1
                super(ConsolidatedCMBudgets, self).save(*args, **kwargs)

            except ZeroDivisionError:
                self.total_cost_per_gmts = 0
                super(CMCosts, self).save(*args, **kwargs)
    
    @property

    def cost_per_unit(self):
        
        if self.others:
            return self.others
        
        else:
            
            try:
                cost_per_gmt = self.machine_cost_per_minute * self.number_of_machine / self.man_power
           
            except:
               raise ZeroDivisionError
            
            return cost_per_gmt
        
    @property   
     
    def unit_cost(self):
        return self.cost_per_unit* self.consolidated_base_cm.gmt_qty