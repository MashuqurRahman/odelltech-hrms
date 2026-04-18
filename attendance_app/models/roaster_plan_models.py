from django.db import models

from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from registration_app.models import user_models
from hr_app.models import employee_models
from . import choices
from ..models import working_shift_setup_models,roaster_group_models

class RoastingPlans(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='roaster_plan_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='roaster_plan_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='roaster_plan_setup_branch', on_delete=models.PROTECT)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='roaster_plan_create_by_user', blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT,related_name='roaster_plan_updated_by_user', blank=True, null=True)
    date=models.DateField()
    group=models.ForeignKey(roaster_group_models.RoasterGroups,on_delete=models.PROTECT,related_name='roaster_plan')
    shift =models.ForeignKey(working_shift_setup_models.WorkingShiftSetup, on_delete=models.PROTECT, related_name ='roaster_working_shift_setup_plan')
    holiday_reason=models.CharField(max_length=250,blank=True,null=True)
    type=models.CharField(max_length=250,blank=True,null=True,choices=choices.duty_type,)

    class Meta:
        unique_together = ('group', 'date')
        
    def __str__(self):
        return self.group.name
    
class EmployeeGroupHistories(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='roaster_plan_histories_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='roaster_plan_histories_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='roaster_plan_histories_setup_branch', on_delete=models.PROTECT)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='roaster_plan_histories_create_by_user', blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT,related_name='roaster_plan_histories_updated_by_user', blank=True, null=True)
    date=models.DateField()
    employee=models.ForeignKey(employee_models.Employees,on_delete=models.PROTECT,related_name='roaster_plan_employee')
    group=models.ForeignKey(roaster_group_models.RoasterGroups,on_delete=models.PROTECT,related_name='roaster_plan_histories')
    group_plan =models.ForeignKey(RoastingPlans, on_delete=models.CASCADE, related_name ='roaster_group_plan')

    class Meta:
        unique_together = ('employee', 'date')
    def __str__(self):
        return self.group.name