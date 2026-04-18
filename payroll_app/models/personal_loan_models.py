from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models
from . import choices
from datetime import datetime 


class PersonalLoans(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='personal_loan_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='personal_loan_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='personal_loan_branch', on_delete=models.PROTECT)
    employee=models.ForeignKey(employee_models.Employees, on_delete=models.PROTECT, related_name='personal_loan_employee',default=None)
    amount = models.IntegerField(default=None,blank=True)
    year=models.IntegerField(choices=choices.year_list,default=None)

    def __str__(self):
        # return "Name : {} Branch :{}".format(self.employee,self.branch)
        return str(self.employee)

class PersonalLoanInstallment(models.Model):
    employee=models.ForeignKey(PersonalLoans,related_name='personal_loan_employee_installment', on_delete=models.PROTECT,blank=True,default=None)
    amount = models.IntegerField(default=None,blank=True)
    year=models.IntegerField(choices=choices.year_list,default=None)
    month=models.CharField(max_length=150,choices=choices.month,default=None)
    class Meta:
        ordering = ['-id']
        unique_together = ('employee','year','month')
