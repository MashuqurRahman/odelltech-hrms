from django.db import models
from merchant_app.models import merchant_team_models, registered_department_models, purchase_order_models, style_models,supplier_models, terms_condition_models, lot_number_models,buyer_info_models
from registration_app.models import user_models
from mother_organization_app.models import sister_organization_models, branch_models, mother_organization_models
from . import choices
from django.core.validators import MinValueValidator
from django.db.models import Sum
# from f_nd_b_app.models.files_models import FileBudgets
# from f_nd_b_app.models.files_models
import importlib
from odell_hrm_project import global_choices
from django.utils.timezone import now
from django.utils import timezone

budget_approval_status_tuple = (
    ('on_progress', 'On Progress'),
    ('Pending', 'Pending'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
)

budget_submit_status_tuple = (
    ('', '--SELECT--'),
    ('not_submit', 'Submit Again'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
)
management_budget_submit_status_tuple = (
    ('', '--SELECT--'),
    ('not_submit', 'Submit Again'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
    ('change_with_tracking', ' Change With Tracking'),
)

cmptw_material_type_choices = (
    ('', '--SELECT--'),
    ('fabrics','Fabrics'),
    ('accessories','Accessories'),
    ('wash','Wash'),
    ('embroidery','Embroidery'),
    ('print','Print'),
    ('test','Test'),
    
)

supplier_type_choices =(
    ('','--SELECT--'),
    ('nominated', 'Nominated'),
    ('own_source','Own Source'),
    ('foc', 'FOC')
) 
payment_system_choices=(
    ('', '--SELECT--'),
    ('btb', 'BTB'),
    ('cash', 'Cash'),
)
budget_action=(
    ('created','Created'),
    ('updated','Updated'),
    ('deleted','Deleted'),
)
class ActiveBudgetManager(models.Manager): 
    def get_queryset(self):
        return super().get_queryset().filter(fnb_active=True)

class BudgetNames(models.Model):
    name = models.CharField(max_length=220, unique= True)
    finance_company = models.ForeignKey('FinanceCompanies', related_name='finance_companies_budget_name', blank=True, null=True,on_delete=models.PROTECT)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    team = models.ForeignKey(merchant_team_models.MerchantTeams, related_name='budget_team', on_delete=models.PROTECT, blank=True, null=True)  
    # submit_status = models.BooleanField(blank=True, null=True)
    # budget_approval_status = models.CharField(choices= budget_approval_status_tuple, default='pending', max_length=100, blank=True, null=True)
    approved_by_user = models.ForeignKey(user_models.Users, related_name='e_budget_approved_user', on_delete=models.PROTECT, blank=True, null=True)
    management_comment = models.TextField(blank=True, null=True)
    management_budget_submit_status = models.CharField(default="not_submit", choices= management_budget_submit_status_tuple, max_length=20)
    comment = models.TextField(blank=True, null=True)
    budget_submit_status = models.CharField(default="not_submit", choices= budget_submit_status_tuple, max_length=20)
    management_user = models.ForeignKey(user_models.Users, related_name='e_budget_management_user', on_delete=models.PROTECT, blank=True, null=True)
    mode_of_price = models.CharField(max_length=150,choices=choices.budget_mode_of_price_choices, default='fob' )
    mode_of_order = models.CharField(max_length=150, choices=choices.budget_mode_of_order_choices, default='fob')
    buyer_name_old = models.CharField(max_length=150, blank=True, null=True)
    buyer_name = models.ForeignKey(buyer_info_models.Buyers,related_name='buyer_name_budgetName',on_delete=models.PROTECT)
    buyer_email = models.EmailField()
    buyer_contact_no = models.CharField(max_length=150)
    contact_information = models.TextField()
    agent_commission1_payment_mode = models.CharField(choices=global_choices.agent_commission_payment_mode,max_length=150, default='cash')
    agent_commission2_payment_mode = models.CharField(choices=global_choices.agent_commission_payment_mode,max_length=150, default='cash')
    budget_submit_time = models.DateTimeField(default=now)
    unlock_status=models.BooleanField(default=False)
    fnb_active = models.BooleanField(default=True)
    all_objects = models.Manager() 
    objects = ActiveBudgetManager()
    revision_number=models.IntegerField(default=0) 
    agent = models.ForeignKey(buyer_info_models.BuyerAgents, related_name='budget_agent', on_delete=models.PROTECT, blank=True,null=True)
    cm_saving=models.FloatField(default=0)
    is_large_budget=models.BooleanField(default=False)
    management_approval_time = models.DateTimeField(null=True, blank=True, default=None)
    class Meta:
        ordering = ['-id']

    def __str__(self):
        return self.name
    
    @property
    def sc_lc_info(self):
        try:
           return  importlib.import_module('merchant_app.models.sales_contract_models').SalesContractBudgets.objects.get(budget=self).sales_contract
        except:
            return 'Not Assigned'
    @property
    def total_qty_value(self):
        total_commercial_and_other_budget_cost=importlib.import_module('merchant_app.models.commercial_and_other_models').ConsolidatedCommercialBudgets.objects.filter(budget_style__budget_name__id = self.id)
        total_gmt_qty=0
        for commercial in total_commercial_and_other_budget_cost:
            total_gmt_qty+= commercial.gmt_qty
        return {
        'total_gmt_qty': total_gmt_qty,
        'grand_total_value':  self.sc_lc_info.total_value if self.sc_lc_info != 'Not Assigned' else 0  ,
        }
    @property
    
    def file_name(self):
        
        try:
           return  self.file_budget.file
        except:
            return 'Not Assigned'

    @property
    def file_budget(self):
        
        try:
           return  importlib.import_module('f_nd_b_app.models.files_models').FileBudgets.objects.get(budget=self)
        except:
            return 'Not Assigned'
        
    @property
    def mdr_Sales_Contract(self):
        try:
           return  importlib.import_module('merchant_app.models.sales_contract_models').SalesContractBudgets.objects.get(budget=self)
        except:
            return 'Not Assigned'
    def save(self, *args, **kwargs):
        
        if self.pk:
            previous = BudgetNames.all_objects.get(pk=self.pk)
            if previous.management_budget_submit_status == 'Approved' and self.management_budget_submit_status == 'not_submit':
                self.unlock_status=True
                self.revision_number=(previous.revision_number+1)

            budget_style=Budgets.objects.filter(budget_name=self)
            if len(budget_style)>6:
                self.is_large_budget=True
        super().save(*args, **kwargs)  

    @property
    def buyer_display(self):
        if self.buyer_name_old:
            return {
                'buyer': self.buyer_name_old,
                'buyer_old':True,
                'agent':self.agent
            }
        else:
            return {
                'buyer': self.buyer_name,
                'buyer_old':False,
                'agent':self.agent

            }
    
class Budgets(registered_department_models.UserHistory):
    style = models.ForeignKey('Styles', related_name='e_budget_style', on_delete=models.PROTECT)
    budget_name = models.ForeignKey(BudgetNames, related_name='budget_name_budgets', blank=True, null=True, on_delete=models.CASCADE)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='e_budget_department', blank=True, null=True,on_delete=models.PROTECT)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)  
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)   
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='e_budget_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='e_budget_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='e_budget_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='e_budget_branch', blank=True, null=True,on_delete=models.PROTECT)
    
    class Meta:
        unique_together = ('style', 'budget_name')

    def __str__(self):
        return self.style.style_number


class BudgetPOS(registered_department_models.UserHistory):
    budget = models.ForeignKey(Budgets, related_name='e_budget_po', on_delete=models.CASCADE, blank=True, null=True)
    purchase_order = models.ForeignKey(purchase_order_models.PurchaseOrders, related_name='e_budget_purchange_order', on_delete=models.PROTECT)
    budget_name = models.ForeignKey(BudgetNames, related_name='budget_name_budget_pos', blank=True, null=True, on_delete=models.CASCADE)
    # DOnt unse budget for any query.Budget data is not saving properly
    class Meta:
        unique_together = ('purchase_order',)
    
    def __str__(self):
        return str(self.purchase_order.purchase_order_number)

    @property
    def budget_style(self):
        return list(Budgets.objects.filter(budget_name = self.budget_name).values_list('style', flat=True))

class CMPTW_CMS(models.Model):
    budget = models.ForeignKey(BudgetNames, on_delete=models.PROTECT, related_name='cmptw_cm_budget')
    style = models.OneToOneField('Styles', on_delete=models.PROTECT, related_name='cmptw_cm_style' )
    price = models.FloatField()

    class Meta:
        unique_together = ('budget','style',)
    
    @property

    def gmt_qty(self):
        qty = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in = list(BudgetPOS.objects.filter(budget_name__id=id,purchase_order__style=self.style).values_list('purchase_order', flat=True))).aggregate(Sum('quantity'))['quantity__sum'] or 0
        return qty
    
    



class CMPTW_Materials(registered_department_models.UserHistory):
    budget = models.ForeignKey(BudgetNames, on_delete=models.PROTECT, related_name='cmptw_material_budget')
    type = models.CharField(max_length=150, choices=cmptw_material_type_choices)
    description = models.TextField()
    price = models.FloatField() #total_price
    supplier = models.ForeignKey(supplier_models.Suppliers, on_delete=models.PROTECT, related_name='cmptw_supplier')
    payment_term = models.ForeignKey(terms_condition_models.PaymentTerms, on_delete=models.PROTECT, related_name='cmptw_payment_term')
    supplier_type = models.CharField(max_length=150, choices=supplier_type_choices)
    consumption_per_gmt = models.FloatField()
    unit=models.CharField(max_length=150)
    wastage = models.FloatField(validators=[MinValueValidator(0)])
    payment_system = models.CharField(max_length=150, choices=payment_system_choices, default='btb')

    def __str__(self):
        return self.description
    @property
    def gmt_qty(self):
        return lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(BudgetPOS.objects.filter(budget_name = self.budget).values_list('purchase_order', flat=True))).aggregate(Sum('quantity'))['quantity__sum']
    @property
    def total_required(self):
       
        return (self.consumption_per_gmt+(self.consumption_per_gmt*(self.wastage/100)))*self.gmt_qty
    
    @property
    def cost_per_unit(self):
        if self.total_required >0.0:
          return (self.price/self.total_required)
        else:
            return 0

    
price_mode_choices=(
    ('fob', 'FOB'),
    ('cif', 'CIF'),
    ('cnf', 'CNF'),

)    

class CMPTWStylewisePrices(registered_department_models.UserHistory):
    budget = models.ForeignKey(BudgetNames, on_delete=models.PROTECT, related_name='cmptw_price_budget')

    style = models.ForeignKey(style_models.Styles, on_delete=models.CASCADE, related_name='cmptw_style_price')
    total_quoted_price = models.FloatField()
    price_mode = models.CharField(max_length=150, choices=price_mode_choices,null=True, blank=True)
    total_price = models.FloatField(null=True, blank=True)
    commercial = models.FloatField(blank=True, null=True, default=0)
    agent_commission = models.FloatField(blank=True, null=True, default=0)
  
    other = models.FloatField(blank=True, null=True, default=0)
    profit_margin = models.FloatField(blank=True, null=True, default=0)


    def save(self, *args, **kwargs):
        if self.total_price is None:
            self.total_price = 0

        if self.total_quoted_price is None:
            self.total_quoted_price = 0

        super().save(*args, **kwargs)
    @property
    def gmt_qty(self):
        
        return(lot_number_models.LotNumbers.objects.filter(purchase_number__id__in = list(BudgetPOS.objects.filter(budget_name=self.budget,purchase_order__style=self.style).values_list('purchase_order', flat=True))).aggregate(Sum('quantity'))['quantity__sum'] or 0)
    @property
    def per_pc_quoted_price(self):
        if self.gmt_qty != 0:
            return(self.total_quoted_price/self.gmt_qty)
        else: 
            return 0
    
    @property
    def per_pc_total_price(self):
        if self.total_price is not None and self.gmt_qty !=0:
            return(self.total_price/self.gmt_qty)
        else:
            return 0


    
    
class BudgetChangeLog(models.Model):
    budget_id=models.IntegerField()
    model_name=models.CharField(max_length=225)
    object_id=models.IntegerField()
    field_name=models.CharField(max_length=225)
    old_value=models.TextField(blank=True,null=True)
    new_value=models.TextField(blank=True,null=True)
    changed_at=models.DateTimeField()
    changed_by=models.ForeignKey(user_models.Users, on_delete=models.CASCADE, related_name='budget_user_changed_by')
    action=models.CharField(choices=budget_action,max_length=250)


class BudgetStyleAlias(models.Model):
    budget = models.ForeignKey(BudgetNames, on_delete=models.PROTECT, related_name='budget_style_alias')
    style = models.ForeignKey(style_models.Styles, on_delete=models.PROTECT, related_name='budget_style_alias_style')
    name = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.style}/{self.name}"