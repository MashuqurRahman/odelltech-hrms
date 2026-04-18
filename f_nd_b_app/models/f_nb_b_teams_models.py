from django.db import models
from hr_app.models import department_models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from accounts_app.models import f_nd_b_user_models,organization_models
from datetime import datetime 
from merchant_app.models import budget_models
from f_nd_b_app.models import files_models
from . import choices
from merchant_app.models import lot_number_models,purchase_order_models,style_models,fabric_models,supplier_models,terms_condition_models,procurement_models,fabric_unit_models
from django.db.models import Sum
from ..middleware.f_nd_b_middleware import get_current_request

class F_nb_B_Teams(files_models.F_nd_B_UserHistory):
    name=models.CharField(max_length=150)
    short_name=models.CharField(max_length=150)
    branch=models.ForeignKey(organization_models.Accounts_Branches,on_delete=models.PROTECT,related_name='%(app_label)s_%(class)s_branch',blank=True, null=True)
    department = models.ForeignKey(organization_models.Accounts_Departments, on_delete=models.CASCADE, related_name='f_nd_b_teams_department')
    def __str__(self):
        return str(self.name)
    class Meta:
        unique_together=('name','department','branch','short_name')

class F_nb_B_TeamUsers(files_models.F_nd_B_UserHistory):
    team=models.ForeignKey(F_nb_B_Teams,on_delete=models.PROTECT,related_name='f_nd_b_team')
    user=models.OneToOneField(user_models.Users,on_delete=models.PROTECT,related_name='f_nd_b_team_user')
    user_role=models.CharField(max_length=150,choices=choices.user_role,)
    
    def __str__(self):
        return str(self.name)
    
    def save(self, *args, **kwargs):
        request =  get_current_request()
        if self.pk is None:
            self.create_by_user = request.user
        else:
            self.updated_by_user = request.user

        super(F_nb_B_TeamUsers, self).save(*args, **kwargs)
    


class F_nb_B_ManagementUsers(files_models.F_nd_B_UserHistory):
    user=models.ForeignKey(user_models.Users,on_delete=models.PROTECT,related_name='f_nd_b_management_user')
    email=models.EmailField()
    whatsapp=models.CharField(max_length=150,)
    def __str__(self):
        return str(self.user)
    