from django.db import models
from ..models import loading_plans_models, line_list_models
from . import choices
class LinePlannings(models.Model):
    plan = models.ForeignKey(loading_plans_models.LoadingPlans, on_delete=models.PROTECT, related_name='line_plannings_plan')
    per_bundle_pcs = models.IntegerField()
    last_bundle_pcs = models.IntegerField()
    plan_start_date = models.DateField()
    plan_end_date = models.DateField()

    def __str__(self):
        return str(self.plan)
    
    @property
    def plans(self):
        plan = PlannedLines.objects.filter(plan=self)
        return plan
    
    @property
    def lineQCPlan(self):
        qc_plan = LineQCs.objects.filter(plan=self)
        return qc_plan

class PlannedLines(models.Model):
    plan = models.ForeignKey(LinePlannings, on_delete=models.CASCADE, related_name='planned_lines_plan')
    line = models.ForeignKey(line_list_models.Line, on_delete=models.CASCADE, related_name='planned_lines_line')

    def __str__(self):
        return str(self.line)

class LineQCs(models.Model):
    plan = models.ForeignKey(LinePlannings, on_delete=models.CASCADE, related_name='line_qcs_plan')
    qc = models.CharField(max_length=100, choices=choices.qc_choices)
    target = models.IntegerField()
    unit = models.CharField(max_length=100, choices=choices.qc_unit_choicess)

    def __str__(self):
        return f"{self.qc} - {self.unit}"

    