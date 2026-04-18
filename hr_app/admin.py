from django.contrib import admin

# Register your models here.

from . import models

# Register your models here.
admin.site.register(models.attendance_device_models.AttendanceDevices)
admin.site.register(models.department_models.Departments)
admin.site.register(models.designation_models.Designations)
admin.site.register(models.employee_models.Employees)
admin.site.register(models.employee_models.EmployeeEducations)
admin.site.register(models.employee_models.EmployeeExperiences)
admin.site.register(models.employee_models.BiometricIDs)
admin.site.register(models.employee_models.LefteeSheet)
admin.site.register(models.holiday_setup_models.Holidays)
admin.site.register(models.leave_models.LeaveAllocations)
admin.site.register(models.leave_models.LeaveAplications)
admin.site.register(models.movement_models.Movements)
admin.site.register(models.show_causes_models.ShowCauses)