from django.db import models
from . import department_models
from datetime import date
from . import choices
from . import designation_models,employee_models
from django.db.models import Max
from datetime import datetime 
from mother_organization_app.models import sister_organization_models,mother_organization_models,branch_models
from merchant_app.models import registered_department_models
from registration_app.models import user_models
from datetime import date, timedelta

class MonthlySewingProductions(registered_department_models.UserHistory):
    branch = models.ForeignKey(branch_models.Branches, related_name='monthly_production_branch', on_delete=models.PROTECT )
    targeted_qty = models.FloatField(default=0)
    production_qty = models.FloatField(default=0)
    month=models.IntegerField(choices=choices.select_month)
    year=models.IntegerField()

    @property
    def remaining_qty(self):
        return self.targeted_qty-self.production_qty
    
    class Meta:
        unique_together=('branch','month','year',)
        
