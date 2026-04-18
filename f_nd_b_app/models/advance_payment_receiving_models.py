from django.db import models
from ..models import files_models
from django.db.models import Sum
from commercial_app.models import export_models
class AdvancePaymentReceivings(models.Model):
    order = models.OneToOneField(files_models.FileBudgets, on_delete=models.PROTECT, related_name='advance_payment_receiving_order')
    amount = models.FloatField()
    relevent_document = models.FileField(upload_to='advance-pyment-relevant-document/', blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.order}/{self.amount}"
    @property
    def total_value(self):
        result = AdvancePaymentRevisions.objects.filter(adv_payment_receiving=self).aggregate(total=Sum('value'))
        return (self.amount + (result['total'] or 0)) 
    @property
    def adjustment_rate(self):

        till_adjustment_obj=export_models.CommercialExportRequests.objects.filter(export_request__budget=self.order.budget,is_advance_adjusted=True)
        till_adjustment_pcs=0
        till_adjustment_amount=0
        for obj in till_adjustment_obj:
            till_adjustment_pcs+=obj.shipped_qty
            till_adjustment_amount+=obj.shipped_value
        numerator = (self.total_value - till_adjustment_amount)
        denominator = (self.order.budget.total_qty_value.get('total_gmt_qty', 0) - till_adjustment_pcs)

        if denominator == 0:
            return 0  # or handle differently to avoid ZeroDivisionError

        adjustment_rate = numerator / denominator
        return adjustment_rate
        
class AdvancePaymentRevisions(models.Model):
    adv_payment_receiving = models.ForeignKey(AdvancePaymentReceivings, on_delete=models.PROTECT, related_name='receiving_payment_revisions')
    value = models.FloatField()
    remarks = models.TextField(blank=True, null=True)

class FDBC(models.Model):
    fdbc = models.CharField(max_length=250,blank=True, null=True)
    def __str__(self):
        return self.fdbc or ""