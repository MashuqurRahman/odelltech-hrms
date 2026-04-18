from django.db import models
from merchant_app.models import merchant_team_models, registered_department_models, purchase_order_models, style_models,supplier_models, terms_condition_models, lot_number_models,pi_upload_models,sales_contract_models,budget_models,destination_port_and_country_models,finance_companies_models,size_scale_models, buyer_info_models, export_request_models
from registration_app.models import user_models
from django.utils import timezone
from datetime import timedelta
from mother_organization_app.models import sister_organization_models, branch_models, mother_organization_models
from . import choices
from django.core.validators import MinValueValidator
from django.db.models import Sum
from f_nd_b_app.models import back_to_back_models,files_models
from commercial_app.models import export_models
class ExportRequests(models.Model):
    budget=models.ForeignKey(budget_models.BudgetNames,related_name="export_budget",on_delete=models.PROTECT)
    sc_lc_number=models.ForeignKey(sales_contract_models.BuyerSalesContracts,related_name="salescontract_export",on_delete=models.PROTECT)
    booking_date_from_mdr=models.DateField(auto_now=True)
    dise_freight=models.FloatField(blank=True, null=True)
    mode_of_shipment=models.CharField(max_length=250,choices=choices.mode_of_shipment,blank=True, null=True)
    destination_country=models.ForeignKey(destination_port_and_country_models.DestinationCountry,related_name="destination_country_export",on_delete=models.PROTECT,blank=True, null=True)
    destination_port=models.ForeignKey(destination_port_and_country_models.DestinationPort,related_name="destination_poryt_export",on_delete=models.PROTECT,blank=True, null=True)
    shipment_date=models.DateField(blank=True, null=True)
    cut_of_date=models.DateField(blank=True, null=True)
    ex_factory=models.ForeignKey(finance_companies_models.FinanceCompanies, related_name='financecompanies_factory_export', on_delete=models.PROTECT)
    inspection_date=models.DateField(blank=True, null=True)
    ex_factory_date=models.DateField(blank=True, null=True)
    carton_qty =models.FloatField(blank=True, null=True)
    weight =models.FloatField(blank=True, null=True)
    cbm =models.FloatField(blank=True, null=True)
    com_submission=models.CharField(max_length=100,choices=choices.export_submission_status_choice,blank=True, null=True)
    buyer_bank = models.ForeignKey(buyer_info_models.BuyerBanks, on_delete=models.PROTECT, related_name='export_request_buyer_banks', blank=True, null=True)
    fri_date = models.DateField(blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    submit_to_commercial_time = models.DateTimeField(blank=True, null=True)
    commercial_comment = models.TextField(blank=True, null=True)

    is_archive=models.BooleanField(default=False,blank=True,null=True)

    def __str__(self):
        return f"ExportRequest #{self.id} - SC: {self.sc_lc_number}"

    @property
    def export_code(self):
        if not self.id:
            return None
        year = self.booking_date_from_mdr.year if self.booking_date_from_mdr else timezone.now().year
        month = self.booking_date_from_mdr.month if self.booking_date_from_mdr else timezone.now().month
        serial = self.id + 999

        return f"EXP-{year}-{month:02d}-{serial:07d}"
    @property
    def merchant_export_qty_and_value(self):
        queryset = export_request_models.ExportSizewiseQuantity.objects.filter(export_request=self)
        total_value = queryset.aggregate(total_export_qty=Sum('export_qty'), total_export_value=Sum('export_value'))
        total_export_qty = total_value['total_export_qty'] or 0
        total_export_value = total_value['total_export_value'] or 0
        return {
            'total_export_qty': total_export_qty,
            'total_export_value': total_export_value,
        }



    @property
    def shipped_qty(self):
        result = export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self).aggregate(total=Sum('com_qty'))['total'] or 0
        return result
    @property
    def shipped_value(self):
        result = export_models.InvoiceSizewiseQuantity.objects.filter(export_request=self).aggregate(total=Sum('com_value'))
        total_value = result['total'] or 0
        return f"{total_value:.2f}"
    @property
    def export_request_qty(self):
        result = ExportSizewiseQuantity.objects.filter(export_request=self).aggregate(total=Sum('export_qty'))['total'] or 0
        return result
    @property
    def export_request_value(self):
        result = ExportSizewiseQuantity.objects.filter(export_request=self).aggregate(total=Sum('com_value'))
        total_value = result['total'] or 0
        return f"{total_value:.2f}"

    @property
    def merchant_shipped_value(self):
        result = ExportSizewiseQuantity.objects.filter(export_request=self).aggregate(total=Sum('com_value'))
        total_value = result['total'] or 0
        return f"{total_value:.2f}"
    
    @property
    def com_status(self):
        # 🔄 Import here to avoid circular import
        from f_nd_b_app.models import f_nd_b_export_request_models

        com_obj = export_models.CommercialExportRequests.objects.filter(
            export_request=self
        ).first()

        invoice_obj = f_nd_b_export_request_models.FnbBExportRequests.objects.filter(
            export_request=self
        ).first()

        if self.com_submission == "not_submitted":
            return "Not Submitted"

        if self.com_submission == "submitted":
            if com_obj is None or com_obj.invoice_number is None:
                return "Submitted"
            if invoice_obj and invoice_obj.fdbc_no:
                return "Completed"
            return "Invoicing"

        return "Unknown"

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
        
    @property
    def remaining_export_balance(self):
        export_qty = ExportSizewiseQuantity.objects.filter(export_request=self).aggregate(export_total=Sum('export_qty'))['export_total'] or 0
        result = export_models.InvoiceSizewiseQuantity.objects.filter(export_request = self).aggregate(total=Sum('com_qty'))
        total_exported = result['total'] or 0
        return export_qty - total_exported
    
    @property
    def com_employee(self):
        obj = export_models.BudgetAlignCommercialUser.objects.filter(budget__budget=self.budget)
        return ", ".join(str(temp.commercial_employee.name_en) for temp in obj)
    
    def save(self, *args, **kwargs):
        if self.com_submission == 'submitted':
            self.submit_to_commercial_time = timezone.now() + timedelta(hours=6)
        super(ExportRequests, self).save(*args, **kwargs)

        
class ExportPackingList(models.Model):
    export_request=models.ForeignKey(ExportRequests,related_name="export_packing_list",on_delete=models.PROTECT)
    packing_list=models.FileField(upload_to ='ExportRequests/packing_list/')
    def __str__(self):
        return f"Packing List for ExportRequest #{self.export_request.id}"
class ExportSizewiseQuantity(models.Model):
    export_request=models.ForeignKey(ExportRequests,related_name="export_sizewise_quantity",on_delete=models.PROTECT)
    size_scales=models.ForeignKey(size_scale_models.SizeScales,related_name="export_size_scales",on_delete=models.PROTECT)
    export_qty=models.IntegerField()
    export_value=models.FloatField()
    com_qty=models.IntegerField()
    com_value=models.FloatField()
    billing_unit_price=models.FloatField(default=0)
    adjustment_price=models.FloatField(default=0)
    export_ctn=models.FloatField(blank=True,null=True)
    com_ctn=models.FloatField(blank=True,null=True)
    export_sku=models.CharField(max_length=100,blank=True,null=True)
    com_sku=models.CharField(max_length=100,blank=True,null=True)
    com_hs_code=models.CharField(max_length=100,blank=True,null=True)
    export_hs_code=models.CharField(max_length=100,blank=True,null=True)
    # def save(self, *args, **kwargs):
    #     if not self.pk:  # means it's a create, not update
    #         self.billing_unit_price = self.size_scales.unit_price
    #     super().save(*args, **kwargs)
    @property
    def balance(self):
        # result = ExportSizewiseQuantity.objects.filter(size_scales=self.size_scales).aggregate(total=Sum('export_qty'))
        result = export_models.InvoiceSizewiseQuantity.objects.filter(export_request = self.export_request, export_sizewise_qty=self).aggregate(total=Sum('com_qty'))
        total_exported = result['total'] or 0
        return (self.size_scales.quantity or 0) - total_exported
    @property
    def after_request_balance(self):
        result = ExportSizewiseQuantity.objects.filter(size_scales=self.size_scales).aggregate(total=Sum('export_qty'))
        # result = export_models.InvoiceSizewiseQuantity.objects.filter(export_request = self.export_request, export_sizewise_qty=self).aggregate(total=Sum('com_qty'))
        total_exported = result['total'] or 0
        return (self.size_scales.quantity or 0) - total_exported
    
    @property
    def remaining_export_balance(self):
        result = export_models.InvoiceSizewiseQuantity.objects.filter(export_request = self.export_request, export_sizewise_qty=self).aggregate(total=Sum('com_qty'))
        total_exported = result['total'] or 0
        return (self.export_qty or 0) - total_exported
    

class CommercialExtraCostAdjustments(models.Model):
    export_request=models.ForeignKey(ExportRequests,related_name="export_sizewise_quantity_extra_cost",on_delete=models.PROTECT,blank=True, null=True)
    heading=models.CharField(max_length=250,blank=True, null=True)
    cost=models.FloatField(blank=True, null=True)
    documents = models.FileField(blank=True, null=True)
    remarks=models.TextField(blank=True, null=True)
    def __str__(self):
        return f"{self.export_request} | {self.heading} ({self.cost})"
    

    @property
    def balance(self):
        # result = ExportSizewiseQuantity.objects.filter(size_scales=self.size_scales).aggregate(total=Sum('export_qty'))
        result = export_models.CommercialInvoiceExtraCost.objects.filter(export_request = self.export_request,merchant_request=self).aggregate(total=Sum('cost'))
        total_cost = result['total'] or 0
        return (self.cost or 0) - total_cost