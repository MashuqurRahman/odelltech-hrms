from django.db import models
from hr_app.models import department_models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from accounts_app.models import f_nd_b_user_models,organization_models
from datetime import datetime 
from merchant_app.models import budget_models



from f_nd_b_app.models import files_models,beneficiary_companies,back_to_back_models

from . import choices
from merchant_app.models import lot_number_models,purchase_order_models,style_models,fabric_models,supplier_models,terms_condition_models,procurement_models,fabric_unit_models, registered_department_models, btb_opening_request_models,pi_upload_models
from django.db.models import Sum
from merchant_app.models import sales_contract_models

from django.core.validators import MinValueValidator
from datetime import date

calculation_head_choices =(
    ('','--SELECT--'),
    ('ecc','ECC'),
    ('pcc','PCC'),
    # ('negotiation', 'Negotiation')

)
purpose_choices=(
    ('','--SELECT--'),
    ('salary','Salary'),

    ('special_ecc','Special ECC'),
    ('revolving_ecc','Revolving ECC'),
    ('ecc_adjustment','ECC Adjustment'),
    # ('negotiation','Negotiation'),
    ('others','Others')
)
class FinancialCalculations(models.Model):
    file = models.ForeignKey(files_models.Files, related_name='financial_calculation_file', on_delete=models.PROTECT,blank=True,null=True)
    finance_company=models.ForeignKey(beneficiary_companies.F_nb_B_BeneficiaryCompanies,related_name="ecc_pcc_finance_company",on_delete=models.PROTECT)
    order_no=models.ForeignKey(files_models.BacklogBudgets,related_name="ecc_pcc_order_no",on_delete=models.PROTECT,blank=True,null=True)
    file_budget = models.ForeignKey(files_models.FileBudgets, related_name='fianacial_calculation_budget', on_delete=models.PROTECT,blank=True,null=True)
    ld_no=models.CharField(max_length=250,blank=True,null=True,unique=True)
    interest_rate=models.FloatField(default=0,validators=[MinValueValidator(0)])
    tenor=models.PositiveIntegerField(default=0)
    loan_create_date=models.DateField(blank=True,null=True)
    expiry_date=models.DateField(blank=True,null=True)
    btb_payment=models.ForeignKey(back_to_back_models.BTBPayments,related_name="force_loan_btb_payment",on_delete=models.PROTECT,blank=True,null=True)
    head = models.CharField(max_length=30, choices=calculation_head_choices)
    description = models.TextField(blank=True,null=True)
    value_tk = models.FloatField()
    conversion_rate = models.FloatField()
    remarks = models.TextField(blank=True, null=True)
    document = models.FileField(upload_to ='Finance_And_Banking/ECC_PCC/',blank=True, null=True)   
    purpose=models.CharField(max_length=100, choices=purpose_choices,)
    account=models.ForeignKey(beneficiary_companies.BankAccount,related_name='ecc_pcc_bank_account',on_delete=models.PROTECT,blank=True,null=True)
    is_settlement_done=models.BooleanField(default=False,blank=True,null=True)

    @property
    def value_dollar(self):
        if self.conversion_rate>0:
            return self.value_tk/self.conversion_rate
        else:
            return 0

    def save(self, *args, **kwargs):
        # 🔹 Preserve previous btb_payment if new value is None
        if self.pk:  # object already exists
            old = FinancialCalculations.objects.filter(pk=self.pk).first()
            if old and not self.btb_payment:
                self.btb_payment = old.btb_payment
        super().save(*args, **kwargs)

    @property
    def remaining_principle(self):
        total_settled = self.ld_settlement.aggregate(
            total=Sum('principle')
        )['total'] or 0

        return self.value_tk - total_settled


    @property
    def due_interest(self):

        if not self.loan_create_date or not self.value_tk or not self.interest_rate:
            return 0

        # per day interest
        per_day_interest = (self.value_tk * self.interest_rate) / 100 / 365

        # interest calculation end date
        if self.expiry_date and self.expiry_date < date.today():
            end_date = self.expiry_date
        else:
            end_date = date.today()

        days = (end_date - self.loan_create_date).days
        total_interest = days * per_day_interest

        # paid interest
        paid_interest = self.ld_settlement.aggregate(
            total=Sum('interset')
        )['total'] or 0

        return total_interest - paid_interest
class EccPccSettlement(models.Model):
    ld_no=models.ForeignKey(FinancialCalculations,related_name="ld_settlement",on_delete=models.PROTECT)
    principle=models.FloatField()
    interset=models.FloatField()
    deposit_date=models.DateField()
    settlement_account=models.ForeignKey(beneficiary_companies.BankAccount,related_name="settlement_ld",on_delete=models.PROTECT)
    remarks = models.TextField(blank=True, null=True)
    # @property
    # def due_interest(self):

    #     if not self.loan_create_date or not self.value_tk or not self.interest_rate:
    #         return 0

    #     # per day interest
    #     per_day_interest = (self.value_tk * self.interest_rate) / 100 / 365

    #     # interest calculation end date (expiry পার হলে আর বাড়বে না)
    #     if self.expiry_date and self.expiry_date < date.today():
    #         end_date = self.expiry_date
    #     else:
    #         end_date = date.today()

    #     days = (end_date - self.loan_create_date).days
    #     total_interest = days * per_day_interest

    #     # paid interest
    #     paid_interest = self.ld_settlement.aggregate(
    #         total=Sum('interset')
    #     )['total'] or 0

    #     return total_interest - paid_interest
        
    # @property
    # def remaining_principle(self):
    #     total_settled = self.ld_settlement.aggregate(
    #         total=Sum('principle')
    #     )['total'] or 0

    #     return self.value_tk - total_settled

