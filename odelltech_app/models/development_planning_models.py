from django.db import models
from registration_app.models import user_models
from odelltech_app.models import choices
from support.models import support_models
from django.utils import timezone
from datetime import timedelta
from datetime import date
class Module(models.Model):
    module=models.CharField(max_length=200)
    def __str__(self):
        return self.module
    
class SubModule(models.Model):
    module=models.ForeignKey(Module,on_delete=models.PROTECT,related_name="sub_module")
    sub_module=models.CharField(max_length=200)
    def __str__(self):
        return self.sub_module
    
class DevelopmentPlannings(models.Model):
    
    dev_start_date = models.DateField(blank=True, null=True)
    dev_end_date = models.DateField(blank=True, null=True)
    tentitive_release_date = models.DateField()
    actual_release_date = models.DateField(blank=True, null=True)
    delivery_message = models.TextField(blank=True, null=True)
    git_branch = models.CharField(max_length=250, blank=True, null=True)
    task_status = models.CharField(choices=choices.task_choices, max_length=200, default="open")
    created_by = models.CharField(blank=True, null=True, max_length=200)
    updated_by = models.CharField(blank=True, null=True, max_length=200)

    def __str__(self):
        return f"Code: {self.id}"
    


                
            
            
            
    @property
    def running_dev(self):
        today = timezone.now().date()
        if self.dev_start_date and self.dev_end_date:
            if self.dev_start_date <= today <= self.dev_end_date:
                return "Yes"
        return "No"
   
    
    @property
    def check_dev_start_date(self):
        if not self.dev_start_date:
            return None  

        today = timezone.now().date()
        dev_start_date = self.dev_start_date

        if today == (dev_start_date - timedelta(days=2)):
            return "yellow"
        elif today == dev_start_date:
            return "red"

        return "ok"
    @property
    def tentitive_release_highlighter(self):
        today = timezone.now().date()
        if self.tentitive_release_date == today:
            return 'yellow'
        
        if today == (self.tentitive_release_date - timedelta(days=2)):
            return "#c3c3e5"
        else:
            return None
        
    @property
    def dev_tasks(self):
        task_list = InitialRequirements.objects.filter(dev_planning=self)
        return task_list


class InitialRequirements(models.Model):
    client_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name="client_user_requirements")
    support = models.ForeignKey('support.Support', on_delete=models.PROTECT, related_name='support_initial_requirements', blank=True, null=True)
    task = models.TextField()
    task_type = models.CharField(max_length=100, choices=choices.task_type_choices)
    module = models.ForeignKey(Module, on_delete=models.PROTECT, related_name='requirements_of_module')
    document = models.FileField(upload_to='odelltech/client_requirements/', blank=True, null=True)
    sub_module = models.ForeignKey(SubModule,on_delete=models.PROTECT,related_name="InitialRequirements_SubModule",blank=True,null=True)
    task_status = models.CharField(max_length=50, choices=choices.initial_task_status_choices,default='open')
    dev_planning = models.ForeignKey(DevelopmentPlannings, on_delete=models.SET_NULL, blank=True,null=True, related_name='inital_req_dev_plan')
    assigned_delivery_engineer = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name = 'assigned_delivery_engineer_user', blank=True,null=True)
    created_by = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name = 'requirements_created_user', blank=True,null=True)
    updated_by = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name = 'requirements_updated_user', blank=True,null=True)
    why_this_req = models.TextField(default="Will Update Later")
    change_in_db = models.TextField(blank=True, null=True)
    change_in_data_flow = models.TextField(blank=True,null=True)
    priority = models.CharField(max_length=50, choices=choices.priority_choices, default="medium")
    required_completion_days = models.FloatField(default=0)

 
    def __str__(self):
        return f"Module: {self.module}, Client: {self.client_user}"
    
    def save(self, *args, **kwargs):
        
        if self.task_status=='open':
            self.dev_planning=None
        super(InitialRequirements, self).save(*args, **kwargs)
    

    @property
    def support_documents(self):
        return support_models.SupportDocuments.objects.filter(support=self.support)


    @property
    def tentative_release_date(self):
        if self.dev_planning:
            return self.dev_planning.tentitive_release_date
        else:
            return None
    @property
    def final_release_date(self):
        if self.dev_planning :
            if self.dev_planning.actual_release_date:
            
                return self.dev_planning.actual_release_date
        else:
            return None
        

class Planning(models.Model):
    initial_req = models.OneToOneField(InitialRequirements, on_delete=models.CASCADE, related_name="initial_req_planning")
    description = models.TextField(blank=True, null=True)
    document = models.FileField(upload_to='odelltech/planning_document/', blank=True, null=True)
