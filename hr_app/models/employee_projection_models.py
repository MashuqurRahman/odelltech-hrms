from django.db import models
from django.core.validators import RegexValidator
from . import department_models
from datetime import date
from . import choices
from . import designation_models, attendance_device_models,working_place_models
# from attendance_app.models import working_setup_models
from . import department_models,skills_models
from django.db.models import Max
from mother_organization_app.models import sister_organization_models,mother_organization_models,branch_models
# from django.contrib.auth import get_user_model
# Users = get_user_model()
from django_resized import ResizedImageField


class EmployeeProjection(models.Model):
    department = models.ForeignKey(department_models.Departments, on_delete=models.CASCADE, related_name='projection_department',default=None)
    designation = models.ForeignKey(designation_models.Designations, on_delete=models.CASCADE, related_name='projection_designation',default=None)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='projection_id_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='projection_id_sister_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='projection_id_department_branch', on_delete=models.PROTECT)
    manpower= models.IntegerField(null=True,blank=True,default=None)
    def __str__(self):
        return str(self.department) + str(self.manpower)