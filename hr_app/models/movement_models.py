from django.db import models
from django.core.validators import RegexValidator
from . import employee_models
from . import choices
import datetime
from mother_organization_app.models import sister_organization_models,mother_organization_models,branch_models

from registration_app.models import user_models
class Movements(models.Model):
    employee = models.ForeignKey(employee_models.Employees, related_name='movement_employee', on_delete=models.CASCADE,default=True,blank=True)
    intime = models.DateTimeField(default=None)
    outtime = models.DateTimeField(default=None)
    destination =models.TextField(default=None,blank=True)
    reason =models.TextField(default=None,blank=True)
    status = models.CharField(max_length=150,choices=choices.status,default='Pending')
    approver=models.ForeignKey(employee_models.Employees,related_name='movement_approver',on_delete=models.CASCADE,default=True,blank=True)
    comment =models.TextField(default=None,blank=True,null=True)
    transport= models.CharField(max_length=150,choices=choices.transport,default=None,blank=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='movement_mother_organization', on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='movement_sister', on_delete=models.PROTECT)
    branch= models.ForeignKey(branch_models.Branches, related_name='movement_branch', on_delete=models.PROTECT)
    application_user=models.ForeignKey(user_models.Users,related_name='movement_application_user_name',on_delete=models.CASCADE,default=None)
    approved_by=models.CharField(max_length=100,default='Not Approved')
    attendance_status = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-id']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['approver']),
            models.Index(fields=['mother_organization', 'sister_organization', 'branch']),
            models.Index(fields=['status', 'approver']),
            models.Index(fields=['employee']),
        ]
       
    def __str__(self):
        return str(self.employee)