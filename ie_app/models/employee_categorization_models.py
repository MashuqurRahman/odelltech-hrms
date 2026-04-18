from mother_organization_app.models import mother_organization_models,sister_organization_models,branch_models
from django.db import models
from . import choices
from hr_app.models import designation_models,department_models
from ..models import ie_organization_models
class EmployeeCategorizations(models.Model):
    working_type=models.CharField(max_length=250,choices=choices.working_type)
    productivity=models.CharField(max_length=250,choices=choices.productivity)
    ot_type=models.CharField(max_length=250,choices=choices.ot_type)
    employee_type=models.CharField(max_length=250,choices=choices.employee_type)
    designation=models.OneToOneField(designation_models.Designations,on_delete=models.PROTECT,related_name="employee_categorizations_designation")
    production_unit=models.ForeignKey(ie_organization_models.ProductionUnits,on_delete=models.PROTECT,related_name='ie_employee_categorization_branch')
    department = models.ForeignKey(department_models.Departments, on_delete=models.CASCADE, related_name='ie_employee_department')
    priority=models.IntegerField()
    class Meta:
        unique_together = ('working_type', 'designation','priority')
    def __str__(self):
        return self.working_type