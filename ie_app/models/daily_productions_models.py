from django.db import models
from . import choices
from ..models import line_plans_models

class DailyProductions(models.Model):
    line = models.ForeignKey(line_plans_models.PlannedLines, on_delete=models.PROTECT, related_name='daily_productions_plan')
    qc = models.CharField(max_length=100, choices=choices.qc_choices)
    hour = models.CharField(max_length=100, choices=choices.hour_choicess)
    finished_goods = models.IntegerField()
    finished_goods_unit = models.CharField(max_length=100, choices=choices.qc_unit_choicess)
    defected = models.IntegerField()
    defected_unit = models.CharField(max_length=100, choices=choices.qc_unit_choicess)
    rejected = models.IntegerField()
    rejected_unit = models.CharField(max_length=100, choices=choices.qc_unit_choicess)
    date = models.DateField()

    def __str__(self):
        return str(self.line)