
from django.contrib.auth.models import AbstractUser
from django.db import models
from . import choices
import importlib
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
# from accounts_app.models import organization_models

def user_directory_path(instance, filename): 
    return 'user_{0}/{1}'.format(instance.id, filename) 
class Users(AbstractUser):
    user_type = models.CharField(choices=choices.user_admin,blank=True,null=True, max_length=100)
    marchant_user_type = models.CharField(choices=choices.marchant_user,default='merchant_not_user', max_length=100)
    sample_user_type = models.CharField(choices=choices.sample_user_type,default='sample_not_user', max_length=100)
    #finance_and_banking_user_type = models.CharField(choices=choices.finance_and_banking_user,default='finance_and_banking_not_user', max_length=100)
    account_user_type = models.BooleanField(default=False)
    commercial_user_type = models.BooleanField(default=False)
    special_users= models.BooleanField(default=False)
    ie_support_user= models.BooleanField(default=False)
    marchant_special_users= models.BooleanField(default=False)
    ie_users= models.BooleanField(default=False)
    central_management_user= models.BooleanField(default=False)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='mother_organization',blank=True,null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='sister_organization',blank=True,null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='branch',blank=True,null=True, on_delete=models.PROTECT)
    user_mode=models.CharField(choices=choices.user_mode,default='regular_mode', max_length=100)
    support_user_type=models.CharField(choices=choices.support_user_mode,blank=True,null=True, max_length=100,default='regular_mode')
    signature= models.ImageField(upload_to = user_directory_path,blank=True,null=True)
    image = models.ImageField(upload_to=user_directory_path, blank=True, null=True)
    odelltech_user= models.BooleanField(default=False)
    def save(self, *args, **kwargs):
        
        if self.is_superuser == True:
            self.marchant_user_type='user'
            self.sample_user_type ='user'
            # self.finance_and_banking_user_type ='user'
        
        # if self.user_type == "Mother_Organization_admin":
        #     self.marchant_user_type='merchant_mother_admin'
        #     # self.finance_and_banking_user_type = 'finance_and_banking_mother_admin'
     
        #     # self.sample_user_type ='sample_mother_admin'
        
        # if self.user_type == "Sister_Organization_admin":
        #     self.marchant_user_type='merchant_sister_admin'
        #     # self.finance_and_banking_user_type='finance_and_banking_sister_admin'
     
        #     self.sample_user_type ='sample_sister_admin'
        
        super(Users, self).save(*args, **kwargs)
    

    @property
    def employee(self):
        try:
            #employee = importlib.import_module('hr_app.models.employee_models').Employees.objects.get(user=self).name_en
            employee = importlib.import_module('hr_app.models.employee_models').Employees.objects.get(user=self)
        except:
            employee = self
        
        return employee
    
    @property
    def profile_picture(self):
        if self.employee == self:
            return self
        else:
            return self.employee

    @property 
    def merchant_permissions(self):
        permission_list = []
        user_permissions =importlib.import_module('permission_app.models.permission_models').MerchantUserPermissions.objects.filter(user=self)
        for perm in user_permissions:
            permission_list.append(perm.permission)
        return list(set(permission_list)) 
    @property
    def f_nd_b_permissions(self):
        permission_list = []
        user_permissions =importlib.import_module('permission_app.models.permission_models').F_ND_BUserPermissions.objects.filter(user=self)
        for perm in user_permissions:
            permission_list.append(perm.permission)
        return list(set(permission_list)) 
    
    @property
    def odelltech_permissions(self):
        permission_list = []
        user_permissions = importlib.import_module('permission_app.models.permission_models').OdellTechPermissions.objects.filter(user=self)
        for perm in user_permissions:
            permission_list.append(perm.permission)
        return list(set(permission_list)) 
    
    @property
    def commercial_permissions(self):
        permission_list = []
        commercial_user_permissions = importlib.import_module('permission_app.models.permission_models').CommercialPermissions.objects.filter(user=self)
        print("test", commercial_user_permissions)
        for temp in commercial_user_permissions:
            permission_list.append(temp.permission)
        return list(set(permission_list))
    @property
    def hrm_permissions(self):
        permission_list = []
        hrm_user_permissions = importlib.import_module('permission_app.models.permission_models').UserPermissions.objects.filter(user=self)
        # print("test", hrm_user_permissions)
        for temp in hrm_user_permissions:
            permission_list.append(temp.permission)
        return list(set(permission_list))

class UserModes(models.Model):
    user=models.ForeignKey(Users, on_delete=models.PROTECT, related_name = 'buyer_mode_user', blank=True)
    max_ot_hour=models.IntegerField(null=True,blank=True,default=None)
    holiday_ot=models.BooleanField()
    ot_proces=models.CharField(choices=choices.ot_proces,blank=True,null=True, max_length=100)
    max_ot_perday_minute=models.IntegerField(null=True,blank=True,default=None)
    
class ManagementUsers(models.Model):
    user=models.OneToOneField(Users, on_delete=models.PROTECT, related_name = 'management_user', blank=True)

class SpecialUserRoles(models.Model):
    user=models.ForeignKey(Users, on_delete=models.PROTECT, related_name = 'special_user',)
    module=models.CharField(choices=choices.module,max_length=100)
    role=models.CharField(choices=choices.user_role,max_length=100)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='special_usermother_organization',blank=True,null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='special_usersister_organization',blank=True,null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='special_userbranch',blank=True,null=True, on_delete=models.PROTECT)
