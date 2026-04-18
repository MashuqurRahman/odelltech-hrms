from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models,department_models,working_place_models
from . import choices
from attendance_app.models import working_shift_setup_models

class SalaryRules(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='salary_rules_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='salary_rules_sister_organization_branch', on_delete=models.PROTECT)
    branch = models.OneToOneField(branch_models.Branches, related_name='salary_rules_branch', on_delete=models.PROTECT)
    on_which_penalty_permanent=models.CharField(max_length=40,choices=choices.which_percent)
    on_which_penalty_provision=models.CharField(max_length=40,choices=choices.which_percent)
    grace_period_time= models.IntegerField()
    grace_period_day= models.IntegerField()
    stamp= models.IntegerField()
    deduction_process= models.CharField(max_length=40,choices=choices.deduction_process)
    time_based_remuneration= models.BooleanField()
    def __str__(self):
        return f"{self.branch.name} Salary Rule"