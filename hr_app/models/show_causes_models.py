from django.db import models
from . import employee_models
from . import choices
from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.core.validators import RegexValidator
from django_summernote.fields import SummernoteTextField
Numeric = RegexValidator(r'^[0-9]*$', 'Only number is  allowed.')
def  file_upload_path(instance,filename):
    return "employee/{code}/{filename}".format(code=instance.employee.employee_code,filename=filename)


class ShowCauses(models.Model):
    employee = models.ForeignKey(employee_models.Employees, on_delete=models.CASCADE, related_name='employee')
    leave_approver = models.ForeignKey(employee_models.Employees, on_delete=models.CASCADE, related_name='causes_approver', default=None)
    subject = models.CharField(max_length=180)
    discirption = models.TextField()
    # discirption = SummernoteTextField()
    answer = models.TextField()
    status = models.CharField(choices=choices.answer_status, max_length=20, default='Not Ans')
    date_time = models.DateTimeField(auto_now_add=True)
    ans_date = models.DateTimeField(blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='show_causes_mother_organization',blank=True,null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='show_causes_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='show_causes_branch', on_delete=models.PROTECT)
    upload_file = models.FileField(upload_to=file_upload_path,default=None)
    type = models.CharField(max_length=20, choices=choices.TYPE_CHOICES)
    document = models.FileField(blank=True, null=True, upload_to ='showcause/document/',verbose_name='Attachment')
    def save(self,*args,**kwargs):
        if employee_models.Employees.objects.filter(leave_approver__isnull=False):
            self.leave_approver = self.employee.leave_approver
        super(ShowCauses,self).save(*args,**kwargs)
