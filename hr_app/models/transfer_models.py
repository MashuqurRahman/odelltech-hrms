
from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models,department_models,working_place_models
from . import choices
from attendance_app.models import working_shift_setup_models


class Transfers(models.Model):
    employee=models.ForeignKey(employee_models.Employees, on_delete=models.PROTECT, related_name='transfer_employee',default=None)
    old_leave_approver=models.ForeignKey(employee_models.Employees, on_delete=models.PROTECT, related_name='transfer_leave_approver',default=None)
    new_leave_approver=models.ForeignKey(employee_models.Employees, on_delete=models.PROTECT, related_name='transfer_leave_approver_new',default=None)
    old_designation = models.ForeignKey(designation_models.Designations, on_delete=models.PROTECT, related_name='transfer_old_designation',default=None)
    new_designation = models.ForeignKey(designation_models.Designations, on_delete=models.PROTECT, related_name='transfer_new_designation',default=None)
    old_department = models.ForeignKey(department_models.Departments, on_delete=models.PROTECT, related_name='transfer_old_designation',default=None)
    new_department = models.ForeignKey(department_models.Departments, on_delete=models.PROTECT, related_name='transfer_new_designation',default=None)
    new_gross_salary=models.IntegerField(default=None)
    previous_gross_salary=models.IntegerField(default=None)
    joining_date = models.DateField(default=None)
    old_working_place=models.ForeignKey(working_place_models.WorkingPlace,on_delete=models.PROTECT,related_name='transfer_old_working_place',null=True,blank=True)
    new_working_place=models.ForeignKey(working_place_models.WorkingPlace,on_delete=models.PROTECT,related_name='transfer_new_working_place',null=True,blank=True)
    applicable_date = models.DateField(default=None)
    old_shift=models.ForeignKey(working_shift_setup_models.WorkingShiftSetup,on_delete=models.PROTECT,related_name='transfer_old_shift',default=None)
    new_shift=models.ForeignKey(working_shift_setup_models.WorkingShiftSetup,on_delete=models.PROTECT,related_name='transfer_new_shift',default=None)
    old_over_time = models.CharField(max_length=150, choices=choices.over_time,default=None,null=True)
    new_over_time = models.CharField(max_length=150, choices=choices.over_time,default=None,null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='transfer_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='transfer_sister_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='transfer_branch', on_delete=models.PROTECT)
    new_sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='new_transfer_sister_organization_branch', on_delete=models.PROTECT,null=True,blank=True)
    new_branch = models.ForeignKey(branch_models.Branches, related_name='new_transfer_branch', on_delete=models.PROTECT,null=True,blank=True)
    class Meta:
        ordering = ['-id']

    def __str__(self):
        return str(self.employee)
        