from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models,employee_models
from . import choices
from datetime import datetime 
from registration_app.models import user_models
from django.core.exceptions import ValidationError
from calendar import month_abbr
class Increments(models.Model):
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='increment_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='increment_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='increment_branch', on_delete=models.PROTECT)
    employee = models.ForeignKey(employee_models.Employees,related_name='employee_increment',on_delete=models.PROTECT)
    year=models.IntegerField(default=None)
    increment_amount = models.IntegerField(default=0,blank=True)
    previous_gross=models.IntegerField(default=None)
    gross=models.IntegerField(default=None)
    month=models.CharField(max_length=150,default=None)
    created_date=models.DateField(default=datetime.now)
    created_user = models.ForeignKey(user_models.Users, related_name='increment_user', on_delete=models.PROTECT,)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], default='pending')
    increment_type=models.CharField(max_length=250,choices=choices.increment_type,default='regular')
    # def __str__(self):
    #     return str(self.employee_name)
    # @property
    # def recent_increment(self):
    #     return Increments.objects.filter(employee=self.employee,status='approved').order_by('-created_date').first()
 

    @property
    def recent_increment(self):
        latest_increment = Increments.objects.filter(employee=self.employee, status='approved').order_by('-created_date').first()
        if latest_increment:
            try:
                month_number = int(latest_increment.month)  # Convert string to integer
                month_name_str = month_abbr[month_number]  # Get full month name
                # return f"{month_name_str} - {latest_increment.year}"  # Example: "December 2023"
                return {
                        "amount": latest_increment.increment_amount,
                        "month_year": f"{month_name_str} - {latest_increment.year}",
                        # Add other fields as needed
                    }
            except (ValueError, IndexError):
                return None  # Handle invalid month numbers
        return None
class IncreamentApprovalLevel(models.Model):
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    is_management = models.BooleanField(default=False)
    is_branch = models.BooleanField(default=False)
    is_central_user=models.BooleanField(default=False)
    previous_level=models.ForeignKey('IncreamentApprovalLevel',on_delete=models.PROTECT,related_name='previous_approval_level',blank=True,null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='increment_approval_level_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='increment_approval_level_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='increment_approval_level_branch', on_delete=models.PROTECT)
    def __str__(self):
        return f"{self.name} - {self.branch}"
    class Meta:
        unique_together = ('branch', 'name')


class IncrementApprovalUsers(models.Model):
    approval_level = models.ForeignKey(IncreamentApprovalLevel,related_name='increament_approval_user',on_delete=models.PROTECT)
    user = models.OneToOneField(user_models.Users,related_name='user_increament_approval_user',on_delete=models.PROTECT)
    is_central_user=models.BooleanField(default=False)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='user_increment_approval_level_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='user_increment_approval_level_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='user_increment_approval_level_branch', on_delete=models.PROTECT)



class IncrementApprovalStatus(models.Model):
    request = models.ForeignKey(Increments, on_delete=models.CASCADE, related_name="approvals")
    level = models.ForeignKey(IncreamentApprovalLevel, on_delete=models.CASCADE)
    approved_by = models.ForeignKey(user_models.Users, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], default='pending')
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    class Meta:
        unique_together = ('request', 'level')

    def __str__(self):
        return f"{self.level.name} - {self.status}"
    

    @property
    def percentage(self):
        if self.approved_amount is not None:
           temp=(self.approved_amount/(self.request.previous_gross-2450))*100
           percen=round(temp, 2)
        else:
            percen=0
        return percen
    
class IncreamentSisterOrganizationEnlistment(models.Model):
    user = models.ForeignKey(user_models.Users,related_name='user_increament_approval_user_enlistment',on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='user_increment_approval_level_mother_organization_enlistment',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='user_increment_approval_level_sister_organization_enlistment', on_delete=models.PROTECT)
    approval_level = models.ForeignKey(IncreamentApprovalLevel,related_name='increament_approval_user_enlistment',on_delete=models.PROTECT,blank=True,null=True)
    class Meta:
        unique_together = ('sister_organization', 'user')