from django.db import models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from django.db.models import Sum
from odell_hrm_project import global_choices
from merchant_app.models import supplier_models,procurement_models,pi_upload_models,sales_contract_models,fabric_models,accessory_models
from f_nd_b_app.models import back_to_back_models

class Consignments(models.Model):
    Consignment_no=models.CharField(max_length=250)
    supplier=models.ForeignKey(supplier_models.Suppliers,on_delete=models.PROTECT,related_name="consignment_supplier")
    btb_lc=models.ForeignKey(back_to_back_models.BTBLCs,on_delete=models.PROTECT,related_name="consignment_btb_lc",blank=True,null=True)
    doc_rcv_date=models.DateField(blank=True,null=True)
    mail_frm=models.DateField(blank=True,null=True)
    com_inv=models.CharField(blank=True,null=True,max_length=250)
    bl_date=models.DateField(blank=True,null=True)
    container_no=models.CharField(max_length=250,blank=True,null=True)
    on_board_date=models.DateField(blank=True,null=True)
    eta=models.DateField(blank=True,null=True)
    etd=models.DateField(blank=True,null=True)
    berth_date=models.DateField(blank=True,null=True)
    un_stuff_date=models.DateField(blank=True,null=True)
    container_type=models.CharField(max_length=250,blank=True,null=True)
    weight_in_kgs=models.FloatField(blank=True,null=True,default=0)
    cbm_area=models.FloatField(blank=True,null=True,default=0)
    mode_of_shipment=models.CharField(blank=True,null=True,max_length=200)
    delivery_point=models.ForeignKey(procurement_models.CompanyAddress,on_delete=models.PROTECT,related_name="consignments_delivery_point",blank=True,null=True)
    docs_to_c_nd_f=models.DateField(blank=True,null=True)
    edd=models.DateField(blank=True,null=True)
    delivered_date=models.DateField(blank=True,null=True)
    bill_no=models.CharField(blank=True,null=True,max_length=200)
    bill_checked_date=models.DateField(blank=True,null=True)
    consignment_qty=models.CharField(blank=True,null=True,max_length=200)
    remarks=models.TextField(blank=True,null=True)
    od_nn_sg_date=models.DateField(blank=True,null=True)
    bl_no=models.CharField(max_length=250,blank=True,null=True)
    @property
    def consignmentpi(self):
        pi=ConsignmentPIs.objects.filter(Consignment=self)
        return pi
    @property
    def no_truk(self):
        try:
            no_of_truk=self.weight_in_kgs/8000
        except:
            no_of_truk=0
        return no_of_truk           
    @property
    def no_truk_cbm(self):
        try:
            no_of_truk_cbm=self.cbm_area/30
        except:
            no_of_truk_cmb=0
        return no_of_truk_cbm           
class ConsignmentPIs(models.Model):
    Consignment=models.ForeignKey(Consignments,related_name="consignment_pi",on_delete=models.PROTECT)
    pi=models.ForeignKey(pi_upload_models.SupplierPIs,related_name="consignment_pi",on_delete=models.PROTECT,blank=True,null=True)

    def __str__(self):
        return self.pi.pi_no

class ConsignmentFabrics(models.Model):
    Consignment=models.ForeignKey(Consignments,related_name="consignment_pi_fabric",on_delete=models.PROTECT)
    pi_fabric=models.ForeignKey(pi_upload_models.SupplierPiFabrics,related_name="consigment_fabric",on_delete=models.PROTECT,blank=True,null=True)


class ConsignmentAccessories(models.Model):
    Consignment=models.ForeignKey(Consignments,related_name="consignment_pi_accessories",on_delete=models.PROTECT)
    pi_accessories=models.ForeignKey(pi_upload_models.SupplierPIAccessories,related_name="consignment_accessories",on_delete=models.PROTECT,blank=True,null=True)


class ConsignmentSalesContracts(models.Model):
    Consignment=models.ForeignKey(Consignments,related_name="consignment_sales_contract",on_delete=models.PROTECT)
    sales_contract=models.ForeignKey(sales_contract_models.BuyerSalesContracts,related_name='con_sales_contract',on_delete=models.PROTECT,blank=True,null=True)


class ConsignmentFOCFabrics(models.Model):
    Consignment=models.ForeignKey(Consignments,related_name="consignment_foc_fabric",on_delete=models.PROTECT)
    budgeted_fabric=models.ForeignKey(fabric_models.ConsolidatedFabricBudgets,related_name="con_fabric_budget",on_delete=models.PROTECT,blank=True,null=True)
    receive_quantity=models.FloatField(blank=True,null=True,default=0)
class ConsignmentFOCAccessories(models.Model):
    Consignment=models.ForeignKey(Consignments,related_name="consignment_foc_accessories",on_delete=models.PROTECT)
    budgeted_accessories=models.ForeignKey(accessory_models.ConsolidatedAccessoryBudgets,related_name="con_accessories",on_delete=models.PROTECT,blank=True,null=True)
    receive_quantity=models.FloatField(blank=True,null=True,default=0)


class ConsignmentDocuments(models.Model):
    Consignment=models.ForeignKey(Consignments,related_name="consignment_document",on_delete=models.PROTECT)
    file=models.FileField(blank=True, null=True, upload_to ='consignment/document/')