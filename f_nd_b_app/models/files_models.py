from django.db import models
from django.db.models import Sum
from hr_app.models import department_models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from accounts_app.models import f_nd_b_user_models,organization_models
from datetime import datetime 
from merchant_app.models import sales_contract_models, supplier_models,fabric_unit_models,accessory_unit_models,terms_condition_models,purchase_order_models
from f_nd_b_app.models import beneficiary_companies, files_models
from .choices import material_type_choices, costing_adjustment_type, payment_type
from django.db.models import Min,Max
from django.apps import apps
import os
from django.db import models
from django.core.validators import MinValueValidator
# from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
# from cryptography.hazmat.primitives import padding
# from cryptography.hazmat.backends import default_backend
import base64
import hashlib
# from django.contrib.auth.hashers import make_password,check_password
# from django.conf import settings
from ..middleware.f_nd_b_middleware import get_current_request
from datetime import date
from ..models import roman_numbers_models, choices
from django.utils import timezone
from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
from merchant_app.views import global_function
from merchant_app.models import budget_models,purchase_order_models,lot_number_models,buyer_info_models,merchant_team_models
from hr_app.models import employee_models
from datetime import timedelta
from django.utils import timezone

f_nd_b_submission_choices = (
    ('','--SELECT--'),
    ('not_submitted', 'Not Submitted'),
    ('submitted', 'Submitted'),
    ('Approved', 'Approved'),
)
manager_approval_status_choices = (
    ('','--SELECT--'),
    ('Approved','Approved'),
    ('submitted', 'Submitted'),
    ('not_submitted', 'Not Submitted'),
    ('back_to_merchant', 'Back To Merchant'),
    ('Approved', 'Approved'),

    
)
f_nd_b_approval_status_choices = (
    ('','--SELECT--'),
    ('submitted', 'Submitted'),
    ('not_submitted', 'Not Submitted'),
    ('back_to_merchant', 'Back To Merchant'),
    ('Approved', 'Approved'),

)
management_status_tuple = (
    ('', '--SELECT--'),
    ('not_submitted', 'Not Submitted'),
    ('rejected', 'Rejected'),
    ('back_to_merchant', 'Back To Merchant'),
    ('Approved', 'Approved'),

)


class EncryptedTextField(models.TextField):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def encrypt(self, value, user_key):
        # if value is None:
            return None
        # iv = os.urandom(16)
        # cipher = Cipher(algorithms.AES(user_key), modes.CBC(iv), backend=default_backend())
        # encryptor = cipher.encryptor()
        # padder = padding.PKCS7(algorithms.AES.block_size).padder()
        # padded_data = padder.update(value.encode('utf-8')) + padder.finalize()
        # encrypted_data = iv + encryptor.update(padded_data) + encryptor.finalize()
        # return base64.b64encode(encrypted_data).decode('utf-8')

    def decrypt(self, value, user_key):
        # if value is None:
            return None
        # encrypted_data = base64.b64decode(value)
        # iv = encrypted_data[:16]
        # cipher = Cipher(algorithms.AES(user_key), modes.CBC(iv), backend=default_backend())
        # decryptor = cipher.decryptor()
        # padded_data = decryptor.update(encrypted_data[16:]) + decryptor.finalize()
        # unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
        # return (unpadder.update(padded_data) + unpadder.finalize()).decode('utf-8')

class F_nd_B_UserHistory(models.Model):
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='%(app_label)s_%(class)s_create_by_user', blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT,related_name='%(app_label)s_%(class)s_updated_by_user',blank=True, null=True)
    created_date=models.DateField(default=datetime.now, blank=True, null=True)
    updated_date = models.DateField(null=True,blank=True,)
    mother_organization=models.ForeignKey(organization_models.Accounts_MotherOrganizations,on_delete=models.PROTECT,related_name='%(app_label)s_%(class)s_mother_organization',blank=True, null=True)
    sister_organization=models.ForeignKey(organization_models.Accounts_SisterOrganizations,on_delete=models.PROTECT,related_name='%(app_label)s_%(class)s_sister_organization',blank=True, null=True)
    branch=models.ForeignKey(organization_models.Accounts_Branches,on_delete=models.PROTECT,related_name='%(app_label)s_%(class)s_branch',blank=True, null=True)
    class Meta:
        abstract = True


class Files(F_nd_B_UserHistory):
    name=models.CharField(max_length=150,unique=True)  
    bank=models.ForeignKey(organization_models.Banks,on_delete=models.PROTECT,related_name='file_bank')
    bank_branch=models.ForeignKey(organization_models.BankBranches,on_delete=models.PROTECT,related_name='file_bank_branch')
    remarks=models.CharField(max_length=350,blank=True, null=True)
    beneficiary_company=models.ForeignKey(beneficiary_companies.F_nb_B_BeneficiaryCompanies,on_delete=models.PROTECT,related_name='f_nd_b_company_file')
    team=models.ForeignKey('F_nb_B_Teams',on_delete=models.PROTECT,related_name='file_team')
    reserve_value=models.FloatField(max_length=350)
    department = models.ForeignKey(organization_models.Accounts_Departments, related_name='department_files', on_delete=models.PROTECT)
    bank_sl_no = models.CharField(max_length=150,null=True, blank=True)
    bank_lien_date = models.DateField(null=True, blank=True) 
    allowed_btb_lc_percent = models.FloatField(default=75)

    is_active=models.BooleanField(default=False,blank=True,null=True)

    
    class Meta:
        ordering = ('-id',)
    def __str__(self):
        return (self.name)
    
    @property
    def value(self):
        value_sum = FilesSalesContracts.objects.filter(file=self).aggregate(Sum('value'))['value__sum'] or 0
        revise_value=FilesSalesContractsRevised.objects.filter(sales_contract__file=self).aggregate(Sum('revised_value'))['revised_value__sum'] or 0
        return value_sum+revise_value

    @property
    def file_display_value(self):
        return self.value-self.reserve_value
    
    def save(self, *args, **kwargs):
        request =  get_current_request()
        if self.pk is None:
            self.create_by_user = request.user
        else:
            self.updated_by_user = request.user

        super(Files, self).save(*args, **kwargs)

    @property
    def replacement_details(self):
        total_replaced = files_models.MDRSalesContracts.objects.filter(
            sales_contract__file=self
        ).aggregate(total=Sum('replaced_value'))['total'] or 0

        return({
            'total_replaced':total_replaced
        })
    
    @property
    def total_budget_info_file(self):
        file_orders = BacklogBudgets.objects.filter(file=self)
        total_budget=0
        for item in file_orders:
            if item is None:
                continue
            
            cm_savings = item.budget.cm_saving if item.budget else 0
            total_budget += item.new_order_summary.get('total_sc_value', 0) + cm_savings
        
        return {
            'total_budget':total_budget,
        }
    @property

    def file_wise_buyer_info(self):
        file_orders = BacklogBudgets.objects.filter(file=self)

        buyers = []

        for item in file_orders:
            buyer_dict = getattr(item, "buyer_display", None)
            if buyer_dict and buyer_dict.get("buyer"):
                buyers.append(str(buyer_dict["buyer"]))

        # Duplicate remove while keeping order
        buyers = list(dict.fromkeys(buyers))

        buyer_list = ", ".join(buyers)

        return {
            "buyer": buyer_list
        }
    @property

    def total_budget_in_file(self):
        file_orders = BacklogBudgets.objects.filter(file=self)
        total_budget=0
        total_cm = 0
        for item in file_orders:
            if item is not None:
                total_budget += item.order_summary['total_sc_value'] 
                total_cm = item.order_summary['total_cm']
            else:
                continue
        
        return {
            'total_budget':total_budget,
            'total_cm':total_cm
        }


class FilesSalesContracts(F_nd_B_UserHistory):
    file = models.OneToOneField(Files, related_name='file_sales_contract', on_delete=models.CASCADE,)
    document=models.FileField(upload_to ='f_nd_b/file_document/')
    sales_contract_number = models.CharField(max_length=150)
    value = models.FloatField()
    sales_contract_date=models.DateField(blank=True,null=True)
    order_type = models.CharField(choices=choices.budget_mode_of_order_choices, max_length=50)
    order_qty = models.IntegerField()

    shipment_date=models.DateField(blank=True,null=True)
    expiry_date=models.DateField(blank=True,null=True)

    def __str__(self):
        return "Contract No {} Value ${}".format(self.sales_contract_number, round(self.revised_value['sc_value'],3))
    @property
    def sales_contract_balance(self):
        total_replaced = files_models.MDRSalesContracts.objects.filter(
            sales_contract=self
        ).aggregate(total=Sum('replaced_value'))['total'] or 0
        return self.total_value- total_replaced
    

   


    



    @property
    def order_no(self):
        order_nos = files_models.MDRSalesContracts.objects.filter(
            budget__file=self.file,sales_contract=self
        ).values_list('budget__order_no', flat=True)
        print("Found order_nos:", order_nos)
        return ", ".join(str(no) for no in order_nos)

    @property
    def total_value(self):
        value = FilesSalesContracts.objects.filter(file=self.file).aggregate(Sum('value'))['value__sum'] or 0
        # revise_value=FilesSalesContractsRevised.objects.filter(sales_contract=self).aggregate(Sum('revised_value'))['revised_value__sum'] or 0
        #revise_value=FilesSalesContractsRevised.objects.filter(sales_contract=self).aaggregate(sum())
        revise_value=FilesSalesContractsRevised.objects.filter(sales_contract=self).aggregate(Sum('revised_value'))['revised_value__sum'] or 0
        # print('value+total_value',value+revise_value,'value',value,'total_value',revise_value)
        # revise_value=0
        return value+revise_value
    @property
    def revised_value(self):
        value_obj = FilesSalesContractsRevised.objects.filter(sales_contract=self)
        total_value=FilesSalesContractsRevised.objects.filter(sales_contract=self).aggregate(Sum('revised_value'))['revised_value__sum'] or 0
        order_qty=FilesSalesContractsRevised.objects.filter(sales_contract=self).aggregate(Sum('revised_qty'))['revised_qty__sum'] or 0
        sc_value=total_value+self.value
        return {
            'value_obj':value_obj,
            'value_obj_list':len(value_obj),
            'total_value':total_value,
            'sc_value':sc_value,
            'total_order_qty': order_qty + self.order_qty
            }
class FilesSalesContractsRevised(F_nd_B_UserHistory):
    sales_contract=models.ForeignKey(FilesSalesContracts,on_delete=models.PROTECT,related_name="revised_sale_con")
    revised_number=models.CharField(max_length=250)
    revised_value=models.FloatField()
    revised_date=models.DateField()
    document = models.FileField(upload_to ='f_nd_b/revised_sales_contract_document/', blank=True, null=True)
    remarks=models.TextField(blank=True,null=True)
    revised_qty = models.FloatField(blank=True, null=True)

    class Meta:
        unique_together=('sales_contract','revised_number')
class FileBudgets(F_nd_B_UserHistory):
    file=models.ForeignKey(Files,on_delete=models.PROTECT,related_name='file_budget')
    budget=models.OneToOneField('merchant_app.BudgetNames',on_delete=models.PROTECT,related_name='file_budget_merchant_app')
    order_no = models.IntegerField()
    sub_order = models.ForeignKey(roman_numbers_models.RomansNumbers, on_delete=models.PROTECT, related_name='file_sub_order_number')
    replacement_date = models.DateField(blank=True, null=True)
    contract_date = models.DateField(blank=True, null=True)
    type=models.CharField(choices=choices.type, max_length=50,default='old_system')
    
    class Meta:
        ordering = ['-file', 'order_no', 'sub_order'] 

    def save(self, *args, **kwargs):
       
        self.sub_order = roman_numbers_models.RomansNumbers.objects.get(id=1)
        self.type = 'old_system'  
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.file}/{self.budget}/Order {self.order_no}'
    

    def delete(self, *args, **kwargs):
        LCOpenedRequests = apps.get_model('f_nd_b_app', 'LCOpenedRequests')
        opened_lcs_files = LCOpenedRequests.objects.filter(file=self.file)
        print('opened_lcs_files',opened_lcs_files)
        for item in opened_lcs_files:
            if item.old_parent_budget.budget == self.budget:
                raise ValidationError("This object cannot be deleted because.it has BTB LC")

        # Proceed with deletion
        super().delete(*args, **kwargs)

    # @property
    # def replaced_contracts(self):
    #    return ReplacedSalesContracts.objects.filter(budget=self)
    
    @property
    def mdr_sales_contracts(self):
        return MDRSalesContracts.objects.filter(budget = self)

# class ReplacedSalesContracts(models.Model):
#     sales_contract = models.ForeignKey(FilesSalesContracts, related_name='replaced_sales_contract', on_delete=models.PROTECT)
#     budget = models.ForeignKey(FileBudgets, related_name='replaced_budget', on_delete=models.CASCADE)
    
    
class MDRSalesContracts(models.Model):
    mdr_sales_contract = models.ForeignKey(sales_contract_models.BuyerSalesContracts, related_name='mdr_sales_contract', on_delete=models.PROTECT)
    budget = models.ForeignKey(FileBudgets, related_name='mdr_file_budgets', on_delete=models.CASCADE)
    replaced_value=models.FloatField(default=0)
    document = models.FileField(upload_to ='f_nd_b/MDRSalesContracts/',blank=True,null=True)
    sales_contract = models.ForeignKey(FilesSalesContracts, related_name='replaced_sales_contract', on_delete=models.PROTECT,)
class ActiveOrderManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)
class ActiveOrderWithOutTracklessManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True,is_trackless=False)
class BacklogBudgets(models.Model):
    file=models.ForeignKey(Files,on_delete=models.PROTECT,related_name='file_budget_backlog')
    order_no=models.IntegerField()
    budget=models.OneToOneField('merchant_app.BudgetNames',on_delete=models.PROTECT,related_name='file_backlog_budget_merchant',blank=True, null=True)
    sub_order = models.ForeignKey(roman_numbers_models.RomansNumbers, on_delete=models.PROTECT, related_name='file_sub_order_number_backlog')
    budget_name=models.CharField(max_length=200)
    total_value=models.FloatField(validators=[MinValueValidator(0.01)])
    fabric_cost=models.FloatField(validators=[MinValueValidator(0.01)],blank=True, null=True)
    acc_cost=models.FloatField(validators=[MinValueValidator(0.01)],blank=True, null=True)
    wash_cost=models.FloatField(validators=[MinValueValidator(0.01)],blank=True, null=True)
    print_cost=models.FloatField(validators=[MinValueValidator(0.01)],blank=True, null=True)
    embroidery_cost=models.FloatField(validators=[MinValueValidator(0.01)],blank=True, null=True)
    test_cost=models.FloatField(validators=[MinValueValidator(0.01)],blank=True, null=True)
    cm_cost=models.FloatField(validators=[MinValueValidator(0.01)],blank=True, null=True)
    commercial_cost=models.FloatField(validators=[MinValueValidator(0.01)],blank=True, null=True)
    other_cost=models.FloatField(validators=[MinValueValidator(0.01)],blank=True, null=True)
    remarks=models.TextField(blank=True, null=True)
    gmt_qty=models.IntegerField(blank=True, null=True)
    buyer = models.ForeignKey(buyer_info_models.Buyers, on_delete=models.PROTECT, related_name='f_n_b_order_buyer', blank=True,null=True)
    agent = models.ForeignKey(buyer_info_models.BuyerAgents,on_delete=models.PROTECT, related_name='f_n_b_order_agent', blank=True,null=True)
    mdr_team = models.ForeignKey(merchant_team_models.MerchantTeams,on_delete=models.PROTECT, related_name='f_n_b_order_mdr_team', blank=True,null=True)
    responsible_merchant = models.ForeignKey(employee_models.Employees,on_delete=models.PROTECT, related_name='f_n_b_order_responsible_mdr', blank=True,null=True,limit_choices_to={'department__id__in': [27,102,176 ]})
    is_active = models.BooleanField(default=True)
    is_trackless = models.BooleanField(default=True)
    all_objects = models.Manager() 
    objects = ActiveOrderManager()
    running_objects = ActiveOrderWithOutTracklessManager()

    class Meta:
        unique_together=('file','order_no','budget','budget_name')
    class Meta:
        ordering = ['-file'] 
    def __str__(self):
        return f'{self.file.name}/{self.budget_name}/Order {self.order_no}'
    
    
    
    # def save(self, *args, **kwargs):
    #     is_new = self.pk is None
    #     super().save(*args, **kwargs)  # Save first
    
    #     if not is_new:
    #         # Handle both cm and gmt_qty in a loop to avoid repetition
    #         for heading, value in {
    #             'cm': self.cm_cost or 0,
    #             'gmt_qty': self.gmt_qty or 0,
    #         }.items():
    #             try:
    #                 extra_info = BudgetExtraInfo.objects.get(order=self, heading=heading)
    #                 extra_info.heading_value = value
    #                 extra_info.save()
    #             except BudgetExtraInfo.DoesNotExist:
    #                 BudgetExtraInfo.objects.create(order=self, heading=heading, heading_value=value)

    def save(self, *args, **kwargs):
        is_new = self.pk is None

        # 🔒 Budget lock logic (UPDATE হলে)
        if not is_new:
            old = BacklogBudgets.all_objects.get(pk=self.pk)
            if old.budget:
                self.budget = old.budget

        # First save main object
        super().save(*args, **kwargs)

        # 🔁 Update / Create BudgetExtraInfo (only on update)
        if not is_new:
            # Handle both cm and gmt_qty in a loop to avoid repetition
            for heading, value in {
                'cm': self.cm_cost or 0,
                'gmt_qty': self.gmt_qty or 0,
            }.items():
                try:
                    extra_info = BudgetExtraInfo.objects.get(order=self, heading=heading)
                    extra_info.heading_value = value
                    extra_info.save()
                except BudgetExtraInfo.DoesNotExist:
                    BudgetExtraInfo.objects.create(order=self, heading=heading, heading_value=value)

    @property
    def com_employee(self):
        BudgetAlignCommercialUser = apps.get_model('commercial_app', 'BudgetAlignCommercialUser')
        obj = BudgetAlignCommercialUser.objects.filter(budget=self)
        return ", ".join(str(temp.commercial_employee.name_en) for temp in obj)
    @property
    def new_order_summary(self):
        total_costing_obj=BacklogBudgetCosting.objects.filter(order_no=self)
        total_costing=0

        for costing in total_costing_obj:

            if costing.budget:
                total_costing+=costing.costing_value
            else:
                total_costing+=0

        total_extra_value = BudgetExtraInfo.objects.filter(order=self).exclude(heading='gmt_qty').aggregate(Sum('heading_value'))['heading_value__sum'] or 0
        # print('total_extra_value ',total_extra_value )
        grand_total_extra_value=total_costing+total_extra_value
        return{
            'total_sc_value':grand_total_extra_value,
        }
    @property
    def order_summary(self):
        if self.budget:

            final_budget_summary=global_function.style_wise_final_budget_and_quoted_costing_summary(self.budget.id)
            style_wise_summary = final_budget_summary['style_wise_summary_list']
            report_aggregate_data=global_function.final_budget_report_aggregate_data(self.budget.id,style_wise_summary)

            total_cm = report_aggregate_data['grand_total_cm_cost']

            materials = global_function.consolidated_budgeted_materials(self.budget)
            grand_total_accessory_cost=materials['grand_total_accessory_cost']
            total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
            total_wash_cost=materials['total_wash_cost']
            total_print_cost=materials['total_print_cost'] 
            total_embroidery_cost=materials['total_embroidery_cost'] 
            total_execution_value=grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']+report_aggregate_data['total_curier_test_cost']

            return{

                'total_sc_value':total_execution_value,
                'total_material_cost':grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_print_cost+total_embroidery_cost+report_aggregate_data['total_curier_test_cost'],

                'total_commercial_other_cost':report_aggregate_data['total_cm_with_commercial']+report_aggregate_data['total_profit_margin_cost']+report_aggregate_data['buying_commission']+report_aggregate_data['total_other_cost']-total_cm,

                'total_cm':total_cm
     
            }
        else:
            return{
                'total_sc_value':0,
                'total_material_cost':0,
                'total_commercial_other_cost':0,
                'total_cm':0                
            }
    @property
    def order_shipment_date(self):
        try:
            budget_pos = budget_models.BudgetPOS.objects.filter(budget_name__id = self.budget.id,).values_list('purchase_order',flat=True)
                
            SHIP_DATE_START=lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(budget_pos)).aggregate(min_shipment_date=Min('shipment_date'))['min_shipment_date']
            SHIP_DATE_LAST = lot_number_models.LotNumbers.objects.filter(purchase_number__id__in=list(budget_pos)).aggregate(Max('shipment_date'))['shipment_date__max']

            return(
                {
                    'ship_start_date': SHIP_DATE_START,
                    'ship_end_date': SHIP_DATE_LAST,
                    'date_present':True
                } )
        except:
            return(
                {
                    'ship_start_date': 'No Shipping Date Given from Finance',
                    'ship_end_date': 'No Shipping Date Given from Finance',
                    'date_present':False
                } )
    @property
    def buyer_display(self):
        if self.budget:
            if self.budget.buyer_name_old:
                return {
                    'buyer': self.budget.buyer_name_old,
                    'buyer_old':True,
                    'agent':self.budget.agent
                }
            else:
                return {
                    'buyer': self.budget.buyer_name,
                    'buyer_old':False,
                    'agent':self.budget.agent

                }
        else:
            return {
                    'buyer': self.buyer,
                    'buyer_old':False,
                    'agent':self.agent

                }
        
    @property
    def mdr_display(self):
        if self.budget:
           
                return {
                    'team': self.budget.team,
                    'mdr':self.budget.created_by_employee,
                    
                }
        else:
                return {
                    'team': self.mdr_team,
                    'mdr':self.responsible_merchant,
                   

                }
        
    @property
    def style_wise_avg_unit_price(self):
        if self.budget:
            styles_avg_unit_price = global_function.style_wise_final_budget_and_quoted_costing_summary(self.budget.id)['style_wise_summary_list']
            return styles_avg_unit_price
        else:
            return False
            


        
    @property
    def lot_wise_shipment_details(self):
        if self.budget:
          
            avg_unit_price = self.style_wise_avg_unit_price

            pos = budget_models.BudgetPOS.objects.filter(budget_name=self.budget)
            lot_details_list = []
            for po in pos:
                lot_numbers = lot_number_models.LotNumbers.objects.filter(purchase_number=po.purchase_order)
                style = po.purchase_order.style
               
                for price in avg_unit_price:
                    if price['style']==style:
                        unit_price = price['revised_ttl_value']['unit']

                temp = {
                    'lot_numbers':lot_numbers,
                    'style':style,
                    'unit_price':unit_price,
                    'lot_len':len(lot_numbers)
                }
                lot_details_list.append(temp)
            return lot_details_list
        else:
            return False
        
    

                
                
                
                




    
class BacklogPI(models.Model):
    parent_file = models.ForeignKey(Files, on_delete=models.PROTECT, related_name='files_backlog_pi')
    parent_order = models.ForeignKey(BacklogBudgets, on_delete=models.PROTECT, related_name='backlog_pi_parent_order',)
    budget=models.ForeignKey('merchant_app.BudgetNames',on_delete=models.PROTECT,related_name='file_budget_merchant_app_pi',blank=True, null=True)
    supplier = models.ForeignKey(supplier_models.Suppliers, on_delete=models.PROTECT, related_name='backlog_pi_supplier')
    original_supplier = models.ForeignKey(supplier_models.Suppliers, on_delete=models.PROTECT, related_name='backlog_pi_original_supplier',blank=True, null=True)
    old_backlog_budget_costing = models.ForeignKey("BacklogBudgetCosting", on_delete=models.PROTECT, related_name='backlog_pi_budget_costing',blank=True, null=True)
    btb_lc = models.CharField(max_length=200,blank=True, null=True)
    pi_no = models.CharField(max_length=200, unique=True)
    old_pi_value = models.FloatField(blank=True, null=True)
    tenor = models.ForeignKey(terms_condition_models.PaymentTerms, on_delete=models.CASCADE, related_name='tenor_backlog_pi',blank=True, null=True)
    payment_type = models.CharField(max_length=250, choices=payment_type, default='btb')
    material_type = models.CharField(max_length=250, choices=material_type_choices)
    remarks=models.TextField(blank=True, null=True)
    pi_rcv_date = models.DateField(default=timezone.now)
    f_nd_b_submission = models.CharField(choices=f_nd_b_submission_choices, default='not_submitted', max_length=150)
    is_uploaded = models.BooleanField(blank=True, null=True)
    manager_approval_status=models.CharField(choices=manager_approval_status_choices, default='not_submitted', max_length=150)
    file=models.ForeignKey(Files,on_delete=models.PROTECT,related_name='file_budget_backlogpi',blank=True,null=True) #finance file
    order_no = models.ForeignKey(files_models.BacklogBudgets, on_delete=models.PROTECT, related_name='request_finance_file_back_log_pi',blank=True,null=True) #finance order
    f_nd_b_comment=models.TextField(blank=True, null=True)
    mdr_rejection_comment = models.TextField(blank=True, null=True)
    f_nd_b_approval_status=models.CharField(choices=f_nd_b_approval_status_choices, default='not_submitted', max_length=150)
    management_status=models.CharField(choices=management_status_tuple, default='not_submitted', max_length=150)
    mdr_user=models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='mdr_user_create_by_user', blank=True, null=True)
    mdr_approval_user=models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='mdr_approval_user_create_by_user', blank=True, null=True)
    f_nd_b_user=models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='f_nd_b_user_create_by_user', blank=True, null=True)
    management_user=models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='management_user_create_by_user', blank=True, null=True)
    manager_comment = models.TextField(blank=True, null=True)
    management_comment = models.TextField(blank=True, null=True)
    f_nd_b_remarks = models.TextField(blank=True, null=True)
    management_remarks = models.TextField(blank=True, null=True)
    manager_approval_time=models.DateTimeField(blank=True, null=True)
    f_nd_b_approval_time=models.DateTimeField(blank=True, null=True)
    management_approval_time=models.DateTimeField(blank=True, null=True)
    pi_date=models.DateField(blank=True, null=True)
    pcd_date=models.DateField(blank=True, null=True)
    tentative_lc_date = models.DateField(blank=True, null=True)

    class Meta:
        ordering = ['-id']
        unique_together=('parent_file','btb_lc','pi_no')

    def save(self, *args, **kwargs):
        request =  get_current_request()
        if self.pk is None:
            self.mdr_user = request.user
    
        if self.manager_approval_status == 'Approved':
            self.manager_approval_time = timezone.now() + timedelta(hours=6)
            self.f_nd_b_submission = 'submitted'
            self.mdr_approval_user=request.user
        else:
            self.f_nd_b_submission = 'not_submitted'
        if self.management_status:
            if self.management_status == "approved":
                self.management_approval_time = timezone.now() + timedelta(hours=6)
            self.management_user=request.user
        if self.f_nd_b_approval_status == 'Approved':
            self.f_nd_b_approval_time = timezone.now() + timedelta(hours=6)
        if self.f_nd_b_submission == 'Approved':
            self.f_nd_b_submission = 'submitted'
        super().save(*args, **kwargs)
    @property
    def pi_value(self):
        return BacklogPIBreakdown.objects.filter(pi=self).aggregate(total=Sum('pi_value'))['total'] or 0
    
    @property
    def btb_lc_no_obj(self):
        LCOpenedRequests = apps.get_model('f_nd_b_app', 'LCOpenedRequests')
        try:
            lc_request = LCOpenedRequests.objects.get(old_request=self)
            return lc_request
        except ObjectDoesNotExist:
            return 'N/A'
        except MultipleObjectsReturned:
            return 'Multiple Records'
    @property
    def btb_lc_no(self):
        LCOpenedRequests = apps.get_model('f_nd_b_app', 'LCOpenedRequests')
        try:
            lc_request = LCOpenedRequests.objects.get(old_request=self)
            return lc_request.btb_lc.lc_no if lc_request.btb_lc.lc_no else 'Applied'
        except ObjectDoesNotExist:
            return 'N/A'
        except MultipleObjectsReturned:
            return 'Multiple Records'
    @property
    def btb_lc_no_tenor(self):
        LCOpenedRequests = apps.get_model('f_nd_b_app', 'LCOpenedRequests')
        try:
            lc_request = LCOpenedRequests.objects.get(old_request=self)
            return lc_request.btb_lc.tenor if lc_request.btb_lc.tenor else 'Applied'
        except ObjectDoesNotExist:
            return 'N/A'
        except MultipleObjectsReturned:
            return 'Multiple Records'
    @property
    def cash_payment_status(self):
        CashPaymentPI = apps.get_model('f_nd_b_app', 'CashPaymentPI')
        try:
            CashPaymentPI = CashPaymentPI.objects.get(pi=self)
            return CashPaymentPI 
        except ObjectDoesNotExist:
            return 'Payment Pending'
        except MultipleObjectsReturned:
            return 'Multiple Records'
    @property
    def old_pi_btb_lc(self):
        if self.is_uploaded == True:
            LCOpenedRequests = apps.get_model('f_nd_b_app', 'LCOpenedRequests')
            try:
                lc_request = LCOpenedRequests.objects.get(old_request=self)
                return lc_request if lc_request.btb_lc.lc_no else 'Applied'
            except ObjectDoesNotExist:
                return 'N/A'
            except MultipleObjectsReturned:
                return 'Multiple Records'
    @property
    def btb_amendement_docs(self):
        LCOpenedRequests = apps.get_model('f_nd_b_app', 'LCOpenedRequests')
        try:
            lc_request = LCOpenedRequests.objects.get(old_request=self)
            if lc_request.btb_ammendment and lc_request.btb_ammendment.amendment_document:
                return lc_request.btb_ammendment.amendment_document
            elif lc_request.btb_lc and lc_request.btb_lc.btb_document:
                return lc_request.btb_lc.btb_document
            else:
                return "No LC/Amend Copy uploaded"
        except Exception as e:
            return f'LC Not opened'
        
        
    @property
    def backlog_budget_costing(self):
        breakdowns = BacklogPIBreakdown.objects.filter(pi=self)
        
        descriptions = []
        total_costing_value = 0

        for b in breakdowns:
            descriptions.append(b.backlog_budget_costing.good_description)
            total_costing_value += b.backlog_budget_costing.costing_value or 0

        return {
            'good_description': ', '.join(descriptions),
            'costing_value': total_costing_value
        }
    
    
    @property
    def financed_from_others_remarks(self):
        if self.order_no is not None:
            if self.parent_order==self.order_no:
                return ''
            elif self.parent_order != self.order_no and self.parent_file !=self.file:
                return "Open From {} Order-{}".format(self.file,self.order_no.order_no)
            elif self.parent_order != self.order_no and self.parent_file ==self.file:
                return "Open From Order-{}".format(self.order_no.order_no)
            else:
                return "Ally Confused"
        else:
            return "Financial Dcn Pending"



    def __str__(self):
        return ('PI Number : {} BTB LC : {} PI Value : ${} '.format(self.pi_no,self.btb_lc_no,self.pi_value))
    
    # @property
    # def back_btb_lc(self):
    #     LCOpenedRequests = apps.get_model('f_nd_b_app', 'LCOpenedRequests')
    #     return LCOpenedRequests.objects.filter(old_request=self)
    # @property
    # def back_btb_lc(self):
    #     return back_to_back_models.LCOpenedRequests.objects.filter(old_request=self)

class BacklogPIDocument(models.Model):
    backlog_pi = models.ForeignKey('BacklogPI', on_delete=models.CASCADE, related_name='documents')
    document = models.FileField(upload_to ='f_nd_b/pi_document/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

class BacklogPIBreakdown(models.Model):
    pi = models.ForeignKey(BacklogPI,on_delete=models.CASCADE, related_name='backlog_pi_breakdown')
    backlog_budget_costing = models.ForeignKey("BacklogBudgetCosting", on_delete=models.PROTECT, related_name='backlog_pi_budget_costing_breakdown')
    pi_value = models.FloatField()
    qty = models.FloatField(blank=True, null=True)
    hs_code = models.CharField(max_length=300,null=True, blank=True)
    @property
    def balance(self):
        BTBPaymentBreakdown = apps.get_model('merchant_app', 'BTBPaymentBreakdown')
        return self.pi_value - (BTBPaymentBreakdown.objects.filter(pi_breakdown=self).aggregate(total=Sum('consignment_value'))['total'] or 0)
    
    # @property
    # def consignment_value(self):
    #     BTBPaymentBreakdown = apps.get_model('merchant_app', 'BTBPaymentBreakdown')
    #     return BTBPaymentBreakdown.objects.filter(pi_breakdown=self)
    # @property
    # def pi_status(self):
    #     if self.pi.management_status == "Approved" and self.backlog_budget_costing.order_no !=self.pi.order_no and self.backlog_budget_costing.parent_file==self.pi.parent_file :
    #         return  'Open From Order - {}'.format(self.pi.order_no.order_no)
    #     elif self.pi.management_status == "Approved" and self.backlog_budget_costing.order_no !=self.pi.order_no and self.backlog_budget_costing.parent_file !=self.pi.parent_file:
    #         return 'Open From  : {} Order : {}'.format(self.pi.order_no.order_no,self.backlog_budget_costing.parent_file)
    #     else:
    #         return " "
    class Meta:
        unique_together = ('pi','backlog_budget_costing')

    def __str__(self):
        return f"{self.pi.supplier} /{self.pi} /{self.backlog_budget_costing}"
    
class BacklogPO(models.Model):
    pi=models.ForeignKey(BacklogPI,on_delete=models.PROTECT, related_name='backlog_po_breakdown',blank=True, null=True)
    budgeted_po = models.ForeignKey('merchant_app.BudgetPOS', related_name = 'budgeted_purchase_order_files_pi', on_delete=models.CASCADE,blank=True, null=True)
    gmt_qty=models.IntegerField(blank=True, null=True)

    class Meta:
        unique_together = ('pi', 'budgeted_po')

    def __str__(self):
        return f"{self.gmt_qty}"

class BacklogBudgetCosting(models.Model):
    parent_file = models.ForeignKey(Files, on_delete=models.PROTECT, related_name='backlogBudgetCosting_parent_file')
    order_no = models.ForeignKey(BacklogBudgets, on_delete=models.PROTECT, related_name='backlogBudgetCosting_order_no')
    budget = models.ForeignKey('merchant_app.BudgetNames',on_delete=models.PROTECT,related_name='file_budget_merchant_app_pi_item',blank=True, null=True)
    supplier = models.ForeignKey(supplier_models.Suppliers, on_delete=models.PROTECT, related_name="backlogBudgetCosting_supplier",blank=True, null=True)
    good_description = models.CharField(max_length=800)
    cost_per_unit = models.FloatField()
    booking_quantity = models.FloatField(default=1)
    fabric_unit = models.ForeignKey(fabric_unit_models.FabricUnits, related_name='fabric_unit', on_delete=models.PROTECT,blank=True,null=True)
    accessory_unit = models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='consolidated_budget_unit_pi', on_delete=models.PROTECT,blank=True,null=True)
    material_type = models.CharField(max_length=250, choices=material_type_choices)
    remarks = models.CharField(max_length=250, blank=True, null=True)
    item=models.IntegerField(blank=True, null=True)
    original_material_type = models.CharField(max_length=250, choices=material_type_choices,blank=True, null=True)
    @property
    def costing_value(self): 
        return self.cost_per_unit*self.booking_quantity
    
    @property
    def converted_unit(self):
        if self.fabric_unit:
            return self.fabric_unit
        else:
            return self.accessory_unit
    
    @property
    def balance(self):
        pi_value = files_models.BacklogPIBreakdown.objects.filter(backlog_budget_costing=self).aggregate(total=Sum('pi_value'))['total'] or 0
        return (self.cost_per_unit*self.booking_quantity) - pi_value
    # class Meta:
    #     ordering = ['-id']

    def __str__(self):
        return f"{self.good_description}/{round(self.costing_value,3)}"
    
    @property
    def unit(self):
        if self.fabric_unit is not None:
            print("self.fabric_unit",self.fabric_unit)
            return self.fabric_unit
        
        elif self.accessory_unit is not None:
            print("self.accessory_unit",self.accessory_unit)

            return self.accessory_unit
        else:
            return 'pcss'
budget_extra_info_heading_choices = (
    ('cm','CM'),
    ('profit_margin','Profit Margin'),
    ('gmt_qty','GMT QTY')
)        
class BudgetExtraInfo(models.Model):
    order = models.ForeignKey(BacklogBudgets, related_name='budget_extra_info_order', on_delete=models.CASCADE)
    heading = models.CharField(choices=budget_extra_info_heading_choices, max_length=50)
    heading_value = models.FloatField()

    class Meta:
        unique_together= ('order','heading')


from django.utils import timezone

now = timezone.localtime()

class FilePerformance(models.Model):
    bank_sl_no = models.CharField(max_length=50)
    file_no = models.ForeignKey(files_models.Files,related_name="file_performance",on_delete=models.PROTECT,blank=True,null=True)
    first_date_of_lien = models.DateField(null=True, blank=True)
    buyer_name = models.CharField(max_length=255,null=True, blank=True)

    # CONTRACT / LC VALUE
    fob_value = models.FloatField(null=True, blank=True)
    actual_value = models.FloatField(null=True, blank=True)
    commission_interest = models.FloatField(null=True, blank=True)
    net_fob = models.FloatField(null=True, blank=True)

    declared_to_bank_percent = models.FloatField(null=True, blank=True)
    declared_to_bank_value = models.FloatField(null=True, blank=True)

    as_per_costing_percent = models.FloatField(null=True, blank=True)
    as_per_costing_value = models.FloatField(null=True, blank=True)

    balance_value = models.FloatField(null=True, blank=True)

    # STATUS OF BTB LC
    btb_opened_percent = models.FloatField(null=True, blank=True)
    btb_opened_value = models.FloatField(null=True, blank=True)

    btb_payment_value = models.FloatField(null=True, blank=True)
    btb_due_value = models.FloatField(null=True, blank=True)

    # EXPORT
    already_exported = models.FloatField(null=True, blank=True)
    to_be_exported = models.FloatField(null=True, blank=True)
    total_export = models.FloatField(null=True, blank=True)

    # REALIZATION
    realised = models.FloatField(null=True, blank=True)
    unrealised = models.FloatField(null=True, blank=True)

    # BTB
    btb_opened = models.FloatField(null=True, blank=True)
    btb_to_be_opened = models.FloatField(null=True, blank=True)
    extra_btb_opened = models.FloatField(null=True, blank=True)
    total_btb = models.FloatField(null=True, blank=True)

    # LIABILITY
    ecc_against_bills_nego = models.FloatField(null=True, blank=True)
    ecc_against_salary = models.FloatField(null=True, blank=True)
    ecc_total = models.FloatField(null=True, blank=True)
    special_ecc = models.FloatField(null=True, blank=True)
    revolving_ecc = models.FloatField(null=True, blank=True)
    ecc_adjustment = models.FloatField(null=True, blank=True)
    ecc_others = models.FloatField(null=True, blank=True)
    ecc_force_loan = models.FloatField(null=True, blank=True)
    fund_from_realisation = models.FloatField(null=True, blank=True)
    pcc_against_salary = models.FloatField(null=True, blank=True)
    commission = models.FloatField(null=True, blank=True)
    percentage_of_y = models.FloatField(null=True, blank=True)
    other_charges = models.FloatField(null=True, blank=True)

    total_liability = models.FloatField(null=True, blank=True)

    # FINAL RESULT
    balance_assets_liability = models.FloatField(null=True, blank=True)
    liability_assets_percentage = models.FloatField(null=True, blank=True)

    short_or_excess_shipment = models.FloatField(null=True, blank=True)

    status = models.CharField(max_length=100, null=True, blank=True)
    last_updated_time = models.DateTimeField(null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def save(self, *args, **kwargs):
        # ✅ Dhaka local time set
        self.last_updated_time = timezone.now() + timedelta(hours=6)
        super().save(*args, **kwargs)
    def __str__(self):
        return f"{self.file_no} - {self.buyer_name}"

