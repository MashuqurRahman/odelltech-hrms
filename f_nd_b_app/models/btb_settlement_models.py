from django.db import models
from hr_app.models import department_models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from accounts_app.models import f_nd_b_user_models,organization_models
from datetime import datetime 
from merchant_app.models import budget_models
from f_nd_b_app.models import files_models,advance_payment_receiving_models,beneficiary_companies,f_nd_b_export_request_models,back_to_back_models
from . import choices
from merchant_app.models import lot_number_models,purchase_order_models,style_models,fabric_models,supplier_models,terms_condition_models,procurement_models,fabric_unit_models, registered_department_models, btb_opening_request_models,pi_upload_models,advance_adjustment_models
from django.db.models import Sum
from odell_hrm_project import global_choices
from decimal import Decimal
CASHFLOW_CHOICES=(
        ('','--SELECT--'),
        ('cash_in', 'Cash In'),
        ('cash_out', 'Cash Out'),
)
transaction_CHOICES=(
        ('','--SELECT--'),
        ('loan_ecc', 'Loan ECC'),
        ('lend', 'Lend'),
        ('realization', 'Realization'),
        ('deposit', 'Deposit'),
        ('payment', 'Payment'),
)
class BTBSettlement(models.Model):
    company=models.ForeignKey(beneficiary_companies.F_nb_B_BeneficiaryCompanies,on_delete=models.PROTECT,related_name='f_nd_b_company_file_btb_setelment')
    file=models.ForeignKey(files_models.Files,on_delete=models.PROTECT,related_name='file_btb_setelment',blank=True,null=True)
    account=models.ForeignKey(beneficiary_companies.BankAccount,on_delete=models.PROTECT,related_name="account_btb_setelment")
    order=models.ForeignKey(files_models.BacklogBudgets,on_delete=models.PROTECT,related_name="order_btb_setelment",blank=True,null=True)
    payment_date=models.DateField()
    is_payment_done=models.BooleanField(default=False)
    payment_amount=models.FloatField(blank=True,null=True)
    btb_payment_request=models.ForeignKey(back_to_back_models.BTBPayments,on_delete=models.PROTECT,related_name="btb_setelment_payment_request",blank=True,null=True)
    @property
    def final_payment(self):
        if self.payment_amount:
            return self.payment_amount
        else:
            payment_amount = BTBSettlementPI.objects.filter(btb_setelment=self).aggregate(
            total=Sum('payment_value')
        )['total'] or 0
        return payment_amount
    def save(self, *args, **kwargs):
        # Preserve old instance values if update
        if self.pk:
            old_instance = BTBSettlement.objects.get(pk=self.pk)
            old_order = old_instance.order
            old_file = old_instance.file
            old_btb_payment_request = old_instance.btb_payment_request

            if self.order is None and old_order:
                self.order = old_order
            if self.file is None and old_file:
                self.file = old_file
            if self.btb_payment_request is None and old_btb_payment_request:
                self.btb_payment_request = old_btb_payment_request

        super().save(*args, **kwargs)

        # Post-save actions
        if self.btb_payment_request:
            if self.is_payment_done:
                self.btb_payment_request.is_payment_done = True
                self.btb_payment_request.payment_date = self.payment_date
                self.btb_payment_request.save(update_fields=['is_payment_done', 'payment_date'])
            else:
                self.btb_payment_request.is_payment_done = False
                self.btb_payment_request.management_approval = "Approved"
                self.btb_payment_request.save(update_fields=['is_payment_done','management_approval'])
            
    @property
    def document(self):
        """
        Return all documents related to this BTB Settlement
        """
        return self.btbsetelment_pi_doc.all()

    # def save(self, *args, **kwargs):
    #     super().save(*args, **kwargs)

    #     if self.btb_payment_request:
    #         if self.is_payment_done:
    #             self.btb_payment_request.is_payment_done = True
    #             self.btb_payment_request.payment_date = self.payment_date
    #             self.btb_payment_request.save(update_fields=['is_payment_done', 'payment_date'])
class BTBSettlementPI(models.Model):
    btb_setelment=models.ForeignKey(BTBSettlement,on_delete=models.PROTECT,related_name="btbsetelment_pi")
    payment_pi_breakdown=models.ForeignKey(btb_opening_request_models.BTBPaymentBreakdown,on_delete=models.PROTECT,related_name="btb_setelment_pi_breakdown")
    payment_value=models.FloatField()

class BTBSettlementDocument(models.Model):
    btb_setelment=models.ForeignKey(BTBSettlement,on_delete=models.PROTECT,related_name="btbsetelment_pi_doc")
    document=models.FileField(upload_to='btb_setelment_documents/',blank=True,null=True,help_text="Upload document")


class AccountStatement(models.Model):
    account=models.ForeignKey(beneficiary_companies.BankAccount,on_delete=models.PROTECT,related_name="account_btb_Statement")
    date=models.DateField()
    cash_flow= models.CharField(max_length=10,choices=CASHFLOW_CHOICES,)
    transaction_type=models.CharField(max_length=100,choices=transaction_CHOICES)

    file=models.ForeignKey(files_models.Files,on_delete=models.PROTECT,related_name='file_btb_accsetelment',blank=True,null=True)
    order=models.ForeignKey(files_models.BacklogBudgets,on_delete=models.PROTECT,related_name="order_btb_accsetelment",blank=True,null=True)

    narration=models.CharField(max_length=250)
    amount=models.FloatField()
    model_name=models.CharField(max_length=250)
    objects_id=models.IntegerField()
    def __str__(self):
        return f"{self.account} - {self.amount}"