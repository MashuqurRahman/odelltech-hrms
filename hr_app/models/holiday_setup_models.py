from django.db import models
from mother_organization_app.models import sister_organization_models,mother_organization_models,branch_models

class Holidays(models.Model):
    date = models.DateField(max_length=30)
    description = models.CharField(max_length=350)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='holiday_setup_mother_organization', on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='holiday_setup_sister', on_delete=models.PROTECT)
    branch= models.ForeignKey(branch_models.Branches, related_name='holiday_setup_branch', on_delete=models.PROTECT)

    class Meta:
        ordering = ['-id']
        unique_together=('branch','date')
        # db_table = 'departments'
        # app_label= 'hr_app'

    def __str__(self):
        return str(self.description)