from django.db import models
from hr_app.models import department_models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from accounts_app.models import f_nd_b_user_models,organization_models
from datetime import datetime 
from merchant_app.models import budget_models
from f_nd_b_app.models import files_models,advance_payment_receiving_models
from . import choices
from merchant_app.models import lot_number_models,purchase_order_models,style_models,fabric_models,supplier_models,terms_condition_models,procurement_models,fabric_unit_models,export_request_models
from django.db.models import Sum
from commercial_app.models import export_models
from datetime import timedelta
status_choices = (
    ('','--SELECT--'),
    ('not_submitted', 'Not Submitted'),
    ('submitted', 'Submitted'),

)
class FnbBExportRequests(models.Model):
    export_request=models.OneToOneField(export_request_models.ExportRequests,related_name="f_nd_b_export_request",on_delete=models.PROTECT, blank=True, null=True)
    com_request=models.OneToOneField(export_models.CommercialExportRequests,related_name="com_f_nd_b_export_request",on_delete=models.PROTECT, blank=True, null=True)
    shipping_bill_sub_date=models.DateField(blank=True,null=True)
    bill_submitted_value=models.FloatField(blank=True,null=True)
    filanl_bills_sub_to_bank_date=models.DateField(blank=True,null=True)
    remarks=models.CharField(max_length=250,blank=True,null=True)
    fdbc_no=models.ForeignKey(advance_payment_receiving_models.FDBC,related_name="f_nd_b_fdbc_no",on_delete=models.PROTECT,blank=True,null=True)
    fdbc_date=models.DateField(blank=True,null=True)
    expected_due_date=models.DateField(blank=True,null=True)
    bank_to_bank_doc_submission_date=models.DateField(blank=True,null=True)
    courier_name=models.CharField(max_length=250,blank=True,null=True)
    courier_date=models.DateField(blank=True,null=True)
    courier_details=models.CharField(max_length=250,blank=True,null=True)
    actual_due_date=models.DateField(blank=True,null=True)
    maturity_copy= models.FileField(upload_to='FnbBExportRequests/maturity_copy/', blank=True, null=True)
    # payment_rcvd_date=models.DateField(blank=True,null=True)
    # rcvd_value=models.FloatField(blank=True,null=True)
    submit_to_bill_realistion=models.CharField(choices=status_choices,default="not_submitted",blank=True,null=True,max_length=30)
    is_archive=models.BooleanField(default=False)
    invoice_number=models.CharField(max_length=550,blank=True,null=True)
    comment = models.TextField(blank=True, null=True)
    def save(self, *args, **kwargs):
        if self.pk:  # existing object (update case)
            old = FnbBExportRequests.objects.get(pk=self.pk)

            if self.expected_due_date is None:
                self.expected_due_date = old.expected_due_date

            invoice_list = BillOfExchange.objects.filter(f_nd_b_request=self)
            # None বা empty remove
            invoice_list = [str(inv.com_request.invoice_number) for inv in invoice_list if inv]

            # comma separated string বানানো
            invoice_string = ",".join(invoice_list)

            # save to FnbBExportRequests
            self.invoice_number = invoice_string
        super().save(*args, **kwargs)
    # def save(self, *args, **kwargs):

    #     # linked BillOfExchange এর first object ধরছি
    #     bill_obj = getattr(self, 'com_f_nd_b_request_bill_of_exchange', None)

    #     bl_date = None

    #     if bill_obj.exists():  # যদি BillOfExchange linked থাকে
    #         # প্রথমটি ব্যবহার করুন
    #         earliest_bill = bill_obj.order_by('com_request__bl_date').first()
    #         bl_date = earliest_bill.com_request.bl_date
    #     # print('bl_date',bl_date)
    #     # calculation
    #     if bl_date:
    #         payment_terms_obj = getattr(
    #             getattr(bill_obj.first().com_request.export_request, "sc_lc_number", None),
    #             "payment_terms",
    #             None
    #         )
    #         # print('payment_terms_obj',payment_terms_obj)
    #         if payment_terms_obj:
    #             if payment_terms_obj.terms == 'at_sight':
    #                 days = 20

    #             else:
    #                 days = payment_terms_obj.days_need or 0

    #             self.expected_due_date = bl_date + timedelta(days=days)

    #     super().save(*args, **kwargs)
    def __str__(self):
        return f"FNB Export Request - {self.export_request.id if self.export_request else 'No Request'}"
    
    
    # @property
    # def is_bill_collected(self):
    #     bill_of_exchange = BillOfExchange.objects.filter(f_nd_b_request=self)
    #     for item in bill_of_exchange:
    #         if item.com_request.bl_date is not None and self.payment_rcvd_date is None:
    #             return True
    #         if item.com_request.bl_date is not None and self.payment_rcvd_date is not None:
    #             return False
    #         else:
    #             return False
        
    @property
    def file_info(self):
        bill_of_exchange = BillOfExchange.objects.filter(f_nd_b_request=self).values_list("com_request", flat=True)
        object = export_models.CommercialExportRequests.objects.filter(id__in=list(bill_of_exchange)).first()
        return object
    @property
    def bill_not_yet_submitted_value(self):
        total_shipped_value=0
        bill_of_exchange = BillOfExchange.objects.filter(f_nd_b_request=self).values_list("com_request", flat=True)
        object = export_models.CommercialExportRequests.objects.filter(id__in=list(bill_of_exchange))
        for obj in object:
            total_shipped_value += obj.shipped_value or 0

        return total_shipped_value - (self.bill_submitted_value or 0)
    @property
    def actual_bill_value(self):
        total_shipped_value=0
        bill_of_exchange = BillOfExchange.objects.filter(f_nd_b_request=self).values_list("com_request", flat=True)
        object = export_models.CommercialExportRequests.objects.filter(id__in=list(bill_of_exchange)).distinct()
        for obj in object:
            total_shipped_value += obj.new_actual_value or 0

        return round(total_shipped_value,2)
    @property
    def adjusted_value(self):
        total_adjusted_value=0
        bill_of_exchange = BillOfExchange.objects.filter(f_nd_b_request=self).values_list("com_request", flat=True)
        object = export_models.CommercialExportRequests.objects.filter(id__in=list(bill_of_exchange))
        for obj in object:
            total_adjusted_value += obj.total_adjusted_value or 0

        return round(total_adjusted_value,2)
    @property
    def invoice_no_list(self):
        bill_of_exchange = BillOfExchange.objects.filter(f_nd_b_request=self).values_list("com_request", flat=True)
        object = export_models.CommercialExportRequests.objects.filter(id__in=list(bill_of_exchange))
        return object

    @property
    def com_employee(self):
        bill_of_exchange = BillOfExchange.objects.filter(f_nd_b_request=self).values_list("com_request", flat=True)
        object = export_models.CommercialExportRequests.objects.filter(id__in=list(bill_of_exchange))
        return ", ".join(str(temp.export_request.com_employee) for temp in object)
    @property
    def order(self):
        bill_of_exchange = BillOfExchange.objects.filter(f_nd_b_request=self).values_list("com_request", flat=True)
        object = export_models.CommercialExportRequests.objects.filter(id__in=list(bill_of_exchange)).values_list('export_request__budget',flat=True)
        file_budget = files_models.BacklogBudgets.objects.filter(budget__id__in=list(object))
        return ", ".join(str(temp.order_no) for temp in file_budget)

class BillOfExchange(models.Model):
    f_nd_b_request=models.ForeignKey(FnbBExportRequests,related_name="com_f_nd_b_request_bill_of_exchange", on_delete=models.PROTECT)
    com_request=models.ForeignKey(export_models.CommercialExportRequests,related_name="com_f_nd_b_export_request_bill_of_exchange",on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # আগে নিজেকে save করো

        fnb = self.f_nd_b_request
        bill_qs = fnb.com_f_nd_b_request_bill_of_exchange.all()

        if not bill_qs.exists():
            return

        # earliest BL date
        earliest_bill = bill_qs.order_by('com_request__bl_date').first()
        bl_date = earliest_bill.com_request.bl_date

        if not bl_date:
            return
        invoice_list = bill_qs.values_list('com_request__invoice_number', flat=True)
        invoice_obj=export_models.InvoiceNumber.objects.filter(id__in=list(invoice_list))
        # None বা empty remove
        invoice_list = [str(inv) for inv in invoice_obj if inv]

        # comma separated string বানানো
        invoice_string = ",".join(invoice_list)

        # save to FnbBExportRequests
        fnb.invoice_number = invoice_string
        payment_terms_obj = getattr(
            getattr(earliest_bill.com_request.export_request, "sc_lc_number", None),
            "payment_terms",
            None
        )

        if payment_terms_obj:
            if payment_terms_obj.terms == 'at_sight':
                days = 20
                fnb.actual_due_date = bl_date + timedelta(days=days)
            else:
                days = payment_terms_obj.days_need or 0

            fnb.expected_due_date = bl_date + timedelta(days=days)

            # 🔥 শুধু update fields save করলে performance better
        fnb.save(update_fields=['actual_due_date', 'expected_due_date','invoice_number'])