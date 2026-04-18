from django.db import models

from hr_app.models import employee_models
from . import choices

def upload_text_file_path(instance,filename):
    return "attendance/{filename}".format(filename=filename)

class AttendanceDeviceLogs(models.Model):

    device_id = models.CharField(max_length=150)

    text_file = models.FileField(upload_to = upload_text_file_path,default=None,blank=True,null=True)
    
  
