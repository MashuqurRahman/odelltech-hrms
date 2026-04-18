from django.db import models
from registration_app.models import user_models
from datetime import datetime 
from hr_app.models import employee_models

class UserHistory(models.Model):
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='%(app_label)s_%(class)s_create_by_user', blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT,related_name='%(app_label)s_%(class)s_updated_by_user',blank=True, null=True)
    created_date=models.DateField(default=datetime.now)
    updated_date = models.DateField(null=True,blank=True,)

    class Meta:
        abstract = True

class SampleSections(UserHistory):
    name = models.CharField(max_length=40)

    def __str__(self):
        return self.name
    


class SampleEmployee(UserHistory):
    employee=models.OneToOneField(employee_models.Employees,on_delete=models.PROTECT,related_name='sample_employee')
    
    def __str__(self):
        return self.employee.name_en