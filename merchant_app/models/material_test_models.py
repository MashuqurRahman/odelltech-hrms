from registration_app.models import user_models
from django.db import models
from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from merchant_app.models import style_models, registered_department_models, budget_models,lot_number_models
from django.db.models import Sum
from . import choices
class MaterialTestCosts(models.Model):
    style = models.OneToOneField(style_models.Styles, related_name='material_test_costs_style', on_delete=models.PROTECT)
    fabric_test_description = models.TextField(blank=True, null=True)
    fabric_test_cost = models.FloatField(blank=True, null=True)
    trim_test_description = models.TextField(blank=True, null=True)
    trim_test_cost = models.FloatField(blank=True, null=True)
    thread_test_description = models.TextField(blank=True, null=True)
    thread_test_cost = models.FloatField(blank=True, null=True)
    wash_test_description = models.TextField(blank=True, null=True)
    wash_test_cost = models.FloatField(blank=True, null=True)
    embroidery_test_description = models.TextField(blank=True, null=True)
    embroidery_test_cost = models.FloatField(blank=True, null=True)
    print_test_description = models.TextField(blank=True, null=True)
    print_test_cost = models.FloatField(blank=True, null=True)
    garment_test_cost = models.FloatField(blank=True, null=True,default=0)
    remarks = models.CharField(max_length=150,blank=True,null=True)
    
    total_cost_per_gmts = models.FloatField(blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='quotation_material_test_cost_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='quotation_material_test_cost_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='quotation_material_test_cost_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='quotation_material_test_cost_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='quotation_material_test_cost_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='quotation_material_test_cost_branch', blank=True, null=True,on_delete=models.PROTECT)

    @property
    def total_cost_per_gmts(self):
        return self.fabric_test_cost+ self.trim_test_cost+self.thread_test_cost+self.wash_test_cost+self.embroidery_test_cost+self.print_test_cost+self.garment_test_cost
    
    def save(self, *args, **kwargs):
        self.fabric_test_description = 'Not Applicable' if self.fabric_test_description == '' else self.fabric_test_description
        self.fabric_test_cost = 0 if self.fabric_test_cost == None else self.fabric_test_cost
        self.trim_test_description = 'Not Applicable' if self.trim_test_description == '' else self.trim_test_description
        self.trim_test_cost = 0 if self.trim_test_cost == None else self.trim_test_cost
        self.thread_test_description = 'Not Applicable' if self.thread_test_description == '' else self.thread_test_description
        self.thread_test_cost = 0 if self.thread_test_cost == None else self.thread_test_cost
        self.wash_test_description = 'Not Applicable' if self.wash_test_description == '' else self.wash_test_description
        self.wash_test_cost = 0 if self.wash_test_cost == None else self.wash_test_cost
        self.embroidery_test_description = 'Not Applicable' if self.embroidery_test_description == '' else self.embroidery_test_description
        self.embroidery_test_cost = 0 if self.embroidery_test_cost == None else self.embroidery_test_cost
        self.print_test_description = 'Not Applicable' if self.print_test_description == '' else self.print_test_description
        self.print_test_cost = 0 if self.print_test_cost == None else self.print_test_cost
        self.garment_test_cost = 0 if self.garment_test_cost == None else self.garment_test_cost
        # self.total_cost_per_gmts = self.fabric_test_cost + self.trim_test_cost + self.thread_test_cost + self.wash_test_cost + self.embroidery_test_cost + self.print_test_cost
        super(MaterialTestCosts, self).save(*args, **kwargs)

    @property
    def total_test_cost(self):
        return self.fabric_test_cost + self.trim_test_cost + self.thread_test_cost + self.wash_test_cost + self.embroidery_test_cost + self.print_test_cost
        
class ConsolidatedBaseTests(models.Model):
    base_test = models.ForeignKey(MaterialTestCosts, on_delete=models.CASCADE, related_name = 'consolidated_base_cost_test')
    budget = models.ForeignKey(budget_models.BudgetNames, on_delete=models.CASCADE, related_name='base_test_budget',)
    cmptw_material = models.ForeignKey(budget_models.CMPTW_Materials, on_delete=models.PROTECT, related_name='cmptw_base_test_material', null=True, default=None)
    def __str__(self):
        return  str(self.base_test.style)
    @property
    def gmt_qty(self):
        gmt_qty = 0
        merged_test=ConsolidatedMergedTests.objects.filter(consolidated_base_test=self)
        for test in merged_test:
            budget_lot= budget_models.BudgetPOS.objects.filter(budget_name__id=self.budget.id,purchase_order__style=test.consolidated_test.style)
            for item in budget_lot:
                temp_qty = lot_number_models.LotNumbers.objects.filter(purchase_number__style=item.purchase_order.style,purchase_number__id=item.purchase_order.id).aggregate(Sum('quantity'))['quantity__sum']
                if temp_qty is not None and temp_qty!=0:           
                
                    gmt_qty+=temp_qty
                    
        return gmt_qty
    
    @property
    def budgeted_styles(self):
        style_ids = ConsolidatedMergedTests.objects.filter(consolidated_base_test=self).values_list('consolidated_test__style',flat=True)
        styles = style_models.Styles.objects.filter(id__in=list(style_ids))

        # str_style = []
        # for item in styles:
        #     str_style.append(item.consolidated_test.style.style_number)
        return styles
class ConsolidatedMergedTests(models.Model):
    consolidated_base_test = models.ForeignKey(ConsolidatedBaseTests, related_name='consolidated_base_test',on_delete=models.CASCADE)
    consolidated_test = models.ForeignKey(MaterialTestCosts, on_delete=models.CASCADE, related_name = 'consolidated_cost_test')

class ConsolidatedTestBudget(models.Model):
    base_test = models.OneToOneField(ConsolidatedBaseTests, on_delete=models.PROTECT, related_name='consolidated_base_budget_test')
    fabric_test_description = models.TextField(blank=True, null=True)
    fabric_test_cost = models.FloatField(blank=True, null=True)
    trim_test_description = models.TextField(blank=True, null=True)
    trim_test_cost = models.FloatField(blank=True, null=True)
    thread_test_description = models.TextField(blank=True, null=True)
    thread_test_cost = models.FloatField(blank=True, null=True)
    wash_test_description = models.TextField(blank=True, null=True)
    wash_test_cost = models.FloatField(blank=True, null=True)
    embroidery_test_description = models.TextField(blank=True, null=True)
    embroidery_test_cost = models.FloatField(blank=True, null=True)
    print_test_description = models.TextField(blank=True, null=True)
    print_test_cost = models.FloatField(blank=True, null=True)
    total_cost_per_gmts = models.FloatField(blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    supplier_type=models.CharField(max_length=100,choices=choices.supplier_type,default='by_cash')

    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='budget_test_cost_create_by_user', blank=True, null=True)

    def save(self, *args, **kwargs):
        self.fabric_test_description = 'Not Applicable' if self.fabric_test_description == '' else self.fabric_test_description
        self.fabric_test_cost = 0 if self.fabric_test_cost == None else self.fabric_test_cost
        self.trim_test_description = 'Not Applicable' if self.trim_test_description == '' else self.trim_test_description
        self.trim_test_cost = 0 if self.trim_test_cost == None else self.trim_test_cost
        self.thread_test_description = 'Not Applicable' if self.thread_test_description == '' else self.thread_test_description
        self.thread_test_cost = 0 if self.thread_test_cost == None else self.thread_test_cost
        self.wash_test_description = 'Not Applicable' if self.wash_test_description == '' else self.wash_test_description
        self.wash_test_cost = 0 if self.wash_test_cost == None else self.wash_test_cost
        self.embroidery_test_description = 'Not Applicable' if self.embroidery_test_description == '' else self.embroidery_test_description
        self.embroidery_test_cost = 0 if self.embroidery_test_cost == None else self.embroidery_test_cost
        self.print_test_description = 'Not Applicable' if self.print_test_description == '' else self.print_test_description
        self.print_test_cost = 0 if self.print_test_cost == None else self.print_test_cost
        self.total_cost_per_gmts = 0
        super(ConsolidatedTestBudget, self).save(*args, **kwargs)
    @property
    def total_test_cost(self):
        return (self.fabric_test_cost + self.trim_test_cost + self.thread_test_cost + self.wash_test_cost + self.embroidery_test_cost + self.print_test_cost)*self.base_test.gmt_qty
    
    @property
    def unit_test_cost(self):
        return (self.fabric_test_cost + self.trim_test_cost + self.thread_test_cost + self.wash_test_cost + self.embroidery_test_cost + self.print_test_cost)
    
    @property
    def description_summary(self):
        parts = []
        if self.fabric_test_description:
            parts.append(f"Fabric: {self.fabric_test_description}")
        if self.trim_test_description:
            parts.append(f"Trim: {self.trim_test_description}")
        if self.thread_test_description:
            parts.append(f"Thread: {self.thread_test_description}")
        if self.wash_test_description:
            parts.append(f"Wash: {self.wash_test_description}")
        if self.embroidery_test_description:
            parts.append(f"Embroidery: {self.embroidery_test_description}")
        if self.print_test_description:
            parts.append(f"Print: {self.print_test_description}")
        return " | ".join(parts) if parts else "No test descriptions"