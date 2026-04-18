

from django.db import models

from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from . import department_models
from . import choices
class Designations(models.Model):
    name_en = models.CharField(max_length=150)
    name_bn = models.CharField(max_length=150,blank=True,default=None)
    code = models.CharField(max_length=150,blank=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='designation_mother_organization',blank=True,null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='designation_sister_organization',blank=True,null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='designation_branch', on_delete=models.PROTECT)
    department = models.ForeignKey(department_models.Departments, related_name='designation_department', on_delete=models.PROTECT)
    priority = models.IntegerField(default=1)
    # working_type=models.CharField(max_length=250,choices=choices.working_type,default='other')
    # productivity=models.CharField(max_length=250,choices=choices.productivity,default='non_productive')
    # ot_type=models.CharField(max_length=250,choices=choices.ot_type,default='non_ot')
    # employee_type=models.CharField(max_length=250,choices=choices.employee_type,default='other')
    working_type=models.CharField(max_length=250,choices=choices.working_type)
    productivity=models.CharField(max_length=250,choices=choices.productivity)
    ot_type=models.CharField(max_length=250,choices=choices.ot_type)
    employee_type=models.CharField(max_length=250,choices=choices.employee_type)
    class Meta:
        # ordering = ['priority']
        unique_together = ('department', 'name_en','branch')
    
    def __str__(self):
        return str(self.name_en)

    def save(self, *args, **kwargs):
        self.mother_organization = mother_organization_models.MotherOrganizations.objects.get(sister_mother_branch_organization__id = self.branch.id)
        self.sister_organization = sister_organization_models.SisterOrganizations.objects.get(sister_branch = self.branch.id)
        super(Designations, self).save(*args, **kwargs)