from django.db import models
from merchant_app.models import merchant_team_models, registered_department_models, purchase_order_models, style_models,supplier_models, terms_condition_models, lot_number_models,pi_upload_models,sales_contract_models,budget_models,destination_port_and_country_models,finance_companies_models,size_scale_models,export_request_models
from registration_app.models import user_models
from django.core.validators import MinValueValidator
from mother_organization_app.models import sister_organization_models, branch_models, mother_organization_models
from . import choices
from datetime import date, timedelta
from django.core.validators import MinValueValidator
from django.db.models import Sum
from f_nd_b_app.models import back_to_back_models,files_models
from commercial_app.models import export_models
from hr_app.models import employee_models
import importlib
class ActiveBuyerManager(models.Manager):
    def get_queryset(self):
        # Override the default queryset to filter by is_active=True
        return super().get_queryset().filter(is_active=True)
class InvoiceNumber(models.Model):
    invoice_number=models.CharField(max_length=200,unique=True)
    invoice_date=models.DateField(blank=True, null=True)
    exp_no=models.CharField(max_length=200,blank=True, null=True)
    exp_date=models.DateField(blank=True, null=True)
    exp_doc=models.FileField(upload_to ='CommercialExport/exp_doc_documents/',blank=True, null=True)
    port_of_loading=models.CharField(max_length=150,choices=choices.port_of_loading,blank=True, null=True)
    vessel_info=models.TextField(blank=True, null=True)
    total_net_weight=models.FloatField(blank=True, null=True)
    total_gross_weight=models.FloatField(blank=True, null=True)
    total_cbm=models.FloatField(blank=True, null=True)
    def __str__(self):
        return self.invoice_number
class CommercialExportRequests(models.Model):
    export_request=models.ForeignKey(export_request_models.ExportRequests,related_name="com_export_request",on_delete=models.PROTECT)
    invoice_number=models.ForeignKey(InvoiceNumber,related_name="invoice_number_com",on_delete=models.CASCADE,blank=True,null=True)
    odell_truck=models.IntegerField(blank=True, null=True)
    out_truck=models.IntegerField(blank=True, null=True)
    ho_date_to_forworder=models.DateField(blank=True, null=True)
    forworder_name=models.ForeignKey('ForwarderName', on_delete=models.PROTECT, related_name='commercial_request_forwarder_name', blank=True, null=True)
    deport_name=models.ForeignKey(destination_port_and_country_models.DestinationPort,related_name="destination_port_name_com",on_delete=models.PROTECT,blank=True, null=True)
    eta=models.DateField(blank=True, null=True)
    ic_apply_date=models.DateField(blank=True, null=True)
    ic_collect_date=models.DateField(blank=True, null=True)
    shipping_bill_no=models.CharField(max_length=250,blank=True, null=True)
    s_b_date=models.DateField(blank=True, null=True)
    bl_awb_lr_no=models.CharField(max_length=250,blank=True, null=True)
    bl_date=models.DateField(blank=True, null=True)
    bl_collect_date=models.DateField(blank=True, null=True)
    invoice_number_bill_of_exchange=models.FileField(upload_to ='CommercialExport/invoice_number_bill_of_exchange/',blank=True, null=True)
    bl_documents=models.FileField(upload_to ='CommercialExport/bl_documents/',blank=True, null=True)
    cnf_req_bill_no=models.CharField(max_length=250,blank=True, null=True)
    cnf_cost=models.FloatField(blank=True, null=True)
    transport_cost=models.FloatField(blank=True, null=True)
    final_bill=models.FloatField(blank=True, null=True)
    bill_check_date=models.DateField(blank=True, null=True)
    fnb_submission=models.CharField(max_length=100,choices=choices.export_submission_status_choice,blank=True, null=True)
    created_by_user=models.ForeignKey(user_models.Users,related_name="commercial_user_create_request",on_delete=models.PROTECT,blank=True, null=True)
    is_advance_adjusted=models.BooleanField(default=False)
    dise_freight=models.FloatField(blank=True, null=True)
    mode_of_shipment=models.CharField(max_length=250,choices=choices.mode_of_shipment,blank=True, null=True)
    destination_country=models.ForeignKey(destination_port_and_country_models.DestinationCountry,related_name="destination_country_export_com",on_delete=models.PROTECT,blank=True, null=True)
    destination_port=models.ForeignKey(destination_port_and_country_models.DestinationPort,related_name="destination_poryt_export_com",on_delete=models.PROTECT,blank=True, null=True)
    shipment_date=models.DateField(blank=True, null=True)
    cut_of_date=models.DateField(blank=True, null=True)
    ex_factory=models.ForeignKey(finance_companies_models.FinanceCompanies, related_name='financecompanies_factory_export_com', on_delete=models.PROTECT,blank=True, null=True)
    inspection_date=models.DateField(blank=True, null=True)
    fri_date=models.DateField(blank=True, null=True)
    ex_factory_date=models.DateField(blank=True, null=True)
    carton_qty =models.FloatField(blank=True, null=True)
    weight =models.FloatField(blank=True, null=True)
    cbm =models.FloatField(blank=True, null=True)
    is_archive=models.BooleanField(default=False)
    ic_doc=models.FileField(upload_to ='CommercialExport/ic_documents/',blank=True, null=True)
    co_gsp=models.FileField(upload_to ='CommercialExport/co_gsp_documents/',blank=True, null=True)
    remarks=models.TextField(blank=True, null=True)
    final_packing_list = models.FileField(upload_to = 'CommercialExport/packinglist/', blank=True, null=True)
    bill_of_export = models.FileField(upload_to = 'CommercialExport/bill_of_export/', blank=True, null=True)
    bill_of_exchange = models.FileField(upload_to = 'CommercialExport/bill_of_exchange/', blank=True, null=True)
    ud_number = models.CharField(max_length=250, blank=True, null=True)

    def __str__(self):
        return f"Commercial Export - {self.export_request} (Invoice: {self.invoice_number})"
    
    @property
    def fnb_request_obj(self):
        try:
           return  importlib.import_module('f_nd_b_app.models.f_nd_b_export_request_models').BillOfExchange.objects.get(com_request=self).f_nd_b_request
        except:
            pass
    @property
    def shipped_qty(self):
        result = export_models.InvoiceSizewiseQuantity.objects.filter(
            export_request = self.export_request,
            com_export_request = self
        ).aggregate(total=Sum('com_qty'))

        return result['total'] or 0
    
    @property
    def shipped_ctn(self):
        result = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=self.export_request).aggregate(total=Sum('com_ctn'))

        return result['total'] or 0
    @property
    def shipped_value(self):
        # Sum of com_value
        # result = export_request_models.ExportSizewiseQuantity.objects.filter(
        #     export_request=self.export_request
        # ).aggregate(total=Sum('com_value'))
        result = export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self.export_request, com_export_request = self).aggregate(total=Sum('com_value'))

        # Sum of extra costs (can be positive or negative)
        extra_cost = CommercialInvoiceExtraCost.objects.filter(
            com_export_request=self
        ).aggregate(total=Sum('cost'))

        total_value = (result['total'] or 0) + (extra_cost['total'] or 0)
        return total_value
    @property
    def consignment_shipped_value(self):
        # Sum of com_value
        # result = export_request_models.ExportSizewiseQuantity.objects.filter(
        #     export_request=self.export_request
        # ).aggregate(total=Sum('com_value'))
        total_disc=0
        # result = export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self.export_request, com_export_request = self).aggregate(total=Sum('com_value'))
        result_dis_obj = export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self.export_request, com_export_request = self)
        for obj in result_dis_obj:
            total_disc+=obj.com_qty * obj.export_sizewise_qty.size_scales.unit_price
        # Sum of extra costs (can be positive or negative)
        extra_cost = CommercialInvoiceExtraCost.objects.filter(
            com_export_request=self
        ).aggregate(total=Sum('cost'))

        total_value = (total_disc) + (extra_cost['total'] or 0)
        return total_value
    
    @property
    def disc_freight(self):
        extra_cost = CommercialInvoiceExtraCost.objects.filter(
            com_export_request=self
        ).aggregate(total=Sum('cost'))

        total_value =(extra_cost['total'] or 0)
        return abs(total_value)
    
    @property
    def file_no(self):
        file_budget = files_models.FileBudgets.objects.filter(budget=self.export_request.budget).values_list('file', flat=True)
        file_no = files_models.Files.objects.get(id__in=list(file_budget))
        return file_no
    
    @property
    def order_no(self):
        file_budget = files_models.BacklogBudgets.objects.get(budget=self.export_request.budget)
        return file_budget
    

    @property
    def commercial_queryset(self):
        return export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self.export_request, com_export_request = self)
    @property
    def com_employee(self):

        obj = BudgetAlignCommercialUser.objects.filter(budget__budget__id=self.export_request.budget.id)
        return ", ".join(str(temp.commercial_employee.name_en) for temp in obj)
    
    @property
    def bill_not_yet_submitted_value(self):
        if self.fnb_request_obj is not None:
            bill_submitted_value = self.fnb_request_obj.bill_submitted_value if self.fnb_request_obj.bill_submitted_value else 0
            return self.shipped_value - bill_submitted_value
        else:
            return 0
    

    @property
    def total_adjusted_value(self):
        adjusted_value=0
        Invoice_qty_obj=export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self.export_request, com_export_request = self)
        for obj in Invoice_qty_obj:
            adjusted_value+=(obj.adjustment_price*obj.com_qty)
        extra_cost = CommercialInvoiceExtraCost.objects.filter(
            com_export_request=self
        ).aggregate(total=Sum('cost'))

        total_value =(extra_cost['total'] or 0)
        return total_value+adjusted_value
    @property
    def new_actual_value(self):
        adjusted_value=0
        Invoice_qty_obj=export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self.export_request, com_export_request = self)
        for obj in Invoice_qty_obj:
            adjusted_value+=(obj.export_sizewise_qty.size_scales.unit_price*obj.com_qty)
        return adjusted_value
    @property
    def actual_value(self):
        return export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self.export_request, com_export_request = self).aggregate(total=Sum('com_value'))['total'] or 0
    @property
    def actual_total_qty(self):
        return export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self.export_request, com_export_request = self).aggregate(total=Sum('com_qty'))['total'] or 0
    
    @property
    def total_cartoon_qty(self):
        return export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self.export_request, com_export_request = self).aggregate(total=Sum('com_ctn'))['total'] or 0
    
    @property
    def invoice_qty_obj(self):
        return InvoiceSizewiseQuantity.objects.filter(com_export_request=self)

    @property
    def fnb_bill_callations(self):
        from f_nd_b_app.models import f_nd_b_export_request_models
        return f_nd_b_export_request_models.BillOfExchange.objects.filter(com_request=self).first()
    @property
    def due_status(self):
        if self.bl_date:
            payment_terms = getattr(
                getattr(
                    getattr(self.export_request, "sc_lc_number", None),
                    "payment_terms",
                    None
                ),
                "terms",
                None
            )
            if not payment_terms:
                return "Payment Terms Missing"
            if self.export_request.sc_lc_number.payment_terms.terms == 'at_sight':
                days = 20
            else:
                days = self.export_request.sc_lc_number.payment_terms.days_need
                
            due_date = self.bl_date + timedelta(days=days)
            if due_date > date.today():
                return "Over Due"
            else:
                return "Due"
    @property      
    def days_pass_remaining(self):
        if self.bl_date:
            payment_terms = getattr(
                getattr(
                    getattr(self.export_request, "sc_lc_number", None),
                    "payment_terms",
                    None
                ),
                "terms",
                None
            )
            if not payment_terms:
                return "Payment Terms Missing"
            if self.export_request.sc_lc_number.payment_terms.terms == 'at_sight':
                days = 20
            else:
                days = self.export_request.sc_lc_number.payment_terms.days_need
            due_date = self.bl_date + timedelta(days=days)
            count_days =  abs(due_date - date.today()).days
            if count_days == 1 or count_days == -1 or count_days == 0:
                if due_date > date.today():
                    return f"{count_days} Day Passed"
                else:
                    return f"{count_days} Day Remaining"
            else:
                if due_date < date.today():
                    return f"{count_days} Days Passed"
                else:
                    return f"{count_days} Days Remaining"

            
    @property
    def delay(self):
        # if self.fnb_bill_callations and self.fnb_bill_callations.f_nd_b_request.payment_rcvd_date:
        #     days = (self.fnb_bill_callations.f_nd_b_request.payment_rcvd_date - date.today()).days
        #     if days == 1 or days == -1 or days == 0:
        #         return f"{days} Day"
        #     else:
        #         return f"{days} Days"
        return "N/A"

    @property
    def bl_section(self):
        if self.mode_of_shipment == 'sea' or self.mode_of_shipment == 'sea_air':
            return 'BL'
        elif self.mode_of_shipment == 'air' or self.mode_of_shipment == 'air_sea':
            return 'HAWB'
        elif self.mode_of_shipment == 'by_road':
            return 'LR'
        else:
            return 'BL'
class BudgetAlignCommercialUser(models.Model):
    budget=models.ForeignKey(files_models.BacklogBudgets,related_name="com_budget",on_delete=models.PROTECT)
    commercial_employee = models.ForeignKey(employee_models.Employees,on_delete=models.PROTECT, related_name='commercial_employee', limit_choices_to={'department__id__in': [20,21,22,23 ,375],'emplyment_status':'running'})
    def __str__(self):
        return f"{self.commercial_employee.name_en} - Budget #{self.budget.budget}"
    class Meta:
        unique_together=('budget','commercial_employee')

class ForwarderName(models.Model):
    name = models.CharField(max_length=250)
    address = models.TextField(blank=True, null=True)
    contact = models.CharField(max_length=50, blank=True, null=True)
    is_active = models.BooleanField(default=False)
    all_objects = models.Manager() 
    objects = ActiveBuyerManager()
    def __str__(self):
        return self.name
    
class CommercialDocumentChecklist(models.Model):
    export_request = models.ForeignKey(export_request_models.ExportRequests, on_delete=models.CASCADE, related_name="commercial_document_checklist_export")
    com_export_request = models.ForeignKey(export_models.CommercialExportRequests, on_delete=models.PROTECT, related_name='com_export_request_doc_list', blank=True, null=True)
    forwarding_letter = models.BooleanField(blank=True, null=True)
    commercial_invoice = models.BooleanField(blank=True, null=True)
    packing_list = models.BooleanField(blank=True, null=True)
    details_packing_list = models.BooleanField(blank=True, null=True)
    exp = models.BooleanField(blank=True, null=True)
    bill_of_export = models.BooleanField(blank=True, null=True)
    bl = models.BooleanField(blank=True, null=True)
    co = models.BooleanField(blank=True, null=True)
    others = models.BooleanField(blank=True, null=True)

class InvoiceExtraCost(models.Model):
    export_request = models.ForeignKey(export_request_models.ExportRequests, on_delete=models.PROTECT, related_name='extra_cost_export_request', blank=True, null=True)
    com_export_request = models.ForeignKey(export_models.CommercialExportRequests, on_delete=models.PROTECT, related_name='extra_cost_com_export_requests', blank=True, null=True)
    head = models.CharField(max_length=100, blank=True, null=True)
    cost = models.FloatField(validators=[MinValueValidator(1)], blank=True, null=True)

    def __str__(self):
        return f"{self.head}/{self.cost}"
    
class InvoiceSizewiseQuantity(models.Model):
    export_request = models.ForeignKey(export_request_models.ExportRequests, on_delete=models.PROTECT, related_name="invoice_sizewise_export_request")
    com_export_request = models.ForeignKey(CommercialExportRequests, on_delete=models.PROTECT, related_name="commercial_invoice_sizewise_export_request")
    export_sizewise_qty = models.ForeignKey(export_request_models.ExportSizewiseQuantity, on_delete=models.PROTECT, related_name="export_size_wise_quantity")
    com_qty=models.IntegerField()
    com_value=models.FloatField()
    billing_unit_price=models.FloatField(default=0)
    adjustment_price=models.FloatField(default=0)
    export_ctn=models.FloatField(blank=True, null=True)
    com_ctn=models.FloatField(blank=True, null=True)
    export_sku=models.CharField(max_length=100, blank=True, null=True)
    com_sku=models.CharField(max_length=100, blank=True, null=True)
    com_hs_code=models.CharField(max_length=100, blank=True, null=True)
    export_hs_code=models.CharField(max_length=100, blank=True, null=True)
    @property
    def balance(self):
        result = export_models.InvoiceSizewiseQuantity.objects.filter(
            id__lte=self.id,
            export_sizewise_qty=self.export_sizewise_qty
        ).aggregate(total=Sum('com_qty'))
        return self.export_sizewise_qty.export_qty-(result['total'] or 0)
    

class CommercialInvoiceExtraCost(models.Model):
    merchant_request=models.ForeignKey(export_request_models.CommercialExtraCostAdjustments,on_delete=models.PROTECT, related_name='commercial_extra_cost_export_request_merchnat', blank=True, null=True)
    export_request = models.ForeignKey(export_request_models.ExportRequests, on_delete=models.PROTECT, related_name='commercial_extra_cost_export_request', blank=True, null=True)
    com_export_request = models.ForeignKey(export_models.CommercialExportRequests, on_delete=models.PROTECT, related_name='commercial_extra_cost_com_export_requests', blank=True, null=True)
    head = models.CharField(max_length=100, blank=True, null=True)
    cost = models.FloatField(blank=True, null=True)

    def __str__(self):
        return f"{self.head}/{self.cost}"
    