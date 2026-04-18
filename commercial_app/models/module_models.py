from django.db import models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from django.db.models import Sum
from odell_hrm_project import global_choices



class ModuleEnlistment(models.Model):
    module=models.CharField(max_length=200,choices=global_choices.commercial_module, unique=True)
    color=models.CharField(max_length=200)
    
    class Meta:
        ordering = ['-id']

    def __str__(self):
        return (self.module)
    