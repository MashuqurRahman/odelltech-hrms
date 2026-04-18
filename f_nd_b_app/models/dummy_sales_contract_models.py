from django.db import models
from hr_app.models import department_models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from accounts_app.models import f_nd_b_user_models,organization_models
from datetime import datetime 
from merchant_app.models import budget_models
from . import files_models, choices
from django.db.models import Sum
from merchant_app.models import supplier_models,terms_condition_models



class DummySalesContracts(files_models.F_nd_B_UserHistory):
    contract_no = models.CharField(max_length=150)
    file= models.ForeignKey(files_models.Files, related_name='dummy_contract_file', on_delete=models.CASCADE)
    team = models.CharField(default='Finance and Banking Team', max_length=150)
    remarks = models.CharField(max_length=150)
    

    @property
    def contract_value(self):
        contract_price = GarmentInformations.objects.filter(dummy_contract=self).aggregate(Sum('total_price'))['total_price__sum'] or 0
        return contract_price
class DummyContractDetails(files_models.F_nd_B_UserHistory):
    dummy_contract = models.ForeignKey(DummySalesContracts, related_name='dummy_contract_details', on_delete=models.CASCADE)
    info_head = models.CharField(max_length=150, blank=True, null=True)
    info_details = models.CharField(max_length=150, blank=True, null=True)

class GarmentInformations(files_models.F_nd_B_UserHistory):
    dummy_contract = models.ForeignKey(DummySalesContracts, related_name='dummy_contract_gmt_information',on_delete=models.CASCADE)
    style_no = models.CharField(max_length=150)
    buyer = models.CharField(max_length=150)
    stylle_details = models.CharField(max_length=150)
    material_type = models.CharField(max_length=150, choices= choices.material_type_choices)
    material_description = models.CharField(max_length=150)
    gmt_qty = models.IntegerField()
    unit = models.CharField(max_length=150)
    price_pc = models.FloatField()
    total_price = models.FloatField()
    delivery_date = models.DateField()
    price_mode = models.CharField(max_length=150, choices=choices.price_mode_choices)

    



class DummyContractShipments(files_models.F_nd_B_UserHistory):
    dummy_contract = models.ForeignKey(DummySalesContracts, related_name='dummy_contract_shipment_details',on_delete=models.CASCADE)
    info_head = models.CharField(max_length=150)
    info_details = models.CharField(max_length=150)
    




class DummyBTBs(files_models.F_nd_B_UserHistory):
    file = models.ForeignKey(files_models.Files, related_name='dummy_btb_files', on_delete=models.PROTECT)
    dummy_contract = models.ForeignKey(DummySalesContracts, related_name='dummy_contract_btb',on_delete=models.CASCADE)
    good_description = models.CharField(max_length=150)
    supplier = models.ForeignKey(supplier_models.Suppliers, on_delete=models.PROTECT, related_name='dummy_btb_suppliers')
    tenor = models.ForeignKey(terms_condition_models.PaymentTerms, related_name='dummy_btb_tenor', on_delete=models.PROTECT)
    lc_no = models.CharField(max_length=150)
    lc_date = models.DateField()


    def save(self, *args, **kwargs):
        self.file = self.dummy_contract.file
        super(DummyBTBs, self).save(*args, **kwargs)


    @property
    def total_value(self):
        value = DummyBTBAmendments.objects.filter(dummy_btb=self).aggregate(Sum('value'))['value__sum'] or 0
        return value



class DummyBTBAmendments(files_models.F_nd_B_UserHistory):
    dummy_btb = models.ForeignKey(DummyBTBs, related_name='dummy_btb_amendment', on_delete=models.CASCADE)
    value = models.FloatField()





