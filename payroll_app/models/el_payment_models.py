from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models
from . import choices
from datetime import datetime 
from registration_app.models import user_models


class ELPayment(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='el_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='el_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='el_branch', on_delete=models.PROTECT)
    employee = models.ForeignKey(employee_models.Employees,related_name='employee_el',on_delete=models.PROTECT)
    year=models.IntegerField(default=None)
    month=models.CharField(max_length=150,default=None)
    created_date=models.DateField(default=datetime.now)
    created_user = models.ForeignKey(user_models.Users, related_name='el_user', on_delete=models.PROTECT,)
    designation = models.CharField(default=None,max_length=150)
    basic=models.FloatField(default=None)
    hr=models.FloatField(default=None)
    other=models.FloatField(default=None)
    gross_salary=models.FloatField(default=None)
    one_day_salary=models.FloatField(default=None)
    attendance_day=models.IntegerField(default=None)
    use_of_el=models.FloatField(default=None)
    current_year_el=models.FloatField(default=None)
    current_year_amount=models.FloatField(default=None)
    pre_year_el=models.FloatField(default=None)
    pre_year_amount=models.FloatField(default=None)
    total_el_amount=models.FloatField(default=None)
    payable_amount=models.FloatField(default=None)
    total_el=models.FloatField(default=None)
    balance_el=models.FloatField(default=None)
    salary_mode=models.BooleanField(default=False)
    class Meta:
        unique_together = ('employee', 'year',)
        
    def __str__(self):
        return str(self.employee)
    
    # def __str__(self):
    #     return str(self.employee_name)
        