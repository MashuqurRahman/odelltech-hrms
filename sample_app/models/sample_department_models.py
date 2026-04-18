from sample_app.models import sample_section_models
from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import department_models

class SampleRegisteredDepartments(sample_section_models.UserHistory):
    sample_section = models.ForeignKey(sample_section_models.SampleSections, related_name='sample_sections_sample_registered_departments',on_delete=models.PROTECT)    
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='sample_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='sample_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='sample_department_branch', on_delete=models.PROTECT)
    department=models.ForeignKey(department_models.Departments,related_name='sample_department',blank=True,on_delete=models.PROTECT)

    def __str__(self):
        return self.sample_section.sample_section_name