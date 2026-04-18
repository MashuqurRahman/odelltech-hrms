from django.db import models
from . import department_models
from datetime import date
from . import choices
from . import designation_models,employee_models
from django.db.models import Max
from datetime import datetime
from mother_organization_app.models import sister_organization_models,mother_organization_models,branch_models
from registration_app.models import user_models
from datetime import date, timedelta
from django.conf import settings


class UserHistory(models.Model):
    created_date = models.DateField(default=datetime.now)
    updated_date = models.DateField(blank=True, null=True)
    create_by_user = models.ForeignKey(settings.AUTH_USER_MODEL, blank=True, null=True, on_delete=models.PROTECT, related_name='%(app_label)s_%(class)s_create_by_user')
    updated_by_user = models.ForeignKey(settings.AUTH_USER_MODEL, blank=True, null=True, on_delete=models.PROTECT, related_name='%(app_label)s_%(class)s_updated_by_user')

    class Meta:
        abstract = True


class MonthlySewingProductions(UserHistory):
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
        
