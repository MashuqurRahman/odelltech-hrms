from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
class Skills(models.Model):
    name = models.CharField(max_length=150)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='skills_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='skills_sister_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='skills_branch', on_delete=models.PROTECT)
    

    def __str__(self):
        return self.name



class SkillProcess(models.Model):
    name = models.CharField(max_length=150,blank=True,null=True)
    #Skills=models.ForeignKey(Skills,related_name='skills_process',on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='skills_process_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='skills_process_sister_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='skills_process_branch', on_delete=models.PROTECT)
    def __str__(self):

        if self.name:

            return self.name
        else:
            return 'N/A'
