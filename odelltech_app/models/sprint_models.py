from django.db import models
from registration_app.models import user_models
from odelltech_app.models import choices
from django.utils import timezone
from datetime import timedelta
from . import development_planning_models
from datetime import date

class OdelltechSprints(models.Model):
    sprint_start_date = models.DateField(unique=True)
    sprint_end_date = models.DateField(unique=True)
    per_day_cost = models.FloatField()
    
    def __str__(self):
        return "OTSP-{} Start-{}/End-{}".format(self.id,self.sprint_start_date,self.sprint_end_date)

    @property
    def total_days(self):
        delta =  self.sprint_end_date -self. sprint_start_date 
        number_of_days = delta.days
        return number_of_days
    
    @property
    def total_cost(self):
        return self.total_days*self.per_day_cost


class SprintDevelopments(models.Model):
    sprint=models.ForeignKey(OdelltechSprints,related_name='sprint_dev', on_delete=models.CASCADE )
    requirement = models.ForeignKey(development_planning_models.InitialRequirements, related_name='sprint_initial_req', on_delete=models.PROTECT)

class OdellTechPerdayCost(models.Model):
    cost = models.FloatField()
