from django.shortcuts import render, redirect
from ..models import attendance_divice_log_models, attendance_log_models
from hr_app.models import employee_models, attendance_device_models
from ..serializers import attendance_device_serializer
from rest_framework.response import Response
from rest_framework import generics, mixins
from rest_framework.permissions import IsAuthenticated
from ..forms import attendance_device_log_forms
from hr_app.forms import global_forms
import pandas as pd
import datetime
from django.contrib import messages
from django.db import IntegrityError
from django.core.exceptions import ObjectDoesNotExist
from hr_app.models import department_models
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views import permission_function
from attendance_app.models import working_shift_setup_models
from datetime import timedelta
from datetime import datetime, timedelta
import datetime
from django.contrib.auth.decorators import login_required
import requests
from datetime import datetime, timedelta
from datetime import time
from zk import ZK, const
import os
@login_required
def attendence_pull_index_view(request):
    if request.user.user_type == 'Branch':
        attendance_device=attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
        context={
            'attendance_device':attendance_device
        }
        return render(request, 'hr_app/attendance_device/index.html', context)
    elif request.user.user_type == 'Sister_Organization_admin':
        attendance_device=attendance_device_models.AttendanceDevices.objects.all()
        # form = global_forms.SisterAdminSearchForms()
        # form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
        # if 
        context={
            'attendance_device':attendance_device,
        }
        return render(request, 'hr_app/attendance_device/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
@login_required
def attendence_data_load_index_view(request,pk):
    if request.user.user_type == 'Branch':
        attendance_device=attendance_device_models.AttendanceDevices.objects.get(id=pk)
        def get_dates(attendances):
            dates = []
            for item in attendances:
                splitted_attendance = str(item).split()
                dates.append(datetime.strptime(splitted_attendance[3], '%Y-%m-%d'))
            max_date = max(dates)
            temp_dates = []
            for i in range(1,20):
                temp_dates.append((max_date - timedelta(days = i)).date())
            temp_dates.sort()
            
            punch_date_list = []
            for item in temp_dates:
                punch_date_list.append(str(item))
            punch_date_list.append(str(max_date.date()))
            
            return punch_date_list      

        def get_attendance_logs(attendances, punch_date_list):
            attendance_list = []
            biometric_id_list = []
            for i in attendances:    
                splitted_attendance = str(i).split()   
                biometric_id_list.append(splitted_attendance [1])
                attendance_list.append(splitted_attendance)
            biometric_id_list = list(set(biometric_id_list))

            attendance_logs = []


            for id in biometric_id_list:
                for date in punch_date_list:
                    log_list = []
                    log_list.append(id)
                    log_list.append(date)
                    punch_time = []        
                    for attendance in attendance_list:
                        
                        if attendance[1] == id and attendance[3] == date:
                            time = datetime.strptime(attendance[3]+" "+attendance[4],'%Y-%m-%d %H:%M:%S')
                            
                            punch_time.append(str(time))
                    
                    if punch_time:
                        log_list.append(str(punch_time))
                        
                    if len(log_list) >= 3:
                        attendance_logs.append(log_list)
                    else:
                        continue
            return attendance_logs
        def get_access_token():
            url = 'http://hrm-odell.odelltech.com/attendance-log/api/token/'
            headers = {"Content-Type": "application/json; charset=utf-8"
                        
                    }

            data = {
                "username": 'attendance_machine',
                "password": '12345@12345',
            }
            response = requests.post(url, headers=headers, json=data)

            return response.json()['access']

        def create_post_request(device_id,file):
            token = get_access_token()
            url = 'https://hrm-odell.odelltech.com/attendance-log/api/check-in/'
            headers = {
                    "Authorization": "Bearer "+token
                    
                    }

            data = {
                
                "device_id": device_id,
                    
            } 
            response = requests.post(url, headers=headers,data=data,files = {"text_file": file })





        # for attendance in attendance_device:
        #     print('attendance',attendance.device_port)

        zk = ZK(str(attendance_device.device_ip), port=int(attendance_device.device_port), timeout=100, password=0, force_udp=False, ommit_ping=False)
        
        try:
            #connect to device
            conn = zk.connect()
            conn.disable_device()  
            attendances = conn.get_attendance()
            punch_date_list = get_dates(attendances)
            attendance_logs = get_attendance_logs(attendances, punch_date_list)
            
            
        except Exception as e:
            
            messages.error(request, e)
            return redirect('attendance-pull')
        finally:
            if conn:
                conn.disconnect()

        if os.path.exists( str(attendance_device.name_en)+"machine.txt"):
            os.remove(str(attendance_device.name_en)+"machine.txt")


        with open(str(attendance_device.name_en)+'machine.txt', 'w') as f:
                
                for item in attendance_logs:
                    
                        f.write("%s\n" % item)
                    
                        
        create_post_request(str(attendance_device.name_en), open(str(attendance_device.name_en)+"machine.txt", "r"))
        messages.success(request, str(attendance_device.name_en)+'Attendance Created !!')
    return redirect('attendance-pull')