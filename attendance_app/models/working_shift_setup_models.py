
from django.db import models

from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models

from . import choices
class WorkingShiftSetup(models.Model):
    shift_name = models.CharField(max_length=100)
    start_time = models.TimeField()
    end_time = models.TimeField()
    over_time_boundary = models.TimeField(default=None)
    intime_boundary_minute=models.IntegerField(default=0)
    full_day = models.IntegerField()
    half_day = models.IntegerField()
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='working_hour_setup_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='working_hour_setup_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='working_hour_setup_branch', on_delete=models.PROTECT)
    overtime_counting_process=models.CharField(choices=choices.overtime_counting_process,max_length=100,default='minute_wise')
    overtime_counting_mintue=models.IntegerField(default=0)
    overtime_ceiling_mintue=models.IntegerField(default=0)
    lunch_time_minute = models.IntegerField(default=60)
    lunch_start = models.TimeField(default=None)
    lunch_end = models.TimeField(default=None)
    evening_break_start = models.TimeField(default=None)
    evening_break_end = models.TimeField(default=None)
    evening_break_time_minute = models.IntegerField(default=60)
    shift_start_day = models.CharField(choices=choices.shift_start_time,max_length=100,default='present_day')
    shift_end_day = models.CharField(choices=choices.shift_end_time,max_length=100,default='present_day')
    evening_break_day = models.CharField(choices=choices.evening_break_day,max_length=100,default='present_day')
    lunch_break_day = models.CharField(choices=choices.lunch_break_day,max_length=100,default='present_day')
    attendance_mode = models.CharField(choices=choices.attendance_mode,max_length=100,default='double_punch')
    ot_mode=models.CharField(choices=choices.ot_mode,max_length=100,default='working_day')
    tiffin_bill_time = models.TimeField(default=None)
    night_bill_time = models.TimeField(default=None)
    single_punch_time= models.TimeField(default=None)
    hour_wise_mintue_counting=models.CharField(choices=choices.counting_mintue,max_length=100,default='no')
    def __str__(self):
        return self.shift_name
    


class WorkHourControllers(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='working_hour_control_setup_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='working_hour_control_setup_sister_organization', on_delete=models.PROTECT)
    branch = models.OneToOneField(branch_models.Branches, related_name='working_hour_control_setup_branch', on_delete=models.PROTECT)
    weekly_maximum_hour=models.FloatField()
    per_day_maximum_ot_hour=models.FloatField()
    per_day_minimum_ot_hour=models.FloatField()
    alert_hour=models.FloatField()
    week_start_day=models.CharField(max_length=250,choices=choices.choices_day_name,)
    week_end_day=models.CharField(max_length=250,choices=choices.choices_day_name,)
    active=models.BooleanField(default=False)

    def __str__(self):
        # return self.shift_name
        return "{} {}".format(self.branch.name_en, self.weekly_maximum_hour)
