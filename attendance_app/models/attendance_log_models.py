from django.db import models
from registration_app.models import user_models
from hr_app.models import employee_models
from attendance_app.models import working_shift_setup_models
from . import choices
from ..models import attendance_divice_log_models
from django.db.models import Max
import datetime
from attendance_app.models import working_shift_setup_models
import random
from datetime import timedelta
import pytz
utc = pytz.UTC
class AttendanceLogs(models.Model):
    employee = models.ForeignKey(employee_models.Employees, on_delete=models.PROTECT, related_name='attendance_log_employeee', null=True)
    shift = models.ForeignKey("WorkingShiftSetup", on_delete=models.PROTECT, related_name='attendance_shift', null=True)
    biometric_id = models.CharField(max_length=120, blank=True, null=True, default=None)
    device_id = models.CharField(max_length=150,null=True,blank=True)
    in_time = models.DateTimeField()
    out_time = models.DateTimeField()
    actual_in_time = models.DateTimeField(default=None)
    actual_out_time = models.DateTimeField(default=None)
    date = models.DateField()
    created_by = models.CharField(max_length=100)
    updated_by = models.CharField(max_length=100)
    input_method = models.CharField(max_length=100, choices=choices.input_method)
    previous_in_time = models.DateTimeField(default=None,null=True,blank=True)
    previous_out_time = models.DateTimeField(default=None,null=True,blank=True)
    log_deleted = models.BooleanField(default= False, null=True, blank= True)
    night_ot_deducat=models.IntegerField(default=0,null=True,blank=True)
    final_out_time= models.DateTimeField(null=True)
    working_hour_controled= models.BooleanField(default= False, null=True, blank= True)
    # extra_punch=models.TextField(default=None,null=True,)
    class Meta:
        unique_together = ('date', 'employee','log_deleted')
        
    def save(self, *args, **kwargs):

        self.actual_in_time = self.in_time
        self.actual_out_time = self.out_time
        
            
        super(AttendanceLogs, self).save(*args, **kwargs)
        

      
      


      
class EmployeePunchList(models.Model):
    employee=models.ForeignKey(employee_models.Employees,related_name='employee_punch_list',blank=True,null=True,on_delete=models.SET_NULL)
    biometric_id = models.CharField(max_length=120,)
    punch_time=models.DateTimeField()
    class Meta:
        unique_together = ('employee', 'punch_time',)

class ChangeAttendanceLogs(models.Model):
    employee = models.ForeignKey(employee_models.Employees, on_delete=models.PROTECT, related_name='attendance_log_employeee_change', null=True)
    shift = models.ForeignKey("WorkingShiftSetup", on_delete=models.PROTECT, related_name='attendance_shift_change', null=True)
    biometric_id = models.CharField(max_length=120, blank=True, null=True, default=None)
    device_id = models.CharField(max_length=150,null=True,blank=True)
    in_time = models.DateTimeField()
    out_time = models.DateTimeField()
    actual_in_time = models.DateTimeField(default=None)
    actual_out_time = models.DateTimeField(default=None)
    date = models.DateField()
    created_by = models.CharField(max_length=100)
    updated_by = models.CharField(max_length=100)
    input_method = models.CharField(max_length=100, choices=choices.input_method)
    previous_in_time = models.DateTimeField(default=None,null=True,blank=True)
    previous_out_time = models.DateTimeField(default=None,null=True,blank=True)
    log_deleted = models.BooleanField(default= False, null=True, blank= True)
    night_ot_deducat=models.IntegerField(default=0,null=True,blank=True)
    final_out_time= models.DateTimeField(null=True)