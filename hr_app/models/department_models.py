from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models

class ActiveDepartmentsManager(models.Manager):
    def get_queryset(self):
        # Override the default queryset to filter by is_active=True
        return super().get_queryset().filter(is_active=True)


class Departments(models.Model):
    name_en = models.CharField(max_length=150)
    name_bn = models.CharField(max_length=150,default=None,blank=True)
    code = models.CharField(max_length=150)
    short_name = models.CharField(max_length=150)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='department_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='sister_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='department_branch', on_delete=models.PROTECT)
    is_active = models.BooleanField(default=True)
    all_objects = models.Manager() 
    objects = ActiveDepartmentsManager()
    priority = models.IntegerField(default=1)

    # class Meta:
    #     ordering = ['-id']
    #     unique_together = ('name_en','branch')

    # def __str__(self):
    #     return str(self.name_en)
    
    # def save(self, *args, **kwargs):
    #     self.mother_organization = mother_organization_models.MotherOrganizations.objects.get(sister_mother_branch_organization__id = self.branch.id)
    #     self.sister_organization = sister_organization_models.SisterOrganizations.objects.get(sister_branch = self.branch.id)
    #     super(Departments, self).save(*args, **kwargs)
        
    class Meta:
        # ordering = ['priority']
        unique_together = ('name_en','branch')
    
    def deactivate(self):
        self.is_active = False
        self.save()

    def activate(self):
        self.is_active = True
        self.save()
    
    def save(self, *args, **kwargs):
        self.mother_organization = mother_organization_models.MotherOrganizations.objects.get(sister_mother_branch_organization__id = self.branch.id)
        self.sister_organization = sister_organization_models.SisterOrganizations.objects.get(sister_branch = self.branch.id)
        super(Departments, self).save(*args, **kwargs)
        
    def __str__(self):
        return str(self.name_en)
    



    