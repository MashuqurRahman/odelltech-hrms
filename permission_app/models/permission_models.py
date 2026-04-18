from django.db import models
from registration_app.models import user_models
from hr_app.models import department_models, designation_models
from . import choicess

class UserPermissions(models.Model):
    user=models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='user_permission',default=None)
    permission = models.CharField(max_length=50, choices=choicess.permissions_choices)
    class Meta:
        unique_together = ('user','permission')

    def __str__(self):
        return str('{}  : Permission {}'.format(self.user ,self.permission))

class DesignationPermission(models.Model):
    # department=models.ForeignKey(department_models.Departments,on_delete=models.PROTECT,related_name='permission_departement',default=None)
    designation=models.ForeignKey(designation_models.Designations,on_delete=models.PROTECT,related_name='permission_designation',default=None)
    permission = models.CharField(max_length=50, choices=choicess.permissions_choices)
    
    class Meta:
        unique_together = ('designation','permission')

    def __str__(self):
        return str('{} {}'.format(self.designation, self.permission))
    

class MerchantUserPermissions(models.Model):
    user=models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='user_permission_merchant')
    permission = models.CharField(max_length=50, choices=choicess.merchant_permissions_choices)
    class Meta:
        unique_together = ('user','permission')

    def __str__(self):
        return str('{}  : Permission {}'.format(self.user ,self.permission))
class F_ND_BUserPermissions(models.Model):
    user=models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='user_permission_f_nd_b')
    permission = models.CharField(max_length=50, choices=choicess.f_nd_b_permissions_choices)
    class Meta:
        unique_together = ('user','permission')

    def __str__(self):
        return str('{}  : Permission {}'.format(self.user ,self.permission))
    
class OdellTechPermissions(models.Model):
    user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='odelltech_user_permission')
    permission = models.CharField(max_length=100, choices=choicess.odelltech_permission_choices)

    def __str__(self):
        return str('{}  : Permission {}'.format(self.user ,self.permission))
    
class CommercialPermissions(models.Model):
    user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='commercial_user_permission')
    permission = models.CharField(max_length=100, choices=choicess.commercial_permission_choices)

    def __str__(self):
        return str('{}  : Permission {}'.format(self.user ,self.permission))