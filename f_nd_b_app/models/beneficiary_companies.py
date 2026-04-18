from django.db import models
from hr_app.models import department_models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from accounts_app.models import f_nd_b_user_models,organization_models
from datetime import datetime 
from merchant_app.models import budget_models,finance_companies_models
from f_nd_b_app.models import files_models
from . import choices
from merchant_app.models import lot_number_models,purchase_order_models,style_models,fabric_models,supplier_models,terms_condition_models,procurement_models,fabric_unit_models
from django.db.models import Sum
from decimal import Decimal
from django.apps import apps
class F_nb_B_BeneficiaryCompanies(models.Model):
    company=models.ForeignKey(finance_companies_models.FinanceCompanies,on_delete=models.PROTECT,related_name='f_nd_b_company')
    branch=models.ForeignKey(organization_models.Accounts_Branches,on_delete=models.PROTECT,related_name='%(app_label)s_%(class)s_branch',blank=True,null=True)
    department=models.ForeignKey(organization_models.Accounts_Departments,on_delete=models.PROTECT,related_name="f_nd_b_department")
    logo = models.ImageField(upload_to='f_nd_b/company-logo/', blank=True, null=True)
    def save(self,*args,**kwargs):

        self.branch = self.department.branch
        super(F_nb_B_BeneficiaryCompanies,self).save(*args,**kwargs)


    def __str__(self):
        return str(self.company.name)
    class Meta:
        unique_together=('company','department','branch')




PURPOSE_CHOICES = (
        ('','--SELECT--'),
        ('btb', 'BTB'),
        ('ecc', 'ECC'),
        ('long_term', 'Long Term'),
        ('govt', 'Government Purpose'),
    )
CURRENCY_CHOICES = (
        ('','--SELECT--'),
        ('BDT', 'BDT'),
        ('USD', 'USD'),
    )

class AccountType (models.Model):
    ac_head = models.CharField(
        max_length=30,)
    purpose = models.CharField(
        max_length=20,
        choices=PURPOSE_CHOICES
    )
    priority = models.PositiveIntegerField(default=1)
    currency = models.CharField(
        max_length=10,
        choices=CURRENCY_CHOICES,
    )
    # bank=models.ForeignKey(organization_models.Banks,on_delete=models.PROTECT,related_name='file_bank_account')
    def __str__(self):
        return f"{self.ac_head}"
class BankAccount(models.Model):

    finance_company = models.ForeignKey(F_nb_B_BeneficiaryCompanies,
        on_delete=models.CASCADE,
        related_name='bank_accounts'
    )
    ac_number = models.CharField(
        max_length=50,
        unique=True
    )
    ac_type=models.ForeignKey(AccountType,on_delete=models.PROTECT,
        related_name='bank_accounts_type')
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    bank=models.ForeignKey(organization_models.BankBranches,on_delete=models.PROTECT,related_name='file_bank_account')

    def __str__(self):
         return f"{self.ac_type} - {self.ac_number}"
    

    @property
    def balance(self):
        # initial balance
        initial = Decimal('0.00')

        if hasattr(self, 'current_balance'):
            initial = self.current_balance.initial_amount

        # sum of fund allocations
        allocated = self.fund_allocations_amount.aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')
        BTBSettlement= apps.get_model('f_nd_b_app', 'BTBSettlement')
        payment_obj=BTBSettlement.objects.filter(account=self)
        total_payment=0
        for obj in payment_obj:
            total_payment +=obj.final_payment
        return float(initial + allocated)-total_payment
    @property
    def balance_taka(self):
        initial = Decimal('0.00')

        if hasattr(self, 'current_balance'):
            initial = self.current_balance.initial_amount_with_taka or Decimal('0.00')
        FundAllocation = apps.get_model('f_nd_b_app', 'FundAllocation') 
        fund_obj=FundAllocation.objects.filter(account=self) 
        taka_allocated = Decimal('0.00')
        for temp in fund_obj:


            rate = temp.realisation.dollar_rate if temp.realisation else 0

            taka_allocated = rate * temp.amount
        return (initial + taka_allocated)
       
class AccountCurrentBalance(models.Model):
    bank_account = models.OneToOneField(
        BankAccount,
        on_delete=models.PROTECT,
        related_name='current_balance'
    )

    initial_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0
    )

    initial_amount_with_taka = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Balance - {self.bank_account.ac_number}"

