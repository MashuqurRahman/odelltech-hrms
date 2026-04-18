from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Sum

from merchant_app.models import budget_models, lot_number_models
from registration_app.models import user_models
from ..models import choices
from merchant_app.views import global_function
from django.core.validators import MinValueValidator
FNB_STATUS_CHOICES = [
        ('not_submitted', ('Not Submitted')),
        ('submitted', ('Submitted')),
        ('approved', ('Approved')),
        ('back_to_merchant', ('Back To Merchant')),

    ]
class AdvanceAdjustmentRequests(models.Model):
    budget = models.ForeignKey(budget_models.BudgetNames, on_delete=models.PROTECT, related_name='advance_adjustment_request_budget')
    adjusted_value= models.DecimalField(max_digits=12, decimal_places=2,validators=[MinValueValidator(0)])
    to_be_adjusted= models.DecimalField(max_digits=12, decimal_places=2,validators=[MinValueValidator(0)])
    recive_date=models.DateField()
    fnb_status=models.CharField(max_length=200,choices=FNB_STATUS_CHOICES)
    mrd_remarks=models.CharField(max_length=250,blank=True,null=True)
    fnb_remarks=models.CharField(max_length=250,blank=True,null=True)
    def __str__(self):
        return f"Adjustment Request (Budget: {self.budget}, Status: {self.fnb_status})"

class AdvanceAdjustmentLot(models.Model):
    advance_request=models.ForeignKey(AdvanceAdjustmentRequests,related_name="lot_advance_request",on_delete=models.PROTECT)
    lot=models.ForeignKey(lot_number_models.LotNumbers,related_name="lot_request_for_advance",on_delete=models.PROTECT)
    adjustment_price=models.FloatField()
    def __str__(self):
        return f"Lot {self.lot.lot_number} - Adj. Price: {self.adjustment_price}"