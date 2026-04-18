from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models
from . import choices
from datetime import datetime 
from registration_app.models import user_models


class FinalSettlemnt(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='settlement_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='settlement_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='settlement_branch', on_delete=models.PROTECT)
    employee = models.ForeignKey(employee_models.Employees,related_name='employee_settlement',on_delete=models.PROTECT)
    total_amount = models.IntegerField(default=0,blank=True)
    el_amount=models.IntegerField(default=0,blank=True)
    Termination_benefits=models.IntegerField(default=0,blank=True)
    due_amount=models.IntegerField(default=0,blank=True)
    stamp_amount=models.IntegerField(default=0,blank=True)
    late_Termination_planty=models.IntegerField(default=0,blank=True)
    with_late_Termination_planty=models.IntegerField(default=0,blank=True)
    el_amount_addvance=models.IntegerField(default=0,blank=True)
    total_el=models.FloatField(default=0,blank=True)
    gross=models.IntegerField(default=None)
    basic_salary=models.IntegerField(default=None)
    house_rent=models.IntegerField(default=None)
    food=models.IntegerField(default=None)
    medical=models.IntegerField(default=None)
    convance=models.IntegerField(default=None)
    month=models.CharField(max_length=150,default=None)
    year=models.IntegerField(default=None)
    service_length=models.TextField(default=0,blank=True)
    created_date=models.DateField(default=datetime.now)
    created_user = models.ForeignKey(user_models.Users, related_name='increment_settlement', on_delete=models.PROTECT,)
    # def __str__(self):
    #     return str(self.employee_name)
        
    class Meta:
        ordering = ['-id']
        unique_together = ('employee','branch')

    def save(self, *args, **kwargs):
        self.total_amount=self.with_late_Termination_planty - self.late_Termination_planty
            
        super(FinalSettlemnt, self).save(*args, **kwargs)