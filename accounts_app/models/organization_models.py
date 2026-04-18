from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from . import choices
from hr_app.models import department_models
from registration_app.models import user_models
from django.core.exceptions import ValidationError
class Accounts_Modules(models.Model):
    name = models.CharField(max_length=150, choices=choices.module,default=None,null=True)
    def __str__(self):
        return str(self.get_name_display())

class Accounts_MotherOrganizations(models.Model):

    mother_organization = models.OneToOneField(mother_organization_models.MotherOrganizations, related_name='accounts_mother_organization',on_delete=models.PROTECT)
  
    def __str__(self):
        return str(self.mother_organization)


class Accounts_SisterOrganizations(models.Model):

    mother_organization = models.ForeignKey(Accounts_MotherOrganizations, related_name='accounts_organization',on_delete=models.PROTECT)
    sister_organization = models.OneToOneField(sister_organization_models.SisterOrganizations, related_name='accounts_sister_organization', on_delete=models.PROTECT)
    def __str__(self):
        return str(self.sister_organization)
    

class Accounts_Branches(models.Model):

    mother_organization = models.ForeignKey(Accounts_MotherOrganizations, related_name='accounts_organization_branch',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(Accounts_SisterOrganizations, related_name='accounts_sister_organization_branch', on_delete=models.PROTECT)
    branch = models.OneToOneField(branch_models.Branches, related_name='accounts_department_branch', on_delete=models.PROTECT)
    def __str__(self):
        return str(self.branch)

class Accounts_Departments(models.Model):   
    mother_organization = models.ForeignKey(Accounts_MotherOrganizations, related_name='accounts_organization_depart',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(Accounts_SisterOrganizations, related_name='accounts_sister_organization_depart', on_delete=models.PROTECT)
    branch = models.ForeignKey(Accounts_Branches, related_name='accounts_depart_branch', on_delete=models.PROTECT)
    module=models.ForeignKey(Accounts_Modules, related_name='accounts_module', on_delete=models.PROTECT)
    department = models.OneToOneField(department_models.Departments, related_name='account_department', on_delete=models.PROTECT)

    class Meta:
        unique_together = ('branch', 'module','department')
    def __str__(self):
        return "Branch : {}, Dept: {}".format(self.branch,self.department)
    

class AccountUsers(models.Model):  
    user=models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name = 'account_user', blank=True)
    module=models.ForeignKey(Accounts_Modules, related_name='accounts_user_module', on_delete=models.PROTECT)


    class Meta:
        ordering = ['-id']
        unique_together = ('user','module')
        
    def __str__(self):
        return str(self.module)
    



class Banks(models.Model):
    name = models.CharField(max_length=220, unique=True)
    def __str__(self):
        return str(self.name)
    
    @property
    def address(self):
        branch = self.account_bank.first()  # related_name='account_bank'
        return branch.address if branch else None

class BankBranches(models.Model):
    bank = models.ForeignKey(Banks,on_delete=models.PROTECT, related_name = 'account_bank')
    name = models.CharField(max_length=350)
    address=models.CharField(max_length=150)
    def __str__(self):
        return f"{self.bank} - {self.name}"