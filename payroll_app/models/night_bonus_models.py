from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models
from . import choices
from datetime import datetime 
from registration_app.models import user_models
from attendance_app.models import attendance_log_models
class NightBill(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='night_bill_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='night_bill_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='night_bill_branch', on_delete=models.PROTECT)
    employee = models.ForeignKey(employee_models.Employees,related_name='employee_night_bill',on_delete=models.PROTECT)
    log=models.ForeignKey(attendance_log_models.AttendanceLogs,related_name='log_night_bill',on_delete=models.PROTECT)
    night_time=models.TimeField(default=None,null=True)
    out_time=models.TimeField(default=None,null=True)
    night_rate=models.IntegerField(default=0,null=True)
    date = models.DateField()
    created_user = models.ForeignKey(user_models.Users, related_name='night_bill_user', on_delete=models.PROTECT,)
    class Meta:
        ordering = ['-id']
        unique_together=('log','date')
    def __str__(self):
        return str(self.employee)
        
   