from django.db import models
from merchant_app.models import merchant_team_models, registered_department_models, purchase_order_models, style_models,supplier_models, terms_condition_models, lot_number_models,pi_upload_models,sales_contract_models
from registration_app.models import user_models
from mother_organization_app.models import sister_organization_models, branch_models, mother_organization_models
from . import choices
from django.core.validators import MinValueValidator
from django.db.models import Sum
from f_nd_b_app.models import back_to_back_models,files_models
from django.apps import apps
supplier_type = (
    ('', '--SELECT--'),
    ('nominated', 'Nominated'),
    ('own_source', 'Own Source'),
    ('foc', 'FOC'),
)

class BtbOpeningRequests(models.Model):
    pi=models.OneToOneField("SupplierPIs",on_delete=models.PROTECT,related_name="btb_pi_request")
    supplier=models.ForeignKey(supplier_models.Suppliers,on_delete=models.PROTECT,related_name="btb_request_supplier")
    pi_value=models.FloatField()
    btb_value=models.FloatField()
    supplier_type=models.CharField(max_length=140,choices=supplier_type)
    tenor=models.ForeignKey(terms_condition_models.PaymentTerms,on_delete=models.PROTECT,related_name="btb_tenor")
    sales_contract=models.ForeignKey(sales_contract_models.BuyerSalesContracts,on_delete=models.PROTECT,related_name='btb_sale_conract')
    
    @property
    def payment_requests(self):
        try:
            payment=back_to_back_models.BTBPayments.objects.filter(payment_request__opening_request=self).first()
            return payment
        except:
            return "N/A"
        
    @property
    def opened_requested_btb_lc(self):
        
        try:
            btb_lc = back_to_back_models.LCOpenedRequests.objects.get(request=self).btb_lc
        except:
            btb_lc = 'Not Opened'

        return btb_lc
    

    
    @property
    def file_name(self):
        try:
            budget =  pi_upload_models.SupplierBudget.objects.get(pi=self.pi).budget
            file = files_models.FileBudgets.objects.get(budget=budget).file
            return file
        except:
            return "No file"
        
    @property
    def order_number(self):
        try:
            budget =  pi_upload_models.SupplierBudget.objects.get(pi=self.pi).budget
            order_no= files_models.FileBudgets.objects.get(budget=budget)
            return order_no
        except:
            return "No Order No"
        
    # def __str__(self):
    #     return ('File: {} Supplier Name : {} PI Number : {}'.format(self.file_name, self.supplier,self.pi.pi_no))
    
    def __str__(self):
        file_obj = self.file_name  # This calls the property
        print('self',self.order_number)
        return ('PI Number : {}, Value: ${}, File: {}, Supplier Name : {},  Order No : {}'.format(
            self.pi.pi_no, self.pi_value, file_obj, self.supplier,  self.order_number if hasattr(self.order_number, 'order_no') else "No Order No"
        ))
    
f_nd_b_submission_choices = (
    ('','--SELECT--'),
    ('submitted_from_merchant', 'Submitted From Merchant'),
    ('received_by_f_nd_b', 'Received by FnB'),
    ('submitted_for_doc_approvals', 'Submitted for Document Approvals'),
    ('doc_approved_management', 'Approved by Management'),
    ('back_to_merchant', 'Back To Merchant'),
    ('back_to_f_nd_b', 'Back To FnB'),

)
class BtbPaymentRequests(models.Model):
    old_pi=models.ForeignKey(files_models.BacklogPI,on_delete=models.PROTECT,related_name="btb_payment_request",blank=True, null=True)
    f_nd_b_submission = models.CharField(max_length=150,choices=f_nd_b_submission_choices,blank=True, null=True)
    team = models.ForeignKey(merchant_team_models.MerchantTeams, related_name='btb_paymant_team', on_delete=models.PROTECT, blank=True, null=True)
    manager_approval_status=models.CharField(choices=choices.manager_approval_status_choices, default='not_submitted', max_length=150)
    rejection_comment=models.TextField(blank=True,null=True)
    manager_comment=models.TextField(blank=True,null=True)
    mdr_approver=models.ForeignKey(user_models.Users,related_name='btb_paymant_mdr_user', on_delete=models.PROTECT, blank=True, null=True)
    fnb_receiver=models.ForeignKey(user_models.Users,related_name='btb_paymant_fnb_user', on_delete=models.PROTECT, blank=True, null=True)
    submiting_time = models.DateTimeField(auto_now=True)
    is_fnb_created = models.BooleanField(default=False)
    class Meta:
        ordering = ('-submiting_time', '-id')
    def save(self, *args, **kwargs):
        if self.manager_approval_status == 'Approved':
            self.f_nd_b_submission = 'submitted_from_merchant'
        # elif self.manager_approval_status == 'not_submitted':
        #     self.f_nd_b_submission = None
       
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):

        # --- BEFORE DELETING, collect all related PIs ---
        related_pi_list = list(
            self.btb_payment_request_breakdown.values_list("pi_breakdown__pi", flat=True).distinct()
        )

        super().delete(*args, **kwargs)  # CASCADE delete runs here

        # --- AFTER DELETE, recalc is_overruled for affected PIs ---
        BacklogPIBreakdown = apps.get_model('f_nd_b_app', 'BacklogPIBreakdown')
        BTBPaymentBreakdown = apps.get_model('merchant_app', 'BTBPaymentBreakdown')

        for pi_id in related_pi_list:

            pi_breakdowns = BacklogPIBreakdown.objects.filter(pi_id=pi_id)

            for breakdown in pi_breakdowns:

                total_paid = BTBPaymentBreakdown.objects.filter(
                    pi_breakdown=breakdown
                ).aggregate(total=Sum('consignment_value'))['total'] or 0

                # update only this breakdown group
                BTBPaymentBreakdown.objects.filter(
                    pi_breakdown=breakdown
                ).update(is_overruled=(breakdown.balance < 0))
    @property
    def tentative_release_date(self):
        try:
            payment_obj = back_to_back_models.BTBPayments.objects.get(payment_request=self)
            if payment_obj.expected_doc_release_date:
                expected_date = payment_obj.expected_doc_release_date
            else:
                expected_date = "N/A"
        except:
            expected_date = "N/A"

        return expected_date
    
    @property
    def is_consignment_overruled(self):
        payment_breakdowns = BTBPaymentBreakdown.objects.filter(payment_request=self)
        for payment in payment_breakdowns:
            if payment.is_overruled:
                return True
            else:
                continue
    @property
    def pi_ids(self):
        return BtbPaymentPIs.objects.filter(payment_request=self).values_list('pi', flat=True).distinct()
        
    @property
    def pi(self):
        return ", ".join(
            BtbPaymentPIs.objects.filter(payment_request=self).values_list("pi__pi_no", flat=True).distinct()
        )
    @property
    def supplier(self):
        return ", ".join(
            BtbPaymentPIs.objects.filter(payment_request=self).values_list("pi__supplier__supplier_name", flat=True).distinct()
        )
    # @property
    # def budget(self):
    #     return ", ".join(
    #         BtbPaymentPIs.objects.filter(payment_request=self).values_list("pi__budget__name", flat=True).distinct()
    #     )

    @property
    def budget(self):
        budget_names = BtbPaymentPIs.objects.filter(payment_request=self).values_list("pi__budget__name", flat=True).distinct()
        return ", ".join(filter(None, budget_names)) or "N/A"
    
    @property
    def pi_value(self):
        btb_payment_obj = BtbPaymentPIs.objects.filter(payment_request=self).values_list("pi", flat=True).distinct()
        pi_obj = files_models.BacklogPI.objects.filter(id__in=list(btb_payment_obj))
        values = []
        for pi in pi_obj:
            # Format each value as $ with 2 decimal places
            values.append(f"${pi.pi_value:,.2f}")

        # Join all formatted values into one comma-separated string
        return ", ".join(values)
    @property
    def good_description(self):
        btb_payment_obj = BtbPaymentPIs.objects.filter(payment_request=self).values_list("pi", flat=True).distinct()
        pi_obj = files_models.BacklogPIBreakdown.objects.filter(pi__id__in=list(btb_payment_obj))
        values = []
        for pi in pi_obj:
            # Format each value as $ with 2 decimal places
            values.append(f"{pi.backlog_budget_costing.good_description}")

        # Join all formatted values into one comma-separated string
        return ", ".join(values)
    @property
    def btb_lc(self):
        btb_payment_obj = (
            BtbPaymentPIs.objects.filter(payment_request=self)
            .values_list("pi", flat=True)
            .distinct()
        )

        lc_numbers = (
            back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(btb_payment_obj))
            .values_list("btb_lc__lc_no", flat=True)
            .distinct()
        )

        result = []
        for lc in lc_numbers:
            if lc:
                result.append(f'"{lc}"')  # wrap in quotes
            else:
                result.append('"Applied"')

        # join as a string like: "LC001", "Applied", "LC003"
        return ", ".join(result)
    @property
    def pi_list_file_order(self):
        pi_objs = files_models.BacklogPI.objects.filter(
            btb_payment_pi_request__payment_request=self
        ).distinct()

        seen = set()
        result = []
        for pi in pi_objs:
            file_name = pi.parent_file if pi.parent_file else "N/A"
            order_no = pi.parent_order.order_no if pi.parent_order else "N/A"
            formatted = f"{file_name} Order-{order_no}"
            if formatted not in seen:  # avoid duplicates
                seen.add(formatted)
                result.append(formatted)

        return ", ".join(result) if result else "N/A"
    
    @property
    def file_name(self):
        btb_payment_obj = (
            BtbPaymentPIs.objects.filter(payment_request=self)
            .values_list("pi", flat=True)
            .distinct()
        )

        return  back_to_back_models.LCOpenedRequests.objects.filter(old_request__id__in=list(btb_payment_obj)).values_list("btb_lc__parent_file__name", flat=True).first()
    
    @property
    def receive_qty_unit(self):
        btb_payment_breakdown_obj = BTBPaymentBreakdown.objects.filter(payment_request=self)
        return [
            {
                'unit': obj.pi_breakdown.backlog_budget_costing.converted_unit,
                'received_qty': obj.received_qty
            }
            for obj in btb_payment_breakdown_obj
        ]

    
    # @property

    # def btb_lc(self):
       
    #     btb=back_to_back_models.LCOpenedRequests.objects.filter(old_request=self.pi).first()
    #     if btb:
    #         return btb.btb_lc
    #     else:
    #         return 'N/A'
    # def __str__(self):
    #     if self.pi and self.pi.b.udget and self.pi.budget.name:
    #         return str(self.pi.budget.name)
    #     return f"BTB Payment Request {self.pk}"

    # def __str__(self):
    #     return('Supplier: {}, PI Number: {}, PI Value: {},BTB LC: {}, Consignment Value: {}'.format(self.pi.supplier, self.pi.pi_no, self.pi.pi_value,self.btb_lc,self.payment_consignment_value))

    # @property
    # def opened_btb_lc(self):
    #     try:
    #         btb_lc = back_to_back_models.LCOpenedRequests.objects.get(request=self.opening_request).btb_lc
    #     except:
    #         btb_lc = 'Not Opened'

    #     return btb_lc
    
    @property
    def payment_consignment_value(self):
        return BTBPaymentBreakdown.objects.filter(payment_request = self).aggregate(Sum('consignment_value'))['consignment_value__sum'] or 0
    
    @property
    def payment_consignment_qty(self):
        return BTBPaymentBreakdown.objects.filter(payment_request = self).aggregate(Sum('received_qty'))['received_qty__sum'] or 0
    
class BtbPaymentPIs(models.Model):
    payment_request = models.ForeignKey(BtbPaymentRequests,on_delete=models.CASCADE,related_name='btb_payment_request_pi',verbose_name="Payment Request")
    pi=models.ForeignKey(files_models.BacklogPI,on_delete=models.PROTECT,related_name="btb_payment_pi_request")
    def __str__(self):
        return f"PaymentRequest #{self.payment_request} - PI #{self.pi}"
class BTBPaymentDocumentChecklists(models.Model):
    payment_request = models.OneToOneField(BtbPaymentRequests,on_delete=models.CASCADE,related_name='btb_payment_request_doc_checklists',verbose_name="Payment Request")
    mdr_bill_of_exchange = models.BooleanField(blank=True, null=True,verbose_name="Bill of Exchange")
    mdr_delivery_challan = models.BooleanField(blank=True, null=True,verbose_name="Delivery Challan")
    mdr_mushak = models.BooleanField(blank=True, null=True,verbose_name="Mushak")
    mdr_pi = models.BooleanField(blank=True, null=True,verbose_name="Proforma Invoice (PI)")
    mdr_btb = models.BooleanField(blank=True, null=True,verbose_name="BTB LC Copy")
    fnb_bill_of_exchange = models.BooleanField(blank=True, null=True,verbose_name="Bill of Exchange")
    fnb_delivery_challan = models.BooleanField(blank=True, null=True,verbose_name="Delivery Challan")
    fnb_mushak = models.BooleanField(blank=True, null=True,verbose_name="Mushak")
    fnb_pi = models.BooleanField(blank=True, null=True,verbose_name="Proforma Invoice (PI)")
    fnb_btb = models.BooleanField(blank=True, null=True,verbose_name="BTB LC Copy")

class BTBPaymentBreakdown(models.Model):
    payment_request  = models.ForeignKey(BtbPaymentRequests, on_delete=models.CASCADE, related_name='btb_payment_request_breakdown')
    pi_breakdown = models.ForeignKey(files_models.BacklogPIBreakdown, on_delete=models.PROTECT, related_name='payment_pi_breakdown')
    received_qty = models.FloatField()
    consignment_value = models.FloatField()
    is_overruled = models.BooleanField(blank=True, null=True)

    def delete(self, *args, **kwargs):
        related_pi = self.pi_breakdown.pi  
        super().delete(*args, **kwargs)

        BacklogPIBreakdown = apps.get_model('f_nd_b_app', 'BacklogPIBreakdown')
        BTBPaymentBreakdown = apps.get_model('merchant_app', 'BTBPaymentBreakdown')

        pi_breakdowns = BacklogPIBreakdown.objects.filter(pi=related_pi)

        for breakdown in pi_breakdowns:
            total_paid = BTBPaymentBreakdown.objects.filter(
                pi_breakdown=breakdown
            ).aggregate(total=Sum('consignment_value'))['total'] or 0

            balance = breakdown.pi_value - total_paid
            if balance < 0:
                BTBPaymentBreakdown.objects.filter(
                    pi_breakdown=breakdown
                ).update(is_overruled=True)
            else:
                BTBPaymentBreakdown.objects.filter(
                    pi_breakdown=breakdown
                ).update(is_overruled=False)

    @property
    def balance(self):
        BTBSettlementPI = apps.get_model('f_nd_b_app', 'BTBSettlementPI')
        total_paid=BTBSettlementPI.objects.filter(payment_pi_breakdown=self).aggregate(total=Sum('payment_value'))['total'] or 0
        return (self.consignment_value - total_paid)
    # @property
    def pi_in_request(self):
        return BtbPaymentPIs.objects.filter(payment_request=self.payment_request)

    class Meta:
        unique_together=('payment_request','pi_breakdown')