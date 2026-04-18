from django.db import models
from hr_app.models import department_models,employee_models
from datetime import date
from django.core.validators import RegexValidator
from . import choices
from django.db.models import Max
from datetime import datetime 
from mother_organization_app.models import sister_organization_models,mother_organization_models,branch_models
from registration_app.models import user_models
from odelltech_app.models import development_planning_models, choices as c
from datetime import date, timedelta
from odelltech_app.models import development_planning_models,sprint_models


Numeric = RegexValidator(r'^[0-9]*$', 'Only number is  allowed.')
def upload_support_image_path(self,filename):
    return 'post/{}/{}'.format(self.subject, filename)

class Support(models.Model):
    subject = models.CharField(max_length=180)
    email = models.EmailField(default=None, blank=True, null=True)
    contact_no = models.CharField(max_length=30, blank=True, null=True)
    supportive_Documents = models.FileField(upload_to = upload_support_image_path,default=None,blank=True,null=True)
    support_type=models.CharField(max_length=150,choices=c.task_type_choices)
    brief_discirption = models.TextField(blank=True,null=True,default=None)
    status = models.CharField(max_length=150,choices=choices.status,default='pending')
    created_date = models.DateTimeField(null=True,blank=True)
    odelltech_comment = models.TextField(blank=True,null=True)
    expected_delivery_date= models.DateField(blank=True,null=True)
    module_name = models.ForeignKey(development_planning_models.Module, on_delete=models.PROTECT, related_name='support_module_name')
    sub_module_name = models.ForeignKey(development_planning_models.SubModule, on_delete=models.PROTECT, related_name='support_sub_module_name')
    on_behalf_of=models.ForeignKey(user_models.Users, related_name='support_on_behalf_of_employee', on_delete=models.CASCADE,null=True,blank=True)
    support_user= models.ForeignKey(user_models.Users,related_name='support_user_name',on_delete=models.CASCADE,null=True,blank=True)
    support_time = models.DateTimeField(blank=True,null=True)
    created_by= models.ForeignKey(user_models.Users,related_name='support_request_id',on_delete=models.CASCADE)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='support_mother_organization', on_delete=models.PROTECT, blank=True, null=True)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='support_sister', on_delete=models.PROTECT, blank=True, null=True)
    branch = models.ForeignKey(branch_models.Branches, related_name='support_branch', on_delete=models.PROTECT, blank=True, null=True)
    why_this_req = models.TextField(blank=True, null=True)
    class Meta:
        ordering = ['-id']

    @property
    def odelltech_id(self):
        return f"OTS-{self.id}"
    

    def __str__(self):
        return f"{self.subject}/{self.odelltech_id}"
    
    
    @property
    def development_details(self):
        
        initial_req=development_planning_models.InitialRequirements.objects.filter(support=self)
        if initial_req:
            sprint= sprint_models.SprintDevelopments.objects.filter(requirement=initial_req[0])
        else:
            sprint=None

        return{
            'initial_req':initial_req,
            'sprint':sprint ,
            'tentative_release_date': sprint[0].sprint.sprint_end_date if sprint else self.expected_delivery_date
        } 
    
class SupportDocuments(models.Model):
    support = models.ForeignKey(Support, on_delete=models.CASCADE, related_name='documents')
    document = models.FileField(upload_to='support/documets', blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Document for {self.support.subject}"