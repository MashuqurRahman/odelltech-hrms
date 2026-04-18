from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import department_models
from registration_app.models import user_models
from datetime import datetime 

class UserHistory(models.Model):
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='%(app_label)s_%(class)s_create_by_user', blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT,related_name='%(app_label)s_%(class)s_updated_by_user',blank=True, null=True)
    created_date=models.DateField(default=datetime.now)
    updated_date = models.DateField(null=True,blank=True,)

    class Meta:
        abstract = True

class MerchantDepartments(UserHistory):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='merchant_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='merchant_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='merchant_department_branch', on_delete=models.PROTECT)
    department=models.ForeignKey(department_models.Departments,related_name='merchant_department',blank=True,on_delete=models.PROTECT)
    
    class Meta:
        unique_together = ('branch','department')
    
    def __str__(self):
        return str(self.branch) +' - '+ str(self.department)