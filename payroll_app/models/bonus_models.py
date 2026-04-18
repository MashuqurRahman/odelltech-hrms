from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models
from . import choices
from datetime import datetime 
class Bonus(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='bonus_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='bonus_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='bonus_branch', on_delete=models.PROTECT)
    employee = models.ForeignKey(employee_models.Employees,related_name='employee_bonus',on_delete=models.PROTECT)
    employee_name=models.CharField(max_length=150,default=None)
    year=models.IntegerField(default=None)
    amount = models.IntegerField(default=None,blank=True)
    bonus_type=models.CharField(max_length=150,default=None)
    night_time=models.TimeField(default=None,null=True)
    day=models.CharField(max_length=150,default=None,null=True)
    month=models.CharField(max_length=150,default=None)
    created_date=models.DateField(default=datetime.now)
    eid_name=models.CharField(max_length=150,default=None,null=True)
    process=models.CharField(max_length=150,default=None,null=True)
    which_percent=models.CharField(max_length=150,default=None,null=True,blank=True)
    how_much=models.FloatField(blank= True,null=True,default=None)
    def __str__(self):
        return str(self.employee_name)
        
   