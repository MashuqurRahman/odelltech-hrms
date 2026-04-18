from rest_framework import serializers
from ..models import attendance_divice_log_models


class AttendanceDeviceLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = attendance_divice_log_models.AttendanceDeviceLogs
        fields = '__all__'


