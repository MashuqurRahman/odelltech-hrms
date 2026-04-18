from django.db import models
from hr_app.models import department_models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from accounts_app.models import f_nd_b_user_models,organization_models
from datetime import datetime 
from merchant_app.models import budget_models

from f_nd_b_app.models import files_models,advance_payment_receiving_models,beneficiary_companies,f_nd_b_export_request_models,financial_calculation_models

from . import choices
from merchant_app.models import lot_number_models,purchase_order_models,style_models,fabric_models,supplier_models,terms_condition_models,procurement_models,fabric_unit_models, registered_department_models, btb_opening_request_models,pi_upload_models,advance_adjustment_models
from django.db.models import Sum
from odell_hrm_project import global_choices
from decimal import Decimal
class BillsRealisation(models.Model):

    fac = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    lac = models.DecimalField(max_digits=15, decimal_places=2, default=0)

    air_freight = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    dollar_rate = models.DecimalField(max_digits=10, decimal_places=2)
    short = models.DecimalField(max_digits=15, decimal_places=2,default=0)
    payment_date = models.DateField()
    realised_date = models.DateField(blank=True, null=True)

    file=models.ForeignKey(files_models.Files,on_delete=models.PROTECT,related_name='file_bill_collcation')
    order_no=models.ForeignKey(files_models.BacklogBudgets,on_delete=models.PROTECT,related_name="bill_order_realisation",blank=True,null=True)
    bill_collcation=models.ForeignKey(f_nd_b_export_request_models.FnbBExportRequests,on_delete=models.PROTECT,related_name='bill_collcation_realisation')
    fdbc = models.ForeignKey(
        advance_payment_receiving_models.FDBC,
        on_delete=models.PROTECT,
        related_name="bill_realisations",
    )

    bank_discrapancy_value = models.DecimalField(max_digits=15, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    remarks=models.CharField(max_length=250,blank=True,null=True)
    is_exceptional=models.BooleanField(default=False,blank=True,null=True)

    @property
    def realised_value(self):
        bill_value = Decimal(self.bill_collcation.bill_submitted_value) or Decimal('0.00')

        fac = self.fac or Decimal('0.00')
        short = self.short or Decimal('0.00')
        lac = self.lac or Decimal('0.00')
        air_freight = self.air_freight or Decimal('0.00')
        bank_dis = self.bank_discrapancy_value or Decimal('0.00')

        return (bill_value - (fac + lac + air_freight + bank_dis+short)).quantize(Decimal('0.00'))


    @property
    def due(self):
        total_realisation_value=FundAllocation.objects.filter(realisation=self).aggregate(total_btb=Sum('amount'))['total_btb'] or Decimal('0.00')

        return self.realised_value -total_realisation_value

    def __str__(self):
        return f"Bill Realisation #{self.id} - {self.realised_value}"

    class Meta:
        ordering = ['-payment_date']


type=(

    ('realisation','Realisation'),
    ('ecc_pcc','Ecc PCC'),
)


class FundAllocation(models.Model):
    realisation = models.ForeignKey(
        BillsRealisation,
        on_delete=models.PROTECT,

        related_name="fund_allocations",
        blank=True,
        null=True
    )
    ecc_pcc=models.ForeignKey(financial_calculation_models.FinancialCalculations,on_delete=models.PROTECT,related_name="ecc_pcc_obj",blank=True,null=True)

    account = models.ForeignKey(
        beneficiary_companies.BankAccount,
        on_delete=models.PROTECT,
        related_name="fund_allocations_amount"
    )

    amount = models.DecimalField(max_digits=15, decimal_places=2)

    type=models.CharField(max_length=200,choices=type,blank=True,null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    # @property
    # def amount_taka(self):
    #     rate = self.realisation.dollar_rate or Decimal('0.00')
    #     print('temp')
    #     return (self.amount * rate).quantize(Decimal('0.00'))
    def clean(self):
        if self.amount <= 0:
            raise ValidationError("Allocation amount must be greater than zero.")

        total_allocated = (
            FundAllocation.objects
            .filter(realisation=self.realisation)
            .exclude(pk=self.pk)
            .aggregate(total=models.Sum('amount'))['total'] or 0
        )

        if total_allocated + self.amount > self.realisation.realised_value:
            raise ValidationError("Allocated amount exceeds realised value.")

    def __str__(self):
        return f"{self.account} - {self.amount}"