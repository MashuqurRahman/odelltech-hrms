
from . import sister_organization_models
from . import branch_models 
from django.db import models

class MotherOrganizations(models.Model):
    name_en = models.CharField(max_length=100)
    name_bn = models.CharField(max_length=100)
    number_of_user = models.IntegerField(default=0)
    has_sister_concern = models.BooleanField(default=False)

    # def save(self, *args, **kwargs):
    #     super(MotherOrganizations, self).save(*args, **kwargs)
    #     if self.has_sister_concern is False:
    #         try:
    #             create_sister_org = sister_organization_models.SisterOrganizations.objects.create(mother_organization=self, name_en = self.name_en, name_bn=self.name_bn)
    #             create_sister_org.save()

    #             create_branch_org = branch_models.Branches.objects.create(
    #                 sister_organization = create_sister_org, mother_organization=self, name_en = self.name_en, name_bn=self.name_bn
    #             )
    #             create_branch_org.save()
    #         except Exception as err:
    #             print('Print error is',err)
    #             return True

    #     return True

    def __str__(self):
        return self.name_en
