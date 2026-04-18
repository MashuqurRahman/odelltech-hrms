from django.db import models
from registration_app.models import user_models
from odelltech_app.models import choices
from django.utils import timezone
from datetime import timedelta
from . import development_planning_models

class AllyBRS(models.Model):
    module = models.ForeignKey(development_planning_models.Module,on_delete=models.PROTECT,related_name="BRS_Module")
    sub_module = models.OneToOneField(development_planning_models.SubModule,on_delete=models.PROTECT,related_name="BRS_SubModule")
    master_brs = models.TextField()
    created_by = models.ForeignKey(user_models.Users, related_name='brs_created_user', blank=True, null=True,on_delete=models.PROTECT)
    updated_by = models.ForeignKey(user_models.Users, related_name='brs_updated_user', blank=True, null=True,on_delete=models.PROTECT)

    