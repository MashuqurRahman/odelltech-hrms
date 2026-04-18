from django.contrib import admin
from .models import permission_models
# Register your models here.
admin.site.register(permission_models.UserPermissions)
admin.site.register(permission_models.DesignationPermission)
admin.site.register(permission_models.MerchantUserPermissions)
admin.site.register(permission_models.F_ND_BUserPermissions)
admin.site.register(permission_models.OdellTechPermissions)
admin.site.register(permission_models.CommercialPermissions)


