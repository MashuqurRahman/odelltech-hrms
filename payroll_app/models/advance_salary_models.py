from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models
from . import choices
from datetime import datetime 


class AdvanceSalary(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='advance_salary_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='advance_salary_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='advance_salary_branch', on_delete=models.PROTECT)
    amount = models.IntegerField(default=None,blank=True)
    year=models.IntegerField(choices=choices.year_list,default=None)
    month=models.CharField(max_length=150,choices=choices.month,default=None)
    employee = models.ForeignKey(employee_models.Employees,related_name='advance_salary',on_delete=models.PROTECT)
    class Meta:
        ordering = ['-id']
        unique_together = ('employee','year','month')
