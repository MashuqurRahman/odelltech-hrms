from django.core.validators import MinValueValidator
from registration_app.models import user_models
from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from merchant_app.models import registered_department_models,budget_models,lot_number_models
from django.db.models import Sum
from django.core.exceptions import ValidationError
from odell_hrm_project import global_choices
class CommercialAndOtherCostings(models.Model):
    style = models.OneToOneField('Styles', related_name='commercial_and_other_costing_style', on_delete=models.PROTECT)
    agent_commision1 = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    agent_commision1_is_percent = models.BooleanField(default=False)
    agent_commision2 = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    agent_commision2_is_percent = models.BooleanField(default=False)
    commercial_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    commercial_cost_is_percent = models.BooleanField(default=False)
    profit_margin = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    profit_margin_is_percent = models.BooleanField(default=False)
    freight = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    insurance = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    duty = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    duty_is_percent = models.BooleanField(default=False)
    remarks = models.TextField(blank=True, null=True)
    others = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    courier_cost=  models.FloatField(blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='commercial_and_other_costing_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='commercial_and_other_costing_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='cost_commercial_and_other_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='commercial_and_other_costing_mother_organization', blank=True, null=True,on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='commercial_and_other_costing_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='commercial_and_other_costing_branch',blank=True, null=True, on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        self.agent_commision1 = 0 if self.agent_commision1 == None else self.agent_commision1
        self.agent_commision2 = 0 if self.agent_commision2 == None else self.agent_commision2
        self.commercial_cost = 0 if self.commercial_cost == None else self.commercial_cost
        self.profit_margin = 0 if self.profit_margin == None else self.profit_margin
        self.freight = 0 if self.freight == None else self.freight
        self.insurance = 0 if self.insurance == None else self.insurance
        self.duty = 0 if self.duty == None else self.duty
        self.others = 0 if self.others == None else self.others
        super(CommercialAndOtherCostings, self).save(*args, **kwargs)

    @property
    def commercial_total_cost(self):
        self.courier_cost = self.courier_cost if self.courier_cost else 0
        if self.courier_cost is not None:
            result = self.agent_commision1 + self.agent_commision2 + self.commercial_cost + self.profit_margin + self.freight + self.insurance + self.duty + self.others + self.courier_cost

        return result

class ConsolidatedBaseCommercialOther(models.Model):
    base_commercial_other = models.ForeignKey(CommercialAndOtherCostings, on_delete=models.CASCADE, related_name = 'consolidated_base_cost_commercial_other')
    budget  = models.ForeignKey('BudgetNames', on_delete=models.CASCADE, related_name = 'consolitaed_commercial_budget')
    

    @property
    def gmt_qty(self):
        gmt_qty = 0
        merged_commercialOther=ConsolidatedMergedCommercialOther.objects.filter(consolidated_base_commercial_other=self)
        for commercial in merged_commercialOther:
            budget_lot= budget_models.BudgetPOS.objects.filter(budget_name__id=self.budget.id,purchase_order__style=commercial.consolidated_commercial_other.style)
            for item in budget_lot:
                temp_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.purchase_order.style,purchase_number__id=item.purchase_order.id).aggregate(Sum('quantity'))['quantity__sum']
                if temp_qty is not None and temp_qty !=0:
                    gmt_qty+= temp_qty
        return gmt_qty
    
    @property
    def budgeted_styles(self):
        styles = ConsolidatedMergedCommercialOther.objects.filter(consolidated_base_commercial_other=self)
        str_style = []
        for item in styles:
            str_style.append(item.consolidated_commercial_other.style.style_number)
        return {
            'styles': str_style,           
            }
 
class ConsolidatedMergedCommercialOther(models.Model):
    consolidated_base_commercial_other = models.ForeignKey(ConsolidatedBaseCommercialOther, related_name='consolidated_base_commercial_other',on_delete=models.CASCADE)
    consolidated_commercial_other = models.ForeignKey(CommercialAndOtherCostings, on_delete=models.CASCADE, related_name = 'consolidated_cost_commercial_other')

    def delete(self, *args, **kwargs):
        # Add your custom validation conditions here
        if  ConsolidatedCommercialBudgets.objects.filter(consolidated_base_commercial = self.consolidated_commercial_other ).exists():
            raise ValidationError('Object is merged in Budget')

        # Perform the actual deletion if no validation error is raised
        super(ConsolidatedMergedCommercialOther, self).delete(*args, **kwargs)

class ConsolidatedCommercialBudgets(models.Model):
    budget_style = models.OneToOneField(budget_models.Budgets, on_delete=models.PROTECT, related_name='budget_style', null=True, default=None)
    consolidated_base_commercial = models.ForeignKey(ConsolidatedBaseCommercialOther, related_name='budget_consolidated_base_commercial', on_delete=models.PROTECT, blank=True, null=True)
    agent_commision1 = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    agent_commision1_is_percent = models.BooleanField(default=False)
    agent_commision2 = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    agent_commision2_is_percent = models.BooleanField(default=False)
    commercial_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    commercial_cost_is_percent = models.BooleanField(default=False)
    profit_margin = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    profit_margin_is_percent = models.BooleanField(default=False)
    freight = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    insurance = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    duty = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    duty_is_percent = models.BooleanField(default=False)
    remarks = models.TextField(blank=True, null=True)
    others = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    courier_cost=  models.FloatField(blank=True, null=True)
    
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='commercial_and_other_budget_create_by_user', blank=True, null=True)
    # updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    # updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    # entry_provider_user = models.ForeignKey(user_models.Users, related_name='commercial_and_other_costing_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    # department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='cost_commercial_and_other_department',blank=True, null=True,on_delete=models.PROTECT)
    # mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='commercial_and_other_costing_mother_organization', blank=True, null=True,on_delete=models.PROTECT)
    # sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='commercial_and_other_costing_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    # branch = models.ForeignKey(branch_models.Branches, related_name='commercial_and_other_costing_branch',blank=True, null=True, on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        self.agent_commision1 = 0 if self.agent_commision1 == None else self.agent_commision1
        self.agent_commision2 = 0 if self.agent_commision2 == None else self.agent_commision2
        self.commercial_cost = 0 if self.commercial_cost == None else self.commercial_cost
        self.profit_margin = 0 if self.profit_margin == None else self.profit_margin
        self.freight = 0 if self.freight == None else self.freight
        self.insurance = 0 if self.insurance == None else self.insurance
        self.duty = 0 if self.duty == None else self.duty
        self.others = 0 if self.others == None else self.others
        super(ConsolidatedCommercialBudgets, self).save(*args, **kwargs)

    @property   
     
    def gmt_qty(self):
        purchase_orders = list(budget_models.BudgetPOS.objects.filter(budget_name = self.budget_style.budget_name).values_list('purchase_order', flat=True))

        gmt_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__style=self.budget_style.style,purchase_number__id__in = purchase_orders).aggregate(Sum('quantity'))['quantity__sum'] or 0
        return gmt_qty















