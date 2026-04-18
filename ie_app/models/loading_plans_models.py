from django.db import models
from ..models import line_list_models
from merchant_app.models import budget_models, style_models,finance_companies_models,purchase_order_models, lot_number_models,merchant_team_user_models
from django.db.models import Sum

class LoadingPlans(models.Model):
    budget = models.ForeignKey(budget_models.BudgetNames, on_delete=models.PROTECT, related_name='loding_plan_budget', blank=True, null=True, default="")
    style = models.ForeignKey(budget_models.Budgets, on_delete=models.PROTECT, related_name='loading_plan_budgeted_style')
    production_factory = models.ForeignKey(finance_companies_models.FinanceCompanies, on_delete=models.PROTECT, related_name='loding_plan_production_factory')
    line_no = models.ForeignKey(line_list_models.Line, on_delete=models.PROTECT, related_name='loding_plan_line_number')
    planned_qty = models.IntegerField()
    smv = models.FloatField()
    machine_used = models.FloatField()
    target_production_per_day = models.IntegerField()
    pcd = models.DateField()
    input_date = models.DateField()
    production_completion_date = models.DateField()
    propose_fri_date = models.DateField()
    sliding_days = models.IntegerField()
    number_of_working_days = models.IntegerField()
    plan_hr = models.IntegerField()
    buffer_days = models.IntegerField()
    remarks = models.CharField(max_length=255, blank=True, null=True)


    @property
    def order_qty(self):
        planned_pos = PlannedPOs.objects.filter(loading_plans=self)
        total_qty = 0
        for po in planned_pos:
            total_qty += lot_number_models.LotNumbers.objects.filter(purchase_number=po.po.purchase_order).aggregate(Sum('quantity'))['quantity__sum']
        return total_qty
    
    @property
    def po_number(self):
        pos = PlannedPOs.objects.filter(loading_plans=self)
        return pos
    
    @property
    def buyer_fri_date(self):
        planned_pos = PlannedPOs.objects.filter(loading_plans=self)
        for po in planned_pos:
            buyer_fri = lot_number_models.LotNumbers.objects.filter(purchase_number=po.po.purchase_order)
        return buyer_fri



    def __str__(self):
        return str(f"{self.style}:{self.line_no}:{self.input_date}")


    def save(self, *args, **kwargs):
        self.budget = self.style.budget_name   
        super().save(*args, **kwargs)


class PlannedPOs(models.Model):
    loading_plans = models.ForeignKey(LoadingPlans, on_delete=models.CASCADE, related_name='pos_loading_plans')
    po = models.ForeignKey(budget_models.BudgetPOS, on_delete=models.CASCADE, related_name='loading_plans_po')

    def __str__(self):
        return str(self.po)