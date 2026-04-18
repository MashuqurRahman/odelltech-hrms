from django.contrib import admin
from .models import beneficiary_companies, back_to_back_models, advance_payment_receiving_models
# Register your models here.
admin.site.register(beneficiary_companies.F_nb_B_BeneficiaryCompanies)
admin.site.register(back_to_back_models.BTBLCAmendments)

