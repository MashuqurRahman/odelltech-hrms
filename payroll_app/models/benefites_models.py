from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import designation_models
from . import choices

class BenefitTypes(models.Model):
    name = models.CharField(max_length=150, choices=choices.benefit_name,default=None)
    benefit_types=models.CharField(max_length=150, choices=choices.benefit_type,default=None)
    is_percent = models.BooleanField(default=None,blank=True)
    which_percent=models.CharField(max_length=150, choices=choices.which_percent,default=None,null=True,blank=True)
    how_much=models.FloatField(blank= True,null=True,default=None)
    amount=models.IntegerField(default=None,blank=True,null=True)
    eligible_days=models.IntegerField(default=None,blank=True,null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='benefit_type_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='benefit_type_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='benefit_type_branch', on_delete=models.PROTECT)
    mode=models.CharField(max_length=150, choices=choices.att_bonous_mode,default='without_leave',null=True,blank=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        if self.how_much:
            return "{}- {}  {}%".format(self.branch,self.name,self.how_much)
        else:
          return "{}- {}  {}".format(self.branch,self.name,self.amount)
    

class Benefits(models.Model):
    benefit_type=models.ForeignKey('payroll_app.BenefitTypes', related_name='benefites_benefit_type', on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='benefites_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='benefitese_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='benefites_branch', on_delete=models.PROTECT)
    designation = models.ForeignKey(designation_models.Designations, on_delete=models.PROTECT, related_name='benefites_designation',default=None)
    
    
    class Meta:
        ordering = ['-id']
        unique_together=('benefit_type','designation','branch')

    def __str__(self):
        return str(self.benefit_type)
        