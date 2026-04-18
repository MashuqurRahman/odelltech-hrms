from time import time
from .models import attendance_log_models
from hr_app.models import employee_models,attendance_device_models
from django.db.models.signals import post_save
from django.dispatch import receiver
import re
#from datetime import datetime, timedelta
import datetime
from .models import attendance_log_models, working_shift_setup_models,roaster_group_models,roaster_plan_models


@receiver(post_save, sender = 'attendance_app.AttendanceDeviceLogs')
def create_attendance_log(sender, instance, created, **kwargs):
    if created:

        attendance_device = attendance_device_models.AttendanceDevices.objects.get(device_id=instance.device_id)
        log_list = []
        with open(instance.text_file.path, "r") as file:
            
            while (line := file.readline().rstrip()):
                log_list.append(line)

        for log in log_list:
            log = log.translate({ord(i): None for i in "'[]'"}).lstrip()

            log = log.split(',')
            date =log[1].strip()
            date = datetime.datetime.strptime(date,'%Y-%m-%d') 
            biometric_id = int(log[0])
            # punch_time = log[2]
            punch_time = []
            for i in range(2, len(log)):
                
                punch_time.append(log[i])
            time_list = [] 
            for item in punch_time:
                    item = item.translate({ord(i): None for i in "'[]'"}).lstrip()
                    item = item.replace('"','')
                    item = datetime.datetime.strptime(item,'%Y-%m-%d %H:%M:%S')
                    
                    time_list.append(item)

            new_time_list = []
          
            try:
                employee_id = employee_models.BiometricIDs.objects.get(device_id = attendance_device, biometric_id = biometric_id )
                employee = getattr(employee_id, 'employee')
                
            except:
                employee = None
            # punch_list
            for item in time_list:
                try:
                    attendance_log_models.EmployeePunchList.objects.create(employee=employee,biometric_id=biometric_id,punch_time=item)
                except:
                    pass

            if employee:

                if employee.duty_mode == 'non_roasting':
                    for item in time_list:
                        if item.time() >= datetime.time(0,0) and employee.shift_name.over_time_boundary >= item.time():
                            continue
                        else:
                            new_time_list.append(item)

                    if attendance_log_models.AttendanceLogs.objects.filter(date = date, employee = employee).exists() is not True:
                    
                        if len(new_time_list)>0:
                            
                            attendance_log_models.AttendanceLogs.objects.create(employee = employee, biometric_id = biometric_id, device_id = attendance_device, date = date, in_time = min(new_time_list), out_time = max(new_time_list), created_by = attendance_device, updated_by = "Machine", input_method = "Machine", log_deleted = False, shift = employee.shift_name,working_hour_controled=False)
                    elif attendance_log_models.AttendanceLogs.objects.filter(date = date, employee = employee,log_deleted = False,working_hour_controled=False).exists():
                        
                        # try:
                            log = attendance_log_models.AttendanceLogs.objects.get(date=date,employee = employee,log_deleted = False,working_hour_controled=False)
                            if log.input_method == "Machine" or log.input_method == "excel" :
                                if len(new_time_list)>0:
                                    if max(new_time_list) > log.out_time.replace(tzinfo=None):
                                        log.out_time = max(new_time_list)
                                    if min(new_time_list) < log.in_time.replace(tzinfo=None):
                                        log.in_time = min(new_time_list)
                                log.save()
                        # except:
                        #     pass

                    if attendance_log_models.AttendanceLogs.objects.filter(date = date - datetime.timedelta(days=1), employee = employee, log_deleted=False,working_hour_controled=False).exists():
                        
                        
                        temp_list = []
                        for item in time_list:
                        
                            if item.time() >= datetime.time(0,0) and employee.shift_name.over_time_boundary >= item.time():
                                temp_list.append(item)
                        if len(temp_list) > 0:
                            try:
                                log = attendance_log_models.AttendanceLogs.objects.get(date = date - datetime.timedelta(days=1), employee = employee,input_method = "Machine", log_deleted=False,working_hour_controled=False )
                                log.out_time = max(temp_list) 
                                log.save()
                            except:
                                pass
                    elif attendance_log_models.AttendanceLogs.objects.filter(date = date-datetime.timedelta(days=1), employee = employee).exists() is not True:
                        temp_list = []
                        for item in time_list:
                            
                            if item.time() >= datetime.time(0,0) and employee.shift_name.over_time_boundary >= item.time():
                                temp_list.append(item)
                        
                        if len(temp_list)>0:
                            attendance_log_models.AttendanceLogs.objects.create(employee = employee, biometric_id = biometric_id, device_id = attendance_device, date = date-datetime.timedelta(days=1), in_time = min(temp_list), out_time = max(temp_list), created_by = attendance_device, updated_by = "Machine", input_method = "Machine", log_deleted=False,working_hour_controled=False,shift = employee.shift_name)
                elif employee.duty_mode == 'roasting':
                    print(employee)
                    roaster_shift=None
                    try:
                        group_obj=roaster_group_models.EmployeeGroups.objects.get(employee__id=employee.id)
                        roaster_plan_obj=roaster_plan_models.RoastingPlans.objects.get(date=date,group=group_obj.group)
                        roaster_shift=roaster_plan_obj.shift
                    except:
                        pass
                    if roaster_shift:
                        for item in time_list:
                            if item.time() >= datetime.time(0,0) and roaster_shift.over_time_boundary >= item.time():
                                continue
                            else:
                                new_time_list.append(item)

                        if attendance_log_models.AttendanceLogs.objects.filter(date = date, employee = employee).exists() is not True:
                        
                            if len(new_time_list)>0:
                                
                                attendance_log_models.AttendanceLogs.objects.create(employee = employee, biometric_id = biometric_id, device_id = attendance_device, date = date, in_time = min(new_time_list), out_time = max(new_time_list), created_by = attendance_device, updated_by = "Machine", input_method = "Machine", log_deleted = False,working_hour_controled=False, shift = roaster_shift)
                        elif attendance_log_models.AttendanceLogs.objects.filter(date = date, employee = employee,log_deleted = False,working_hour_controled=False).exists():
                            
                            # try:
                                log = attendance_log_models.AttendanceLogs.objects.get(date=date,employee = employee,log_deleted = False,working_hour_controled=False)
                                if log.input_method == "Machine" or log.input_method == "excel" :
                                
                                    if len(new_time_list)>0:
                                        if max(new_time_list) > log.out_time.replace(tzinfo=None):
                                            log.out_time = max(new_time_list)
                                        if min(new_time_list) < log.in_time.replace(tzinfo=None):
                                            log.in_time = min(new_time_list)
                                    log.save()
                            # except:
                            #     pass

                        if attendance_log_models.AttendanceLogs.objects.filter(date = date - datetime.timedelta(days=1), employee = employee, log_deleted=False,working_hour_controled=False).exists():
                            
                            
                            temp_list = []
                            for item in time_list:
                            
                                if item.time() >= datetime.time(0,0) and roaster_shift.over_time_boundary >= item.time():
                                    temp_list.append(item)
                            if len(temp_list) > 0:
                                try:
                                    log = attendance_log_models.AttendanceLogs.objects.get(date = date - datetime.timedelta(days=1), employee = employee,input_method = "Machine", log_deleted=False,working_hour_controled=False )
                                    log.out_time = max(temp_list) 
                                    log.save()
                                except:
                                    pass
                        elif attendance_log_models.AttendanceLogs.objects.filter(date = date-datetime.timedelta(days=1), employee = employee).exists() is not True:
                            temp_list = []
                            for item in time_list:
                                
                                if item.time() >= datetime.time(0,0) and roaster_shift.over_time_boundary >= item.time():
                                    temp_list.append(item)
                            
                            if len(temp_list)>0:
                                attendance_log_models.AttendanceLogs.objects.create(employee = employee, biometric_id = biometric_id, device_id = attendance_device, date = date-datetime.timedelta(days=1), in_time = min(temp_list), out_time = max(temp_list), created_by = attendance_device, updated_by = "Machine", input_method = "Machine", log_deleted=False,shift = roaster_shift,working_hour_controled=False)

            