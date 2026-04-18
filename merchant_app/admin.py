from django.contrib import admin
from merchant_app.models import accessory_unit_models, finance_companies_models, fabric_unit_models,procurement_models, terms_condition_models, budget_models, supplier_models, accessory_models,quotations_models,fabric_models,buyer_info_models

# Register your models here.
class AccessoryUnitsAdmin(admin.ModelAdmin):
    search_fields = ['type__type']
    
admin.site.register(accessory_unit_models.AccessoryUnitTypes)
admin.site.register(accessory_unit_models.AccessoryUnits,AccessoryUnitsAdmin)
admin.site.register(accessory_unit_models.GlobalUnits)
admin.site.register(accessory_unit_models.GlobalConversion)
admin.site.register(finance_companies_models.FinanceCompanies)
admin.site.register(fabric_unit_models.FabricUnits)
admin.site.register(fabric_unit_models.FabricUnitConversion)
admin.site.register(procurement_models.CompanyAddress)
# admin.site.register(procurement_models.Currancyrates)
admin.site.register(terms_condition_models.PaymentTerms)
admin.site.register(budget_models.CMPTW_Materials)
admin.site.register(supplier_models.Suppliers)
admin.site.register(accessory_models.AccesoriesMaterials)
admin.site.register(accessory_models.ConsolidatedAccessoryBudgets)
admin.site.register(quotations_models.QuotationAccesories)
admin.site.register(fabric_models.FabricApplications)
admin.site.register(fabric_models.FabricCategories)
admin.site.register(accessory_models.Accesories)
admin.site.register(buyer_info_models.BuyerBanks)


