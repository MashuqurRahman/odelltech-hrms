from django.db import models
from registration_app.models import user_models
from datetime import datetime 
from .. models import sample_section_models
from . import choices
class SampleUsers(sample_section_models.UserHistory):
    user=models.ForeignKey(user_models.Users,on_delete=models.PROTECT,related_name='sample_user_management')
    user_type=models.CharField(max_length=250,choices=choices.sample_user_type)
    section=models.ForeignKey(sample_section_models.SampleSections,on_delete=models.PROTECT,related_name='user_sample_secction',null=True, blank=True)
    # name = models.CharField(max_length=40)
    class Meta:
        unique_together=('user','section')
    def __str__(self):
        return self.user