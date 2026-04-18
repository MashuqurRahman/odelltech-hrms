from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Sum

from merchant_app.models import budget_models, lot_number_models
from registration_app.models import user_models
from ..models import choices
from merchant_app.views import global_function

class ProductionRequests(models.Model):
    budget = models.ForeignKey(budget_models.BudgetNames, on_delete=models.PROTECT, related_name='production_request_budget')
    style = models.ForeignKey(budget_models.Budgets, on_delete=models.PROTECT, related_name='production_request_style')
    fab_inhouse_date = models.DateField(verbose_name='Fabric In-House Date')
    pcd_date = models.DateField(verbose_name='PCD Date')
    delivery_date = models.DateField(verbose_name='Delivery Date')
    remarks = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='production_request_created_by', blank=True, null=True)
    updated_by = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='production_request_updated_by', blank=True, null=True)
    submit_status = models.CharField(max_length=20, choices=choices.submission_status_choice, default='not_submitted')

    def clean(self):
        super().clean()

        errors = {}
        if getattr(self, 'fab_inhouse_date', None) and getattr(self, 'pcd_date', None) and self.fab_inhouse_date >= self.pcd_date:
            errors['pcd_date'] = 'PCD Date should be greater than Fabric Inhouse Date'
           
        if getattr(self, 'pcd_date', None) and getattr(self, 'delivery_date', None) and self.pcd_date >= self.delivery_date:
            errors['delivery_date'] = 'Delivery Date should be greater than PCD Date'

        if errors:
            raise ValidationError(errors)

        
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.budget}/{self.style}'
    
    @property
    def ttl_value(self):
        lot_ids = self.production_request_lots.values_list('lot_number__id', flat=True)
        return lot_number_models.LotNumbers.objects.filter(id__in=lot_ids).aggregate(total_value=Sum('quantity'))['total_value'] or 0

    @property
    def gmt(self):
        return lot_number_models.LotNumbers.objects.filter(purchase_number__style=self.style.style).aggregate(total_qty=Sum('quantity'))['total_qty'] or 0

    @property
    def total_value(self):
        cost_summary = global_function.costing_summary_calculation(self.style.style.id)
        total_cost = cost_summary.get('fob', 0) if self.style.style.mode_of_price == 'FOB' else 0
        return round(total_cost * self.ttl_value, 4)

class ProductionRequestLots(models.Model):
    production_request = models.ForeignKey(ProductionRequests, on_delete=models.PROTECT, related_name='production_request_lots', verbose_name='Production Request')
    lot_number = models.ForeignKey(lot_number_models.LotNumbers, on_delete=models.PROTECT, related_name='production_request_lot_no', verbose_name='Lot Numbers')

    def __str__(self):
        return self.production_request