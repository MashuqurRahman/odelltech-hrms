
from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from . import registered_department_models
from .registered_department_models import UserHistory
from . import lot_number_models,purchase_order_models,finance_companies_models
from . import choices
class BuyerProformaInvoices(models.Model):
    issue_date = models.DateField()
    buyer_address = models.TextField()
    buyer_name=models.CharField(max_length=250)
    beneficiary=models.ForeignKey(finance_companies_models.FinanceCompanies,on_delete=models.PROTECT, related_name='finance_companies')
    
class BuyerProformaPOs(models.Model):
    proforma_invoice = models.ForeignKey(BuyerProformaInvoices, related_name = 'invoicesBuyerProformaPOs', on_delete=models.PROTECT)
    style = models.ForeignKey('Styles', related_name = 'proforma_styles', on_delete=models.PROTECT)
    po_number = models.ForeignKey('PurchaseOrders', on_delete=models.PROTECT, related_name='proforma_po_number')
    lot_number = models.ForeignKey(lot_number_models.LotNumbers,on_delete = models.PROTECT,related_name='proforma_lot_number')

    def save(self, *args, **kwargs):
        self.style = self.lot_number.purchase_number.style
        self.lot_number = self.lot_number
        super(BuyerProformaPOs, self).save(*args, **kwargs)

class BuyerProformaTermsConditions(models.Model):
    proforma_invoice = models.ForeignKey(BuyerProformaInvoices, related_name = 'terms_proforma_invoice', on_delete=models.PROTECT)
    terms = models.CharField(choices=choices.terms_conditions_choices, max_length=150)
    conditions = models.TextField()
