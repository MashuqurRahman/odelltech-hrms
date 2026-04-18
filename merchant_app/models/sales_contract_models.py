from .registered_department_models import UserHistory
from . import lot_number_models,style_models,merchant_team_models,supplier_models,fabric_models,fabric_unit_models,registered_department_models,accessory_models,accessory_unit_models,budget_models,purchase_order_models, terms_condition_models,buyer_info_models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from . import choices
from django.db.models import Sum
from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from hr_app.models import employee_models
from .registered_department_models import UserHistory, MerchantDepartments
from merchant_app.models import merchant_team_models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
import re
from datetime import datetime
from django.apps import apps
docment_type=(
    ('lc',"LC"),
    ('sc',"SC")
)
class BuyerSalesContracts(UserHistory):
    total_value=models.FloatField()
    sales_contract_no=models.CharField(max_length=140,unique=True)
    team = models.ForeignKey(merchant_team_models.MerchantTeams, related_name='sales_contract_team', on_delete=models.PROTECT, blank=True, null=True)  
    delivery_terms = models.CharField(choices=choices.delivery_terms_choices, max_length=20, blank=True, null=True)
    payment_terms = models.ForeignKey(terms_condition_models.PaymentTerms, on_delete=models.PROTECT, related_name='payment_terms_buyer_sales_contract', blank=True, null=True)
    lc_ship_date = models.DateField(blank=True, null=True)
    lc_experty_date = models.DateField(blank=True, null=True)
    export_date = models.DateField(blank=True, null=True)
    lc_issuing_bank=models.ForeignKey(buyer_info_models.BuyerBanks,related_name="buyer_lc_issuing_bank",on_delete=models.PROTECT,blank=True,null=True)
    @property
    def mdr_sales_balance(self):
        MDRSalesContracts_obj = apps.get_model('f_nd_b_app', 'MDRSalesContracts')
        total_replaced = MDRSalesContracts_obj.objects.filter(
            mdr_sales_contract=self
        ).aggregate(total=Sum('replaced_value'))['total'] or 0
        return self.total_value - total_replaced
    def __str__(self):
            return "{} Value ${}".format(self.sales_contract_no, self.total_value)

class SalesContractBudgets(models.Model):
    sales_contract=models.OneToOneField(BuyerSalesContracts,on_delete=models.PROTECT,related_name='buyer_sale_contract')
    budget=models.ForeignKey(budget_models.BudgetNames,on_delete=models.PROTECT,related_name='sale_contract_budget')

class SalesContractStyles(models.Model):
    sales_contract=models.ForeignKey(BuyerSalesContracts,on_delete=models.PROTECT,related_name='buyer_sale_contract_style')
    style=models.ForeignKey(style_models.Styles,on_delete=models.PROTECT,related_name='sale_contract_style')

class SalesContractPOs(models.Model):
    sales_contract=models.ForeignKey(BuyerSalesContracts,on_delete=models.PROTECT,related_name='buyer_sale_contract_style_po')
    po=models.OneToOneField(purchase_order_models.PurchaseOrders,on_delete=models.PROTECT,related_name='sale_contract')

class SalesContractDocumentTypes(models.Model):
    sales_contract=models.ForeignKey(BuyerSalesContracts,on_delete=models.PROTECT,related_name='buyer_sale_contract_style_doc_type')
    type=models.CharField(max_length=250,choices=docment_type)
    
class SalesContractDocuments(models.Model):
    sales_contract=models.ForeignKey(BuyerSalesContracts,on_delete=models.PROTECT,related_name='buyer_sale_contract_style_doc')
    document_type=models.ForeignKey(SalesContractDocumentTypes,on_delete=models.PROTECT,related_name='sale_contract_docment')
    document_no=models.CharField(max_length=250)
    documnent=models.FileField(upload_to ='merchandising/sale_contract/')
    terms_condition=models.TextField()