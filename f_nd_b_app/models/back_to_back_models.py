from django.db import models
from hr_app.models import department_models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from accounts_app.models import f_nd_b_user_models,organization_models
from datetime import datetime 
from merchant_app.models import budget_models
from f_nd_b_app.models import files_models
from . import choices
from merchant_app.models import lot_number_models,purchase_order_models,style_models,fabric_models,supplier_models,terms_condition_models,procurement_models,fabric_unit_models, registered_department_models, btb_opening_request_models,pi_upload_models
from django.db.models import Sum
from odell_hrm_project import global_choices
from django.utils import timezone
from django.apps import apps
lc_type_choices=(
    ('','--SELECT--'),
    ('foreign','Foreign'),
    ('local','Local'),
    ('AEPZ','AEPZ'),
    ('DEPZ','DEPZ'),
    ('office','Office'),
)

management_status_tuple = (
    ('', '--SELECT--'),
    ('not_submitted', 'Not Submitted'),
    ('Approved', 'Approved'),

)
class BTBLCs(files_models.F_nd_B_UserHistory):
    # budget = models.ForeignKey(budget_models.BudgetNames, on_delete=models.CASCADE, related_name='btb_lc_budget', blank=True, null=True)
    supplier = models.ForeignKey(supplier_models.Suppliers, on_delete=models.CASCADE, related_name='btb_lcs_supplier', blank=True, null=True)
    original_supplier = models.ForeignKey(supplier_models.Suppliers, on_delete=models.CASCADE, related_name='btb_lcs_original_supplier', blank=True, null=True)
    btb_document = models.FileField(upload_to='btb_documents/',blank=True,null=True,help_text="Upload document")
    lc_no = models.CharField(max_length=150, unique=True,blank=True, null=True)
    # value = models.FloatField()
    opening_date = models.DateField(blank=True, null=True)
    tenor = models.ForeignKey(terms_condition_models.PaymentTerms, on_delete=models.CASCADE, related_name='btb_lcs_tenor')
    finance_file = models.ForeignKey(files_models.Files, on_delete=models.CASCADE, related_name='btb_lcs_finance_file',blank=True, null=True)
    parent_file = models.ForeignKey(files_models.Files, on_delete=models.CASCADE, related_name='btb_lcs_parent_file')
    file_sales_contract = models.ForeignKey(files_models.FilesSalesContracts, on_delete=models.PROTECT, related_name='file_sales_contract_btblcs', blank=True, null=True)
    product_delivery_date = models.DateField(blank=True, null=True)
    transfer_history = models.BooleanField(blank=True, null=True)
    remarks = models.CharField(max_length=250, blank=True, null=True)
    lc_type = models.CharField(max_length=150,choices=lc_type_choices)
    goods_type=models.CharField(max_length=250,choices=choices.goods_type)

    class Meta:
        ordering = ('-id',)

    def save(self, *args, **kwargs):

        self.finance_file = self.parent_file
        super().save(*args, **kwargs)

    @property
    def is_applied_amendment_present(self):
        if BTBLCAmendments.objects.filter(date=None,btb_lc=self).exists():
            return True
        else:
            return False
    @property
    def last_lc_date(self):
        lc_obj = BTBLCAmendments.objects.filter(btb_lc=self).order_by('date').last()
        return lc_obj.date if lc_obj and lc_obj.date else self.opening_date


    @property
    def value(self):
        total_value = LCOpenedRequests.objects.filter(btb_lc=self,btb_ammendment=None).aggregate(Sum('value'))['value__sum']
        total_amendments = BTBLCAmendments.objects.filter(btb_lc=self)
        total_amendments_value = 0
        for amendments in total_amendments:
            total_amendments_value += amendments.value if amendments.value is not None else 0

        return total_value + total_amendments_value if total_value is not None else 0
    @property
    def value_without_amendments(self):
        total_value = LCOpenedRequests.objects.filter(btb_lc=self, btb_ammendment=None).aggregate(Sum('value'))['value__sum']
        return total_value if total_value is not None else 0
    
    @property
    def transfer_status(self):
        status="N/A"
       
        return status
   
    @property
    def btb_balance(self):
        amendments = BTBLCAmendments.objects.filter(btb_lc=self)
        total_amendments = BTBLCAmendments.objects.filter(btb_lc=self).aggregate(Sum('value'))['value__sum'] or 0
        
        total_lc_value = self.value+total_amendments
        
        total_costing_value=0
        old_paid_amount = BTBPayments.objects.filter(btb_lc=self).first()
        # print('old_paid_amount',old_paid_amount)
     
            # print('payment_request',item.payment_request,'item.old_payment_pi',item.old_payment_pi)
        if old_paid_amount:
            if old_paid_amount.payment_request:
                total_costing_value+=old_paid_amount.payment_request.opening_request.pi_value
            elif old_paid_amount.old_payment_pi:
                total_costing_value+=old_paid_amount.old_payment_pi.costing_value if old_paid_amount.old_payment_pi.costing_value is not None else 0
        balance = total_costing_value-total_lc_value
        # print('total_lc_value',total_lc_value,'total_costing_value',total_costing_value)
        return balance
    @property
    def lc_value(self):
        amendments = BTBLCAmendments.objects.filter(btb_lc=self)
        total_amendments = BTBLCAmendments.objects.filter(btb_lc=self)
        total_amendments_value = 0
        for amendments in total_amendments:
            total_amendments_value += amendments.value if amendments.value is not None else 0

        
        total_lc_value = self.value

        BTBSettlementPI= apps.get_model('f_nd_b_app', 'BTBSettlementPI')
        paid_amount = BTBSettlementPI.objects.filter(btb_setelment__btb_payment_request__btb_lc=self).aggregate(Sum('payment_value'))['payment_value__sum'] or 0

        balance = total_lc_value-paid_amount
        return{
            'amendments': amendments,
            'total_amendments':total_amendments_value,
            'total_lc_value':total_lc_value,
            'balance': balance,
            'paid_amount': paid_amount
        }
    
    # @property
    # def total_lc_value(self):
        

    


    def __str__(self):
        return str(self.lc_no)
    
    @property
    def amendments(self):
        amendments = BTBLCAmendments.objects.filter(btb_lc=self)
        return amendments 

  
    
    
    


class BTBLCAmendments(models.Model):
    btb_lc = models.ForeignKey(BTBLCs, on_delete=models.CASCADE, related_name='btblcAmendments_btblc')
    # value = models.FloatField()
    date = models.DateField(blank=True, null=True)
    remarks = models.CharField(max_length=200, null=True, blank=True)
    amendment_document = models.FileField(upload_to='amendment_documents/', blank=True, null=True)
    bank_apply_date = models.DateField()

    class Meta:
        ordering = ['-btb_lc']
        
    @property
    def value(self):
        total_value = LCOpenedRequests.objects.filter(btb_ammendment=self, btb_lc=self.btb_lc).aggregate(total=Sum('value'))['total']
        return total_value

    def __str__(self):
        return 'LC : {} Amend. Value ${}'.format(self.btb_lc,self.value)
    
    def pi_request(self):
        return LCOpenedRequests.objects.get(btb_ammendment = self).request
    @property
    def pi(self):
        pi_obj=LCOpenedRequests.objects.get(btb_ammendment = self).old_request
        return pi_obj
   
         

class LCOpenedRequests(models.Model):
    file = models.ForeignKey(files_models.Files, on_delete=models.CASCADE, related_name='btb_lc_file') #parent file
    request = models.OneToOneField(btb_opening_request_models.BtbOpeningRequests, on_delete=models.CASCADE, related_name='Lcs_opening_request',blank=True,null=True)
    old_request=models.OneToOneField(files_models.BacklogPI,on_delete=models.PROTECT, related_name='btb_lc_file_old_pi',blank=True, null=True)
    btb_lc = models.ForeignKey(BTBLCs, on_delete=models.CASCADE, related_name='lcOpenedRequest_btb_lc', blank=True, null=True)
    btb_ammendment = models.ForeignKey(BTBLCAmendments, on_delete=models.CASCADE, related_name='lcOpenedRequest_btb_ammendment', blank=True, null=True)
    is_ammendment = models.BooleanField(default=False)
    new_parent_budget = models.ForeignKey(files_models.FileBudgets, on_delete=models.PROTECT, related_name='request_parent_file',blank=True,null=True)
    old_parent_budget = models.ForeignKey(files_models.BacklogBudgets, on_delete=models.PROTECT, related_name='request_parent_file_back_log',blank=True,null=True) #actual parent budget
    new_finance_budget = models.ForeignKey(files_models.FileBudgets, on_delete=models.PROTECT, related_name='request_finance_file',blank=True,null=True)
    old_finance_budget = models.ForeignKey(files_models.BacklogBudgets, on_delete=models.PROTECT, related_name='request_finance_file_back_log',blank=True,null=True) #actual financed budget
    value = models.FloatField(blank=True, null=True)
    @property
    def total_value(self):
        return LCOpenedRequests.objects.filter(btb_lc=self.btb_lc,file=self.btb_lc.parent_file).aggregate(total=Sum('value'))['total'] or 0
    @property
    def pi_transfer_status(self):
        status="N/A"
        obj=LCOpenedRequests.objects.get(id=self.id)
        # print('obj.old_parent_budget.file == self.parent_file',obj.old_parent_budget.file, self.parent_file)
        if obj.old_parent_budget != obj.old_finance_budget:
            if obj.old_parent_budget.file == self.parent_file:
                if obj.old_finance_budget is not None:
                    status= 'Open From Order - {}'.format(obj.old_finance_budget.order_no)
                else:
                    status= 'Open From Order - {}'.format('A')
            else:
                status= 'Open From  : {} Order : {}'.format(obj.old_finance_budget.file,obj.old_finance_budget.order_no)
        else:
            status="N/A"
        return status
    @property
    def btb_balance_status(self):
        if self.request is not None:
            return self.request.pi_value-self.btb_lc.value
        else:
            return self.old_request.costing_value-self.btb_lc.value
    @property
    def request_pi(self):
        if self.request is not None:
            return{
                'request':self.request,
                'type':"New"
            }
        else:
            return{
                'request':self.old_request,
                'type':"Old"
            }
    @property
    def parent_budget(self):
        if self.new_parent_budget is not None:
            return{
                'request':self.new_parent_budget,
                'type':"New"
            }
        else:
            return{
                'request':self.old_parent_budget,
                'type':"Old"
            }
    @property
    def finance_budget(self):
        if self.new_finance_budget is not None:
            return{
                'request':self.new_finance_budget,
                'type':"New"
            }
        else:
            return{
                'request':self.old_finance_budget,
                'type':"Old"
            }

    @property
    def parent_file(self):
        # pi = self.request.pi
        
        # supplier_budget = pi_upload_models.SupplierBudget.objects.filter(pi=pi).first()
        # if not supplier_budget:
        #     return None  # Handle case where no matching SupplierBudget is found

        #     # Safely retrieve the related budget
        # budget = supplier_budget.budget

        #     # Get the first FileBudgets object
        # file_budget = files_models.FileBudgets.objects.filter(budget=budget).first()
        # if not file_budget:
        #     return None  # Handle case where no matching FileBudgets is found

        #     # Return the file
        # return file_budget.file
        return self.btb_lc.parent_file
    
    # @property
    # def budget(self):
    #     budget = pi_upload_models.SupplierBudget.objects.get(pi=self.request.pi).budget
        
    #     return budget

    def save(self, *args, **kwargs):
        if self.btb_ammendment is not None:
            self.is_ammendment = True

        self.file = self.parent_file
        if self.request is not None:
            self.new_parent_budget = self.request.order_number
        if self.old_request is not None:
            self.old_parent_budget = self.old_request.parent_order
        super().save(*args, **kwargs)
    def __str__(self):
        return str(self.btb_lc)

class BTBPayments(models.Model):
    btb_lc = models.ForeignKey(BTBLCs, related_name='lc_payments', on_delete=models.PROTECT)
    payment_request = models.ForeignKey(btb_opening_request_models.BtbPaymentRequests, related_name='btb_payment_req', on_delete=models.PROTECT, blank=True, null=True)
    old_payment_pi=models.ForeignKey(files_models.BacklogPI,on_delete=models.PROTECT, related_name='old_payment_backlog_pi',blank=True, null=True)
    acceptance_date = models.DateField(blank=True, null=True)
    acceptance_value = models.FloatField(blank=True, null=True)
    maturity_date = models.DateField(blank=True, null=True)
    maturity_value = models.FloatField(blank=True, null=True)
    payment_value = models.FloatField(blank=True, null=True)
    bl_date = models.DateField(blank=True, null=True)
    good_rcv_date = models.DateField(blank=True, null=True)
    doc_rcv_date = models.DateField(blank=True, null=True)
    due_date = models.DateField(blank=True, null=True)
    payment_date = models.DateField(blank=True, null=True)
    remarks = models.CharField(max_length=150, blank=True, null=True)
    rcv_con_qty = models.CharField(max_length=150, blank=True, null=True) 
    rcv_con_value = models.FloatField(blank=True, null=True) 
    is_payment_done=models.BooleanField(default=False)
    expected_doc_release_date = models.DateField(blank=True, null=True)
    is_fnb_created = models.BooleanField(blank=True, null=True)
    management_approval=models.CharField(choices=management_status_tuple, default='not_submitted', max_length=150,blank=True, null=True)
    is_sod=models.BooleanField(default=False,blank=True, null=True)
    maturity_copy= models.FileField(upload_to='BTBPayment/maturity_copy/', blank=True, null=True)
    class Meta:
        unique_together = (
            'btb_lc',
            'payment_request',
            'old_payment_pi',
            'acceptance_date',
            'acceptance_value',
            'maturity_date',
            'maturity_value',
            'payment_value',
            'bl_date',
            'good_rcv_date',
            'doc_rcv_date',
            'due_date',
            'payment_date',
            'remarks',
            'rcv_con_qty',
            'rcv_con_value',
        )
    # is_payment_complete = models.BooleanField(default=False)
    @property
    def payment_status(self):
        settlements = self.btb_setelment_payment_request.all()

        if not settlements.exists():
            return "Not Settled"  # settlement নাই
        if settlements.filter(is_payment_done=False).exists():
            return "Pending"      # কমপক্ষে একটি payment এখনো pending
        return "Completed"        # সব True হলে
    @property
    def report_balance(self):

        BTBSettlementPI= apps.get_model('f_nd_b_app', 'BTBSettlementPI')
        payment_obj=BTBSettlementPI.objects.filter(btb_setelment__btb_payment_request=self)
        payment=0
        for obj in payment_obj:
            payment += obj.payment_value or 0
        # payment=0
        return (self.acceptance_value or 0) - payment
    @property
    def new_payment(self):
        BTBSettlementPI= apps.get_model('f_nd_b_app', 'BTBSettlementPI')
        payment_obj=BTBSettlementPI.objects.filter(btb_setelment__btb_payment_request=self)
        payment=0
        for obj in payment_obj:
            payment += obj.payment_value or 0
        # payment=0
        return payment
    @property
    def balance(self):
        total=0
        if self.payment_request is not None:
            total_con_value = 0
            # cons_value_obj = btb_opening_request_models.BTBPaymentBreakdown.objects.filter(pi_breakdown__pi__id__in=list(self.payment_request.pi_ids))
            # for cons in cons_value_obj:
            #     total_con_value += cons.consignment_value
            # export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self.export_request, com_export_request = self).aggregate(total=Sum('com_value'))['total'] or 0
            total_con_value_obj=BTBPayments.objects.filter(btb_lc=self.btb_lc)
            for cons in total_con_value_obj:
                total_con_value +=cons.payment_request.payment_consignment_value
            total = self.btb_lc.value - total_con_value
        return total
    @property
    def payment_pending(self):
        total=0
        BTBSettlement= apps.get_model('f_nd_b_app', 'BTBSettlement')
        payment_obj=BTBSettlement.objects.filter(btb_payment_request=self)
        for obj in payment_obj:
            total +=obj.final_payment
        return self.acceptance_value-total
    @property
    def file_name(self):
        try:  
            return LCOpenedRequests.objects.get(btb_lc=self.btb_lc).file
        except:
            return "No file"
    
    @property
    def order_no(self):
        try:
            order = LCOpenedRequests.objects.filter(btb_lc=self.btb_lc).values_list('old_finance_budget', flat=True).distinct()
            if order[0]:
                return files_models.BacklogBudgets.objects.get(id=order[0]).order_no
            else:
                return "N/A"
        except:
            return "N/A"
    @property
    def order_no_obj(self):
        try:
            order = LCOpenedRequests.objects.filter(btb_lc=self.btb_lc).values_list('old_finance_budget', flat=True).distinct()
            if order[0]:
                return files_models.BacklogBudgets.objects.get(id=order[0])
            else:
                return "N/A"
        except:
            return "N/A"
        
    @property
    def day_remaining(self):
        if self.due_date:
            today = timezone.localdate()  # Asia/Dhaka অনুযায়ী date
            return (self.due_date - today).days
        return 0
        
    # @property
    # def parents_order_no(self):
    #     order = LCOpenedRequests.objects.filter(btb_lc=self.btb_lc).values_list('old_parent_budget', flat=True).distinct()
    #     if order[0]:
    #         return files_models.BacklogBudgets.objects.get(id=order[0]).order_no
    #     else:
    #         return "N/A"

class DummyBTBLCs(models.Model):
     file = models.ForeignKey(files_models.Files, related_name="dummy_btb_file",on_delete=models.CASCADE)
     head = models.CharField(max_length=200)
     value_dollar = models.FloatField()
     supplier = models.ForeignKey(supplier_models.Suppliers, on_delete=models.PROTECT, related_name='dummy_btb_supplier')
     conversion_rate = models.FloatField()
     date = models.DateField()
     remarks = models.CharField(max_length=230, blank=True, null=True)


     @property
     def  receivable_tk(self):
          if self.conversion_rate >0:
            return self.value_dollar*self.conversion_rate
          else:
              return 0
          
class AgentCommissionBTBLCs(models.Model):
    file = models.ForeignKey(files_models.Files, related_name='buying_commission_file', on_delete=models.PROTECT)
    file_budget = models.ForeignKey(files_models.FileBudgets, related_name='buing_commission_file_budget', on_delete=models.PROTECT)
    agent = models.CharField(max_length=150)
    value = models.FloatField()
    remarks = models.CharField(max_length=200, blank=True, null=True)
    payment_mode = models.CharField(choices=global_choices.agent_commission_payment_mode, max_length=100)

class CashPayments(models.Model):
    # file = models.ForeignKey(files_models.Files, related_name="cash_payment_file", on_delete=models.PROTECT)
    # budget = models.ForeignKey(files_models.FileBudgets, related_name='cash_payment_budget', on_delete=models.CASCADE)
    supplier = models.ForeignKey(supplier_models.Suppliers, on_delete=models.CASCADE, related_name='cash_suppliers')

    # value_dollar = models.FloatField()
    conversion_rate = models.FloatField()
    payment_mode = models.CharField(choices=choices.payment_mode_choices, max_length=30)
    remarks = models.CharField(max_length=150, blank=True, null=True)
    @property
    def value_dollar(self):
        value = 0
        cash_pi_obj = CashPaymentPI.objects.filter(cash_payment=self)
        for cash in cash_pi_obj:
            if cash.pi and cash.pi.pi_value:  # check None
                value += cash.pi.pi_value
        return value   # missing return added

    @property
    def value_tk(self):
        return (self.conversion_rate or 0) * (self.value_dollar or 0)

class CashPaymentPI(models.Model):
    cash_payment=models.ForeignKey(CashPayments,related_name="cash_payemnt_PI",on_delete=models.PROTECT)
    pi=models.ForeignKey(files_models.BacklogPI,related_name="cash_payment_old_pi",on_delete=models.PROTECT)