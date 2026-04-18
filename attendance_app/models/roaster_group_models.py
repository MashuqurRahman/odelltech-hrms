from django.db import models

from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from registration_app.models import user_models
from hr_app.models import employee_models
from . import choices

class RoasterGroups(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='roaster_group_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='roaster_group_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='roaster_group_setup_branch', on_delete=models.PROTECT)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='roaster_group_create_by_user', blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT,related_name='roaster_group_updated_by_user', blank=True, null=True)
    name = models.CharField(max_length=250)

    class Meta:
        unique_together = ('branch', 'name')
        
    def __str__(self):
        return self.name
    





class EmployeeGroups(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='roaster_employee_group_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='roaster_employee_group_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='roaster_employee_group_setup_branch', on_delete=models.PROTECT)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='roaster_employee_group_create_by_user', blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT,related_name='roaster_employee_group_updated_by_user', blank=True, null=True)
    group = models.ForeignKey(RoasterGroups,on_delete=models.PROTECT,related_name='group_setup')
    employee=models.OneToOneField(employee_models.Employees,on_delete=models.PROTECT,related_name='employee_group')

    def __str__(self):
        return self.employee