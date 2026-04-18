from django.contrib import admin
from . import models
from hr_app.models import employee_models
# Register your models here.
# admin.site.register(models.benefites_models.BenefitTypes)
# admin.site.register(models.benefites_models.Benefits)

#bonus
# admin.site.register(models.bonus_models.Bonus)

#overtime
admin.site.register(models.over_time_models.OverTimeSetup)
admin.site.register(models.grace_time_models.GraceTime)

#payroll models

# admin.site.register(models.payroll_models.SalarySheets)


