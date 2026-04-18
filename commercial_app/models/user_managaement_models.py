from django.db import models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from django.db.models import Sum
from odell_hrm_project import global_choices
from registration_app.models import user_models
from ..models import module_models


class CommercialUsers(models.Model):
    role=models.CharField(max_length=200,choices=global_choices.commercial_user_role)
    module=models.ForeignKey(module_models.ModuleEnlistment,related_name="commercial_user",on_delete=models.PROTECT)
    user=models.ForeignKey(user_models.Users,related_name="commercial_user_create",on_delete=models.PROTECT)
    class Meta:
        ordering = ['-id']
        unique_together = ('role','module','user')
    def __str__(self):
        return ('User : {} Module : {}  Role: {}'.format(self.user,self.module,self.role))


    