from django.contrib import admin
from .models import attendance_divice_log_models, working_shift_setup_models
# Register your models here.

admin.site.register(attendance_divice_log_models.AttendanceDeviceLogs)
admin.site.register(working_shift_setup_models.WorkingShiftSetup)