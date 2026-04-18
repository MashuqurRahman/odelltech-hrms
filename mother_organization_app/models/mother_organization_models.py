
from . import sister_organization_models
from . import branch_models 
from django.db import models

class MotherOrganizations(models.Model):
    name_en = models.CharField(max_length=100)
    name_bn = models.CharField(max_length=100)


    def __str__(self):
        return self.name_en
