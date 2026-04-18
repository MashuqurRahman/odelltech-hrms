from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models

class AttendanceDevices(models.Model):
    name_en = models.CharField(max_length=150, unique=True,)
    device_id = models.CharField(max_length=150, unique=True)
    device_ip = models.CharField(max_length=150)
    device_port = models.CharField(max_length=150)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='attendance_device_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='attendance_device_sister_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='attendance_device_department_branch', on_delete=models.PROTECT)
    

    class Meta:
        ordering = ['-id']

    def __str__(self):

        return str(self.name_en)

