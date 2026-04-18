from django.db import models
from mother_organization_app.models import branch_models
from hr_app.models import department_models, designation_models
from . import choices

class AttendanceBonousModes(models.Model):
    branch = models.ForeignKey(branch_models.Branches, related_name='attendance_bonous_mode_branch', on_delete=models.PROTECT)
    attendance_bonous_mode = models.CharField(max_length=150, choices=choices.attendance_bonous_mode, default=None)

    def __str__(self):
        return f'{self.branch.name_en}'

class AttendanceBonusRanges(models.Model):
    branch = models.ForeignKey(AttendanceBonousModes, related_name='attendance_bonus_ranges_branch', on_delete=models.PROTECT) #bonus mode
    min_salary = models.FloatField(default=None)
    max_salary = models.FloatField(default=None)
    attendance_bonus_amount = models.FloatField(default=None)

    def __str__(self):
        return f'{self.branch.branch.name_en}'

class SalarywiseDesignition(models.Model):
    branch = models.ForeignKey(AttendanceBonousModes, related_name='salary_wise_designition_branch', on_delete=models.PROTECT)#bonus_range
    department = models.ForeignKey(department_models.Departments, related_name='salary_wise_designition_department', on_delete=models.PROTECT)
    designation = models.ForeignKey(designation_models.Designations, related_name='salary_wise_designition_designation', on_delete=models.PROTECT,default=None,blank=True,null=True)

    def __str__(self):
        return f'{self.branch.branch.name_en}'

