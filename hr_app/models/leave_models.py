from django.db import models
from . import department_models
from datetime import date
from . import choices
from . import designation_models,employee_models
from django.db.models import Max
from datetime import datetime 
from mother_organization_app.models import sister_organization_models,mother_organization_models,branch_models
from registration_app.models import user_models
from datetime import date, timedelta

class LeaveAllocations(models.Model):
    leave_type =  models.CharField(max_length=150, choices=choices.leave_types,default=None)
    department = models.ForeignKey(department_models.Departments, on_delete=models.CASCADE, related_name='leave_allocation_department',default=None)
    designation = models.ForeignKey(designation_models.Designations, on_delete=models.CASCADE, related_name='leave_allocation_designation',default=None)
    allocated=models.IntegerField(default=None)
    from_date = models.DateField(null=True)
    to_date = models.DateField(null=True)
    year = models.IntegerField(default=None)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='leave_allocation_mother_organization', on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='leave_allocation_sister', on_delete=models.PROTECT)
    branch= models.ForeignKey(branch_models.Branches, related_name='leave_allocation_branch', on_delete=models.PROTECT)

  
    class Meta:
        unique_together = ('leave_type','department','designation','from_date','to_date')
        ordering = ['-id']
       
    def __str__(self):
        return str(self.designation)


class LeaveAplications(models.Model):
    employee = models.ForeignKey(employee_models.Employees, related_name='aplications_employee', on_delete=models.CASCADE,default=True)
    leave_type =  models.CharField(max_length=150, choices=choices.leave_aplication_types,default=None)
    from_date = models.DateField(default=None)
    to_date = models.DateField(default=None)
    allocated_day=models.IntegerField(default=None)
    reason =models.TextField(default=None,blank=True)
    status = models.CharField(max_length=150,choices=choices.status,default='Pending')
    approver=models.ForeignKey(employee_models.Employees,related_name='aplications_approver_employee',on_delete=models.CASCADE,default=True)
    comment =models.TextField(default='comment',blank=True)
    application_date=models.DateField(default=datetime.now)
    work_handover=models.ForeignKey(employee_models.Employees, related_name='work_handover_employee', on_delete=models.CASCADE,null=True,blank=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='leave_aplication_mother_organization', on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='leave_aplication_sister', on_delete=models.PROTECT)
    branch= models.ForeignKey(branch_models.Branches, related_name='leave_aplication_branch', on_delete=models.PROTECT)
    application_user=models.ForeignKey(user_models.Users,related_name='application_user_name',on_delete=models.CASCADE,default=None)
    approved_by=models.CharField(max_length=100,default='Not Approved')
    date_range=models.TextField(max_length=100,default=None)
    class Meta:
       
        ordering = ['-id']
        unique_together = ('employee','from_date', 'to_date',)
       
    def __str__(self):
        return str(self.employee)
    
    def save(self,*args,**kwargs):
        

        start_date =self.from_date
        end_date = self.to_date  # perhaps date.now()

        delta = end_date - start_date   # returns timedelta
        temp=''
        for i in range(delta.days + 1):
            day = start_date + timedelta(days=i)
            # print(str(day))
            day=day.strftime('%Y-%m-%d')
            temp+=day
            temp+=','
        print(temp)
        self.date_range=temp
        self.allocated_day = int((self.to_date-self.from_date).days)+1
        super(LeaveAplications,self).save(*args,**kwargs)



class EranLeave(models.Model):
    employee = models.ForeignKey(employee_models.Employees, on_delete=models.CASCADE, related_name='el_employee',default=None)
    previous_year_balance=models.FloatField(default=None)
    after_payment_balance=models.FloatField(default=None,blank=True,null=True)
    previous_year_present=models.IntegerField(default=0)
    current_year_present=models.IntegerField(default=0)
    current_year_balance=models.FloatField(default=None,blank=True,null=True)
    total_balance=models.FloatField(default=None,blank=True,null=True)
    last_updated_date = models.DateField(default=None,blank=True,null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='el_leave_mother_organization', on_delete=models.PROTECT)
    designation = models.ForeignKey(designation_models.Designations, on_delete=models.CASCADE, related_name='el_designation',default=None,blank=True,null=True)
    basic=models.IntegerField(default=None,blank=True,null=True)
    hr=models.IntegerField(default=None,blank=True,null=True)
    other=models.IntegerField(default=None,blank=True,null=True)
    gross_salary=models.IntegerField(default=None,blank=True,null=True)
    one_day_salary=models.IntegerField(default=None,blank=True,null=True)
    use_of_el=models.IntegerField(default=0)
    previous_year_amount=models.FloatField(default=None,blank=True,null=True)
    current_year_amount=models.FloatField(default=None,blank=True,null=True)
    total_amount=models.FloatField(default=None,blank=True,null=True)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='el_leave_sister', on_delete=models.PROTECT)
    branch= models.ForeignKey(branch_models.Branches, related_name='el_leave_branch', on_delete=models.PROTECT)
    def __str__(self):
        return str(self.employee)