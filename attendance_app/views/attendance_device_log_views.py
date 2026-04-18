from django.shortcuts import render, redirect
from ..models import attendance_divice_log_models, attendance_log_models
from hr_app.models import employee_models, attendance_device_models,holiday_setup_models,leave_models
from ..serializers import attendance_device_serializer
from rest_framework.response import Response
from rest_framework import generics, mixins
from rest_framework.permissions import IsAuthenticated
from ..forms import attendance_device_log_forms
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
from datetime import datetime, timedelta,time
import datetime
from io import StringIO
# Create your views here.
import pytz
utc = pytz.UTC
import csv
def attendance_with_import_file_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_device_log_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = attendance_device_log_forms.MotherAdminUploadFileForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            form = attendance_device_log_forms.SisterAdminUploadFileForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = attendance_device_log_forms.BranchAdminUploadFileForm()
            form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            form = attendance_device_log_forms.SuperUserUploadFileForm()
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = attendance_device_log_forms.MotherAdminUploadFileForm(request.POST, request.FILES)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = attendance_device_log_forms.SisterAdminUploadFileForm(request.POST, request.FILES)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = attendance_device_log_forms.BranchAdminUploadFileForm(request.POST, request.FILES)
                form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                form = attendance_device_log_forms.SuperUserUploadFileForm(request.POST, request.FILES)
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch_name = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch_name = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch_name = branch_models.Branches.objects.get(id =request.user.branch.id)

            
                try:
                    if (request.FILES['file'].name.split('.')[-1]=='xls'):

                        dataframe=pd.read_excel(request.FILES['file'],engine="xlrd")
                    else:
                        dataframe=pd.read_excel(request.FILES['file'])

                except:
                    messages.error(request, 'Sorry Please Import The File xlsx  Format or The File is Manipulated ')
                    context = {
                        'form': form,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request, 'attendance_app/attendance_with_file/import_file.html', context)
                
                device = form.cleaned_data['device']
                columns_list = []
                biometric_id_name_list = ['AC-No.']
                checkin_name_list = ['Clock In', 'checkin']
                checkout_name_list = ['check out ', 'Clock Out']
                date_name_list = ['date', 'Date']

                # get_workings_shift = working_shift_setup_models.WorkingShiftSetup.objects.get(branch__id = branch_name.id)

                for col in dataframe.columns:
                    columns_list.append(col)
                    
                
                biometric_id = None
                date_name = None
                checkin = None
                checkout = None
                
                for item in columns_list:
                    
                    if item in biometric_id_name_list:
                        biometric_id = item
                    elif item in checkin_name_list:
                        checkin = item
                    elif item in checkout_name_list:
                        checkout = item
                    elif item in date_name_list:
                        date_name = item

                        
                for i in range(len(dataframe)):
                    if biometric_id is not None and date_name is not None and checkin is not None and checkout is not None:
                        objects = dataframe.loc[i]
                        ac_no = int(objects[biometric_id])
                        date = objects[date_name]
                        date = datetime.datetime.strptime(date,'%m/%d/%Y')
                        # date = datetime.date(date.year, date.month, date.day)

                        if str(objects[checkin]) == 'nan' and str(objects[checkout]) != 'nan' :
                            out_time = datetime.datetime.strptime(objects[checkout],'%H:%M')
                            out_time = datetime.datetime(date.year, date.month, date.day, out_time.hour, out_time.minute, out_time.second)

                            get_biometric_id_employee = employee_models.BiometricIDs.objects.get(biometric_id=ac_no,device = device)                                
                            employee = employee_models.Employees.objects.get(id = get_biometric_id_employee.employee.id)

                            if out_time.time() >= datetime.time(0,0) and employee.shift_name.over_time_boundary >= out_time.time():
                                    next_date = date + timedelta(days=1)  
                                    

                                    out_time = datetime.datetime.combine(next_date, out_time.time()) 
                                    
                            
                            
                            in_time = out_time
                      

                            # date = datetime.date(date.year, date.month, date.day)
                            # in_time = datetime.time(in_time.hour, in_time.minute)
                            # out_time = datetime.time(out_time.hour, out_time.minute)
                            # in_date_time = datetime.datetime.combine(date, in_time)
                            # out_date_time = datetime.datetime.combine(date, out_time)
                            in_date_time = in_time
                            out_date_time = out_time
                            try:

                                if attendance_log_models.AttendanceLogs.objects.filter(biometric_id=ac_no, date=date,device_id=device,employee=employee,input_method = 'excel').exists():

                                           

                                    
                                            attendance_object = attendance_log_models.AttendanceLogs.objects.get(biometric_id=ac_no, date=date,device_id=device,employee=employee,input_method = 'excel')
                                            attendance_object.in_time = in_date_time
                                            attendance_object.out_time = out_date_time
                                            attendance_object.save()
                                            

                                else:

                                    attendance_log_models.AttendanceLogs.objects.create(
                                        biometric_id = ac_no,
                                        in_time = in_date_time,
                                        out_time = out_date_time,
                                        date = date,
                                        device_id = device,
                                        created_by = request.user,
                                        employee = employee,
                                        input_method = 'excel'
                                    )
                                    
                            except:
                                pass
                            
                            
                        
                        elif str(objects[checkin]) != 'nan':
                            in_time = datetime.datetime.strptime(objects[checkin],'%H:%M')
                            in_time = datetime.datetime(date.year, date.month, date.day, in_time.hour, in_time.minute, in_time.second)
                            out_time = in_time
                            
                            if objects[checkout] == in_time or str(objects[checkout]) == 'nan':  
                                out_time = in_time

                            
                            elif objects[checkout] is not None:
                                # try:
                                out_time = datetime.datetime.strptime(objects[checkout],'%H:%M')
                                out_time = datetime.datetime(date.year, date.month, date.day, out_time.hour, out_time.minute, out_time.second)

                                if out_time < datetime.datetime.strptime(objects[checkout],'%H:%M'): 
                                    out_time = datetime.datetime.strptime(objects[checkout],'%H:%M')
                                    out_date_time = datetime.datetime.combine(date, out_time)

                                # commented code is for hanbon machine-----> Tunic

                                # if get_workings_shift.over_time_boundary > in_time.time():
                                #     previous_date = date - timedelta(days=1)
                                #     attendance_log_models.AttendanceLogs.objects.filter(date = previous_date, employee__id = employee.id).update(
                                #     out_time = datetime.datetime.combine(date, in_time.time())    
                                #     )

                                #     in_time = out_time

                                get_biometric_id_employee = employee_models.BiometricIDs.objects.get(biometric_id=ac_no,device = device)  
                                employee = employee_models.Employees.objects.get(id = get_biometric_id_employee.employee.id)
                                if out_time.time() >= datetime.time(0,0) and employee.shift_name.over_time_boundary >= out_time.time():
                                    next_date = date + timedelta(days=1)
                                
                                    out_time = datetime.datetime.combine(next_date, out_time.time()) 
                                    # print(out_time)

                                    
                            # date = datetime.date(date.year, date.month, date.day)
                            # in_time = datetime.time(in_time.hour, in_time.minute)
                            # out_time = datetime.time(out_time.hour, out_time.minute)
                            # in_date_time = datetime.datetime.combine(date, in_time)
                            # out_date_time = datetime.datetime.combine(date, out_time)
                           
                            in_date_time = in_time
                            out_date_time = out_time
                           
                            try:

                                if attendance_log_models.AttendanceLogs.objects.filter(biometric_id=ac_no, date=date,device_id=device,employee=employee,input_method = 'excel').exists():

                                 
                                        attendance_object = attendance_log_models.AttendanceLogs.objects.get(biometric_id=ac_no, date=date,device_id=device,employee=employee,input_method = 'excel')
                                        attendance_object.in_time = in_date_time
                                        attendance_object.out_time = out_date_time
                                        attendance_object.save()
                                        

                                else:
                                    
                                                                    
                                        
                                        attendance_log_models.AttendanceLogs.objects.create(
                                            biometric_id = ac_no,
                                            in_time = in_date_time,
                                            out_time = out_date_time,
                                            date = date,
                                            device_id = device,
                                            created_by = request.user,
                                            employee = employee,
                                            input_method = 'excel'
                                        )
                                    
                                    
                            except:
                                pass
                                

                          
                            
                        
                return redirect('attendance-index')     

        context = {
            'form': form,
            'user_permission_list':user_permission_list,
        }
        return render(request, 'attendance_app/attendance_with_file/import_file.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

def attendance_with_import_hanvon_file_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_device_log_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = attendance_device_log_forms.MotherAdminUploadFileForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            form = attendance_device_log_forms.SisterAdminUploadFileForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = attendance_device_log_forms.BranchAdminUploadFileForm()
            form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            form = attendance_device_log_forms.SuperUserUploadFileForm()
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = attendance_device_log_forms.MotherAdminUploadFileForm(request.POST, request.FILES)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = attendance_device_log_forms.SisterAdminUploadFileForm(request.POST, request.FILES)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = attendance_device_log_forms.BranchAdminUploadFileForm(request.POST, request.FILES)
                form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                form = attendance_device_log_forms.SuperUserUploadFileForm(request.POST, request.FILES)
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch_name = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch_name = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch_name = branch_models.Branches.objects.get(id =request.user.branch.id)

            
                try:
                    if (request.FILES['file'].name.split('.')[-1]=='xls'):

                        df=pd.read_excel(request.FILES['file'],engine="xlrd")
                        df2 = pd.DataFrame()
                        for i in range(len(df)):
                            filter_d=df.iloc[i]
                            filter_date=filter_d.AttendanceDate
                            filter_time=filter_d.AttendanceTime
                            filter_userid=filter_d.UserID
                            if filter_time <'05:00:00' and filter_time > '00:00:00':
                                temp_date=pd.to_datetime(filter_date,format='%Y-%m-%d')
                                
                                temp2=temp_date.to_pydatetime()
                                Previous_d = temp2 - datetime.timedelta(days=1)
                                Previous_date = Previous_d.strftime("%Y-%m-%d")
                                check_res = df.isin([Previous_date]).any().any() & df.isin([filter_userid]).any().any() 
                        
                                if check_res:
                                    filter_userid=filter_d.UserID
                                    filter_dt=df.iloc[i-1]
                                    temp_time=filter_dt.AttendanceTime
                                    temp1=temp_time.split(' ')
                                    temp_len1=len(temp1)
                                    if temp_len1==1:
                                        converted_stringt = temp1[0]
                                        converted_stringt1 = temp1[0]
                                    elif temp_len1==3:
                                        converted_stringt = temp1[0]
                                        converted_stringt1 = temp1[2]
                                    elif temp_len1==5:
                                        converted_stringt = temp1[0]
                                        converted_stringt1 = temp1[2]
                                    elif temp_len1==7:
                                        converted_stringt = temp1[0]
                                        converted_stringt1 = temp1[2]
                                    elif temp_len1==9:
                                        converted_stringt = temp1[0]
                                        converted_stringt1 = temp1[2]
                                    temp4=converted_stringt.split(':')
                                    converted_stringt=temp4[0]+":"+temp4[1]
                                    temp4=converted_stringt1.split(':')
                                    converted_stringt1=temp4[0]+":"+temp4[1]
                                    temp=filter_time.split(' ')
                                    
                                    temp_len=len(temp)
                                    if temp_len==1:
                                        converted_string = temp[0]
                                        converted_string_pre = temp[0]
                                        converted_string1 = temp[0]
                                    elif temp_len==3:
                                        converted_string = temp[2]
                                        converted_string_pre = temp[0]
                                        converted_string1 = temp[2]
                                    elif temp_len==5:
                                        converted_string = temp[4]
                                        converted_string_pre = temp[0]
                                        converted_string1 = temp[2]
                                    elif temp_len==7:
                                        converted_string = temp[6]
                                        converted_string_pre = temp[0]
                                        converted_string1 = temp[2]
                                    elif temp_len==9:
                                        converted_string = temp[8]
                                        converted_string_pre = temp[0]
                                        converted_string1 = temp[2]
                                    temp=converted_string.split(':')
                                    converted_string=temp[0]+":"+temp[1]
                                    temp=converted_string_pre.split(':')
                                    converted_string_pre=temp[0]+":"+temp[1]
                                    temp=converted_string1.split(':')
                                
                                    converted_string1=temp[0]+":"+temp[1]
                                    if filter_time <'05:00:00' and filter_time > '00:00:00' and temp_time <'05:00:00' and temp_time > '00:00:00':
                                        df2.loc[(df2['UserID']==filter_d.UserID)  & (df2['AttendanceDate'] == Previous_date), 'Clock In']=converted_stringt1
                                        df2.loc[(df2['UserID']==filter_d.UserID)  & (df2['AttendanceDate'] == Previous_date), 'Clock Out']=converted_string_pre
                                    else:   
                                        df2.loc[(df2['UserID']==filter_d.UserID)  & (df2['AttendanceDate'] == Previous_date), 'Clock In']=converted_stringt
                                        df2.loc[(df2['UserID']==filter_d.UserID)  & (df2['AttendanceDate'] == Previous_date), 'Clock Out']=converted_string_pre
                                    df2 = pd.concat([df2, pd.DataFrame.from_records([{'UserID':filter_d.UserID, 'EmployeeCode':filter_d.EmployeeCode, 'Name':filter_d.Name,'AttendanceDate':filter_d.AttendanceDate,'AttendanceTime':filter_d.AttendanceTime,'Clock In':converted_string1, 'Clock Out':converted_string}])])
                                else :
                                    temp=filter_time.split(' ')
                                    temp_len=len(temp)
                                    if temp_len==1:
                                        converted_string = temp[0]
                                        converted_string1 = temp[0]
                                    elif temp_len==3:
                                        converted_string = temp[0]
                                        converted_string1 = temp[0]
                                    elif temp_len==5:
                                        converted_string = temp[0]
                                        converted_string1 = temp[0]
                                    elif temp_len==7:
                                        converted_string = temp[0]
                                        converted_string1 = temp[0]
                                    elif temp_len==9:
                                        converted_string = temp[0]
                                        converted_string1 = temp[0]
                                    temp=converted_string.split(':')
                                    converted_string = temp[0]+":"+temp[1]
                                    temp1=converted_string1.split(':')
                                    converted_string1 = temp1[0]+":"+temp1[1]
                                    df2 = pd.concat([df2, pd.DataFrame.from_records([{'UserID':filter_d.UserID, 'EmployeeCode':filter_d.EmployeeCode, 'Name':filter_d.Name,'AttendanceDate':Previous_date,'AttendanceTime':filter_d.AttendanceTime,'Clock In':converted_string, 'Clock Out':converted_string1}])])
                                    temp=filter_time.split(' ')
                                    temp_len=len(temp)
                                    if temp_len==1:
                                        converted_string = temp[0]
                                        converted_string1 = temp[0]
                                    elif temp_len==3:
                                        converted_string = temp[2]
                                        converted_string1 = temp[2]
                                    elif temp_len==5:
                                        converted_string = temp[2]
                                        converted_string1 = temp[4]
                                    elif temp_len==7:
                                        converted_string = temp[2]
                                        converted_string1 = temp[6]
                                    elif temp_len==9:
                                        converted_string = temp[2]
                                        converted_string1 = temp[8]
                                    temp=converted_string.split(':')
                                    converted_string = temp[0]+":"+temp[1]
                                    temp1=converted_string1.split(':')
                                    converted_string1 = temp1[0]+":"+temp1[1]
                                    df2 = pd.concat([df2, pd.DataFrame.from_records([{'UserID':filter_d.UserID, 'EmployeeCode':filter_d.EmployeeCode, 'Name':filter_d.Name,'AttendanceDate':filter_d.AttendanceDate,'AttendanceTime':filter_d.AttendanceTime,'Clock In':converted_string, 'Clock Out':converted_string1}])])
                            else:
                                temp=filter_time.split(' ')
                                temp_len=len(temp)
                                if temp_len==1:
                                    converted_string = temp[0]
                                    converted_string1 = temp[0]
                                elif temp_len==3:
                                    converted_string = temp[0]
                                    converted_string1 = temp[2]
                                elif temp_len==5:
                                    converted_string = temp[0]
                                    converted_string1 = temp[4]
                                elif temp_len==7:
                                    converted_string = temp[0]
                                    converted_string1 = temp[6]
                                elif temp_len==9:
                                    converted_string = temp[0]
                                    converted_string1 = temp[8]
                                temp=converted_string.split(':')
                                converted_string = temp[0]+":"+temp[1]
                                temp1=converted_string1.split(':')
                                converted_string1 = temp1[0]+":"+temp1[1]
                                df2 = pd.concat([df2, pd.DataFrame.from_records([{'UserID':filter_d.UserID, 'EmployeeCode':filter_d.EmployeeCode, 'Name':filter_d.Name,'AttendanceDate':filter_d.AttendanceDate,'AttendanceTime':filter_d.AttendanceTime,'Clock In':converted_string, 'Clock Out':converted_string1}])])
                        df2 = df2.rename(columns ={'UserID' : 'Emp No.','AttendanceDate':'Date'})
                        df2["Date"]=df2["Date"].apply(str)
                        df2['Date'] = pd.to_datetime(df2.Date)
                        df2['Date'] = df2['Date'].dt.strftime('%m/%d/%Y')     
                        df2.to_excel (r'tunic_data.xlsx', index = False, header=True)
                        dataframe=pd.read_excel(r'tunic_data.xlsx')
                    else:
                        dataframe=pd.read_excel(request.FILES['file'])

                except:
                    messages.error(request, 'Sorry Please Import The File xlsx  Format or The File is Manipulated ')
                    context = {
                        'form': form,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request, 'attendance_app/attendance_with_file/import_file.html', context)
                
                device = form.cleaned_data['device']
                columns_list = []
                biometric_id_name_list = ['Emp No.']
                checkin_name_list = ['Clock In', 'checkin']
                checkout_name_list = ['check out ', 'Clock Out']
                date_name_list = ['date', 'Date']
               

                # get_workings_shift = working_shift_setup_models.WorkingShiftSetup.objects.get(branch__id = branch_name.id)

                for col in dataframe.columns:
                    columns_list.append(col)
                    
                
                biometric_id = None
                date_name = None
                checkin = None
                checkout = None
                
                for item in columns_list:
                    
                    if item in biometric_id_name_list:
                        biometric_id = item
                    elif item in checkin_name_list:
                        checkin = item
                    elif item in checkout_name_list:
                        checkout = item
                    elif item in date_name_list:
                        date_name = item

                    
                for i in range(len(dataframe)):
                    if biometric_id is not None and date_name is not None and checkin is not None and checkout is not None:
                        objects = dataframe.loc[i]
                        ac_no = int(objects[biometric_id])
                        date = objects[date_name]
                        date = datetime.datetime.strptime(date,'%m/%d/%Y')
                        # date = datetime.date(date.year, date.month, date.day)
                        try:
                            get_biometric_id_employee = employee_models.BiometricIDs.objects.get(biometric_id=ac_no,device = device)                                
                            employee = employee_models.Employees.objects.get(id = get_biometric_id_employee.employee.id)
                        except:
                            continue

                        if str(objects[checkin]) == 'nan' and str(objects[checkout]) != 'nan' :
                            out_time = datetime.datetime.strptime(objects[checkout],'%H:%M')
                            out_time = datetime.datetime(date.year, date.month, date.day, out_time.hour, out_time.minute, out_time.second)
                            

                            # if out_time.time() >= datetime.time(0,0) and employee.shift_name.over_time_boundary >= out_time.time():
                            #         next_date = date + timedelta(days=1)  
                            #         print('out_time',out_time,'employee',employee)
                            #         out_time = datetime.datetime.combine(next_date, out_time.time())                                                                                          
                            # in_time = out_time
                            
                            if out_time.time() >= datetime.time(0, 0, 0) and out_time.time() <= employee.shift_name.over_time_boundary:
                                    next_date = date + timedelta(days=1)  
                                    out_time = datetime.datetime.combine(next_date, out_time.time())                                                                                          
                            in_time = out_time
                      
                            # date = datetime.date(date.year, date.month, date.day)
                            # in_time = datetime.time(in_time.hour, in_time.minute)
                            # out_time = datetime.time(out_time.hour, out_time.minute)
                            # in_date_time = datetime.datetime.combine(date, in_time)
                            # out_date_time = datetime.datetime.combine(date, out_time)
                            in_date_time = in_time
                            out_date_time = out_time


                            if attendance_log_models.AttendanceLogs.objects.filter(biometric_id=ac_no, date=date,employee=employee,input_method = 'excel').exists():
                                attendance_object = attendance_log_models.AttendanceLogs.objects.get(biometric_id=ac_no, date=date,employee=employee,input_method = 'excel')
                                if out_date_time.replace(tzinfo=pytz.UTC) >= attendance_object.in_time:
                                    pass
                                else: 
                                    attendance_object.in_time = in_date_time
                                attendance_object.out_time = out_date_time
                                attendance_object.save()
                                        

                            else:

                                attendance_log_models.AttendanceLogs.objects.create(
                                    biometric_id = ac_no,
                                    in_time = in_date_time,
                                    out_time = out_date_time,
                                    date = date,
                                    device_id = device,
                                    created_by = request.user,
                                    employee = employee,

                                    shift=employee.shift_name,
                                    input_method = 'excel'
                                )
                                    
                            
                            
                            
                        
                        elif str(objects[checkin]) != 'nan':
                            in_time = datetime.datetime.strptime(objects[checkin],'%H:%M')
                            in_time = datetime.datetime(date.year, date.month, date.day, in_time.hour, in_time.minute, in_time.second)
                            out_time = in_time
                            
                            if objects[checkout] == in_time or str(objects[checkout]) == 'nan':  
                                out_time = in_time

                            
                            elif objects[checkout] is not None:
                                # try:
                                out_time = datetime.datetime.strptime(objects[checkout],'%H:%M')
                                out_time = datetime.datetime(date.year, date.month, date.day, out_time.hour, out_time.minute, out_time.second)

                                if out_time < datetime.datetime.strptime(objects[checkout],'%H:%M'): 
                                    out_time = datetime.datetime.strptime(objects[checkout],'%H:%M')
                                    out_date_time = datetime.datetime.combine(date, out_time)

                                # commented code is for hanbon machine-----> Tunic

                                # if get_workings_shift.over_time_boundary > in_time.time():
                                #     previous_date = date - timedelta(days=1)
                                #     attendance_log_models.AttendanceLogs.objects.filter(date = previous_date, employee__id = employee.id).update(
                                #     out_time = datetime.datetime.combine(date, in_time.time())    
                                #     )

                                #     in_time = out_time
                                # try:
                                    
                                #     if out_time.time() >= datetime.time(0,0) and employee.shift_name.over_time_boundary >= out_time.time():
                                #         next_date = date + timedelta(days=1)
                                #         print('out_time',out_time,'employee',employee)
                                #         out_time = datetime.datetime.combine(next_date, out_time.time()) 
                                # except:
                                #     pass
                                try:
                                    if out_time.time() >= datetime.time(0, 0, 0) and out_time.time() <= employee.shift_name.over_time_boundary:
                                        next_date = date + timedelta(days=1)
                                        out_time = datetime.datetime.combine(next_date, out_time.time()) 
                                except:
                                    pass
                            # date = datetime.date(date.year, date.month, date.day)
                            # in_time = datetime.time(in_time.hour, in_time.minute)
                            # out_time = datetime.time(out_time.hour, out_time.minute)
                            # in_date_time = datetime.datetime.combine(date, in_time)
                            # out_date_time = datetime.datetime.combine(date, out_time)
                           
                            in_date_time = in_time
                            out_date_time = out_time
                           
                            try:
                                
                            
                            

                                if attendance_log_models.AttendanceLogs.objects.filter(biometric_id=ac_no, date=date,employee=employee,input_method = 'excel').exists():

                                        print('test2')
                                        attendance_object = attendance_log_models.AttendanceLogs.objects.get(biometric_id=ac_no, date=date,employee=employee,input_method = 'excel')
                                        if out_date_time.replace(tzinfo=pytz.UTC) >= attendance_object.in_time:
                                            pass
                                        else: 
                                            attendance_object.in_time = in_date_time
                                        # attendance_object.in_time = in_date_time
                                        attendance_object.out_time = out_date_time
                                        attendance_object.save()
                                else:
                                    attendance_log_models.AttendanceLogs.objects.create(
                                            biometric_id = ac_no,
                                            in_time = in_date_time,
                                            out_time = out_date_time,
                                            date = date,
                                            device_id = device,
                                            created_by = request.user,
                                            employee = employee,

                                            shift=employee.shift_name,
                                            input_method = 'excel'
                                        )
                            except:
                                pass
                                
                return redirect('attendance-index')     

        context = {
            'form': form,
            'user_permission_list':user_permission_list,
        }
        return render(request, 'attendance_app/attendance_with_file/import_file.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

def handle_uploaded_file(f):
    with open('some/file/name.txt', 'wb+') as destination:
        for chunk in f.chunks():
            destination.write(chunk)


class attendance_device_log_views(generics.GenericAPIView, mixins.ListModelMixin, mixins.CreateModelMixin, mixins.RetrieveModelMixin):

    queryset = attendance_divice_log_models.AttendanceDeviceLogs.objects.all()
    serializer_class = attendance_device_serializer.AttendanceDeviceLogSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'id'

    def get(self, request, id=None):
        if id:
            queryset = attendance_divice_log_models.AttendanceDeviceLogs.objects.filter(employee__biometric_id=id)
            serializer = attendance_device_serializer.AttendanceDeviceLogSerializer(queryset, many=True)
            return Response(serializer.data)
        else:
            return self.list(request)
    
    def post(self, request):
     
        return self.create(request)



def old_data_upload_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_device_log_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = attendance_device_log_forms.MotherAdminUploadFileForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            form = attendance_device_log_forms.SisterAdminUploadFileForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = attendance_device_log_forms.BranchAdminUploadFileForm()
            form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            form = attendance_device_log_forms.SuperUserUploadFileForm()
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = attendance_device_log_forms.MotherAdminUploadFileForm(request.POST, request.FILES)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = attendance_device_log_forms.SisterAdminUploadFileForm(request.POST, request.FILES)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = attendance_device_log_forms.BranchAdminUploadFileForm(request.POST, request.FILES)
                form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                form = attendance_device_log_forms.SuperUserUploadFileForm(request.POST, request.FILES)
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch_name = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch_name = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch_name = branch_models.Branches.objects.get(id =request.user.branch.id)

            
                try:
                    if (request.FILES['file'].name.split('.')[-1]=='xls'):

                        df=pd.read_excel(request.FILES['file'],engine="xlrd")
                       
                    else:
                        dataframe=pd.read_excel(request.FILES['file'])

                except:
                    messages.error(request, 'Sorry Please Import The File xlsx  Format or The File is Manipulated ')
                    context = {
                        'form': form,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request, 'attendance_app/old_data/index.html', context)
                device = form.cleaned_data['device']
                for i in range(len(dataframe)):
                        objects = dataframe.loc[i]
                        ac_no = int(objects['employee_code'])
                        date = objects['DATE']
                        if str(objects['IN']) == 'nan':
                            checkin='0'
                        else:
                            checkin=objects['IN']
                        if str(objects['OUT']) == 'nan':
                            checkout='0'
                        else:
                            checkout=objects['OUT']
                        status=objects['Status']
                        if str(objects['Pay. OT.']) == 'nan':
                            ot_pay='A'
                        else:
                            ot_pay=objects['Pay. OT.']
                        date = datetime.datetime.strptime(date,'%m-%d-%Y')
                        try:
                            get_biometric_id_employee = employee_models.BiometricIDs.objects.get(biometric_id=ac_no,device = device)                                
                            employee = employee_models.Employees.objects.get(id = get_biometric_id_employee.employee.id,branch=request.user.branch)
                        except:
                            continue
                        print('date',employee.joining_date ,employee.branch)
                        if str(checkin) != '0' and str(checkout) != '0':
                            if ot_pay != 'A':
                                print(employee)
                                print(ot_pay)
                                employee_models.Employees.objects.filter(id = get_biometric_id_employee.employee.id,branch=request.user.branch).update(over_time='Eligible')
                            if employee.joining_date <= date.date():
                                in_time=datetime.datetime.strptime(checkin,'%H:%M')
                                out_time = datetime.datetime.strptime(checkout,'%H:%M')
                                if status == 'Present':
                                    in_date_time=datetime.datetime.combine(date,in_time.time() )
                                    in_date_time=in_date_time.replace(tzinfo=pytz.UTC)
                                    if out_time.time() >= time(0, 0, 0) and out_time.time() < employee.shift_name.over_time_boundary:
                                        temp_date=date+timedelta(days=1)
                    
                                    else:
                                        temp_date=date
                                    out_date_time=datetime.datetime.combine(temp_date, out_time.time())
                                    out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                                    try:
                                        attendance_log_models.AttendanceLogs.objects.create(
                                        biometric_id = ac_no,
                                        in_time = in_date_time,
                                        out_time = out_date_time,
                                        date = date,
                                        device_id = device,
                                        created_by = request.user,
                                        employee = employee,
                                        shift=employee.shift_name,
                                        input_method = 'old_Data'
                                        )
                                    except:
                                        pass
                                else:
                                    in_date_time=datetime.datetime.combine(date,in_time.time() )
                                    in_date_time=in_date_time.replace(tzinfo=pytz.UTC)
                                    if out_time.time() >= time(0, 0, 0) and out_time.time() < employee.shift_name.over_time_boundary:
                                        temp_date=date+timedelta(days=1)
                    
                                    else:
                                        temp_date=date
                                    out_date_time=datetime.datetime.combine(temp_date, out_time.time())
                                    out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                                    try:
                                        attendance_log_models.AttendanceLogs.objects.create(
                                        biometric_id = ac_no,
                                        in_time = in_date_time,
                                        out_time = out_date_time,
                                        date = date,
                                        device_id = device,
                                        created_by = request.user,
                                        employee = employee,
                                        shift=employee.shift_name,
                                        input_method = 'old_Data'
                                        )
                                    except:
                                        pass
                        elif str(checkin) != '0' and str(checkout) == '0' and str(status) == 'Pr(Error)':
                            if employee.joining_date <= date.date():
                                print('date',employee.joining_date ,employee)
                                in_time=employee.shift_name.start_time 
                                out_time = employee.shift_name.end_time
                                if status == 'Pr(Error)':
                                    in_date_time=datetime.datetime.combine(date,in_time )
                                    in_date_time=in_date_time.replace(tzinfo=pytz.UTC)
                                    if out_time >= time(0, 0, 0) and out_time < employee.shift_name.over_time_boundary:
                                        temp_date=date+timedelta(days=1)
                    
                                    else:
                                        temp_date=date
                                    out_date_time=datetime.datetime.combine(temp_date, out_time)
                                    out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                                    try:
                                        attendance_log_models.AttendanceLogs.objects.create(
                                        biometric_id = ac_no,
                                        in_time = in_date_time,
                                        out_time = out_date_time,
                                        date = date,
                                        device_id = device,
                                        created_by = request.user,
                                        employee = employee,
                                        shift=employee.shift_name,
                                        input_method = 'old_Data'
                                        )
                                    except:
                                        pass

                        elif str(checkin) == '0' and str(checkout) == '0' and  str(status) == 'Wk. Holiday':
                            if holiday_setup_models.Holidays.objects.filter(branch__id=request.user.branch.id,date=date):
                                pass
                            else:
                                holiday_setup_models.Holidays.objects.create(branch=request.user.branch,date=date,description=status,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization)
                        elif str(checkin) == '0' and str(checkout) =='0' and  str(status) == 'ML Absent' or str(status) == 'CL Absent' or str(status) == 'EL Absent':
                            if status == 'ML Absent':
                                leave_type='SL'
                            elif status == 'CL Absent':
                                leave_type='CL'
                            elif status == 'EL Absent':
                                leave_type='EL'
                            if leave_models.LeaveAplications.objects.filter(employee=employee,  from_date=date,to_date=date): 
                                pass
                            else:
                                leave_models.LeaveAplications.objects.create(employee=employee,leave_type=leave_type,from_date=date,to_date=date,reason="Old Data , personal problem",status='Approved',approver=employee,work_handover=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,application_user=request.user)
                return redirect('attendance-index')     

        context = {
            'form': form,
            'user_permission_list':user_permission_list,
        }
        return render(request, 'attendance_app/old_data/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

def yagi_old_data_upload_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_device_log_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = attendance_device_log_forms.MotherAdminUploadFileForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            form = attendance_device_log_forms.SisterAdminUploadFileForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = attendance_device_log_forms.BranchAdminUploadFileForm()
            form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            form = attendance_device_log_forms.SuperUserUploadFileForm()
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = attendance_device_log_forms.MotherAdminUploadFileForm(request.POST, request.FILES)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = attendance_device_log_forms.SisterAdminUploadFileForm(request.POST, request.FILES)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = attendance_device_log_forms.BranchAdminUploadFileForm(request.POST, request.FILES)
                form.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                form = attendance_device_log_forms.SuperUserUploadFileForm(request.POST, request.FILES)
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch_name = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch_name = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch_name = branch_models.Branches.objects.get(id =request.user.branch.id)

            
                try:
                    if (request.FILES['file'].name.split('.')[-1]=='xls'):

                        df=pd.read_excel(request.FILES['file'],engine="xlrd")
                       
                    else:
                        dataframe=pd.read_excel(request.FILES['file'])

                except:
                    messages.error(request, 'Sorry Please Import The File xlsx  Format or The File is Manipulated ')
                    context = {
                        'form': form,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request, 'attendance_app/old_data/index.html', context)
                device = form.cleaned_data['device']
                for i in range(len(dataframe)):
                        objects = dataframe.loc[i]
                        ac_no = int(objects['id'])
                        date = objects['Dates']
                        if str(objects['In']) == 'nan':
                            checkin='0'
                        else:
                            checkin=objects['In']
                        if str(objects['Out']) == 'nan':
                            checkout='0'
                        else:
                            checkout=objects['Out']
                        status=objects['Day_Category']
                        remarks=objects['Remarks']
                        date = datetime.datetime.strptime(date,'%m-%d-%Y')
                        try:
                            get_biometric_id_employee = employee_models.BiometricIDs.objects.get(biometric_id=ac_no,device = device)                                
                            employee = employee_models.Employees.objects.get(id = get_biometric_id_employee.employee.id,branch=branch_name)
                        except:
                            continue
                        # print('employee',employee)
                        if status == 'Work Day':
                            if str(remarks) == 'Present' or str(remarks) == 'Late':
                                if str(checkin) != '0' and str(checkout) != '0':
                                    if employee.joining_date <= date.date():
                                        in_time=datetime.datetime.strptime(checkin,'%H:%M')
                                        out_time = datetime.datetime.strptime(checkout,'%H:%M')
                                        if remarks == 'Present':
                                            in_date_time=datetime.datetime.combine(date,in_time.time() )
                                            in_date_time=in_date_time.replace(tzinfo=pytz.UTC)
                                            if out_time.time() >= time(0, 0, 0) and out_time.time() < employee.shift_name.over_time_boundary:
                                                temp_date=date+timedelta(days=1)
                            
                                            else:
                                                temp_date=date
                                            out_date_time=datetime.datetime.combine(temp_date, out_time.time())
                                            out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                                            if in_date_time !=out_date_time:
                                                try:
                                                    attendance_log_models.AttendanceLogs.objects.create(
                                                    biometric_id = ac_no,
                                                    in_time = in_date_time,
                                                    out_time = out_date_time,
                                                    date = date,
                                                    device_id = device,
                                                    created_by = request.user,
                                                    employee = employee,
                                                    shift=employee.shift_name,
                                                    input_method = 'old_Data'
                                                    )
                                                except:
                                                    pass
                                            elif in_date_time == out_date_time:
                                                shift_name=working_shift_setup_models.WorkingShiftSetup.objects.get(id=28)
                                                try:
                                                    attendance_log_models.AttendanceLogs.objects.create(
                                                biometric_id = ac_no,
                                                in_time = in_date_time,
                                                out_time = out_date_time,
                                                date = date,
                                                device_id = device,
                                                created_by = request.user,
                                                employee = employee,
                                                shift=shift_name,
                                                input_method = 'old_Data'
                                                )
                                                except:
                                                    pass
                                        else:
                                            in_date_time=datetime.datetime.combine(date,in_time.time() )
                                            in_date_time=in_date_time.replace(tzinfo=pytz.UTC)
                                            if out_time.time() >= time(0, 0, 0) and out_time.time() < employee.shift_name.over_time_boundary:
                                                temp_date=date+timedelta(days=1)
                            
                                            else:
                                                temp_date=date
                                            out_date_time=datetime.datetime.combine(temp_date, out_time.time())
                                            out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                                            try:
                                                attendance_log_models.AttendanceLogs.objects.create(
                                                biometric_id = ac_no,
                                                in_time = in_date_time,
                                                out_time = out_date_time,
                                                date = date,
                                                device_id = device,
                                                created_by = request.user,
                                                employee = employee,
                                                shift=employee.shift_name,
                                                input_method = 'old_Data'
                                                )
                                            except:
                                                pass
                                elif str(checkin) != '0' and str(checkout) == '0' and str(remarks) == 'Pr(Error)':
                                    if employee.joining_date <= date.date():
                                        print('date',employee.joining_date ,employee)
                                        in_time=employee.shift_name.start_time 
                                        out_time = employee.shift_name.end_time
                                        if status == 'Pr(Error)':
                                            in_date_time=datetime.datetime.combine(date,in_time )
                                            in_date_time=in_date_time.replace(tzinfo=pytz.UTC)
                                            if out_time >= time(0, 0, 0) and out_time < employee.shift_name.over_time_boundary:
                                                temp_date=date+timedelta(days=1)
                            
                                            else:
                                                temp_date=date
                                            out_date_time=datetime.datetime.combine(temp_date, out_time)
                                            out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                                            try:
                                                attendance_log_models.AttendanceLogs.objects.create(
                                                biometric_id = ac_no,
                                                in_time = in_date_time,
                                                out_time = out_date_time,
                                                date = date,
                                                device_id = device,
                                                created_by = request.user,
                                                employee = employee,
                                                shift=employee.shift_name,
                                                input_method = 'old_Data'
                                                )
                                            except:
                                                pass
                            elif (str(checkin) == '0' and str(checkout) == '0') or  str(status) == 'Weekend':
                                # print('employee',employee)
                                if str(remarks) == 'Sick Leave' or str(remarks) == 'Casual Leave' or str(remarks) == 'Earn Leave' or str(remarks) == 'Maternity Leave':
                                    if remarks == 'Sick Leave':
                                        leave_type='SL'
                                    elif remarks == 'Casual Leave':
                                        leave_type='CL'
                                    elif remarks == 'Earn Leave':
                                        leave_type='EL'
                                    elif remarks == 'Maternity Leave':
                                        leave_type='ML'
                                    if leave_models.LeaveAplications.objects.filter(employee=employee,  from_date=date,to_date=date): 
                                        pass
                                    else:
                                        leave_models.LeaveAplications.objects.create(employee=employee,leave_type=leave_type,from_date=date,to_date=date,reason="Old Data , personal problem",status='Approved',approver=employee,work_handover=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,application_user=request.user)
                        elif str(checkin) != '0' and str(checkout) != '0' or  str(status) == 'Weekend':
                            if str(remarks) == 'Present' or str(remarks) == 'Late':
                                if str(checkin) != '0' and str(checkout) != '0':
                                    if employee.joining_date <= date.date():
                                        in_time=datetime.datetime.strptime(checkin,'%H:%M')
                                        out_time = datetime.datetime.strptime(checkout,'%H:%M')
                                        if remarks == 'Present':
                                            in_date_time=datetime.datetime.combine(date,in_time.time() )
                                            in_date_time=in_date_time.replace(tzinfo=pytz.UTC)
                                            if out_time.time() >= time(0, 0, 0) and out_time.time() < employee.shift_name.over_time_boundary:
                                                temp_date=date+timedelta(days=1)
                             
                                            else:
                                                temp_date=date
                                            out_date_time=datetime.datetime.combine(temp_date, out_time.time())
                                            out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                                            if in_date_time !=out_date_time:
                                                try:
                                                    attendance_log_models.AttendanceLogs.objects.create(
                                                    biometric_id = ac_no,
                                                    in_time = in_date_time,
                                                    out_time = out_date_time,
                                                    date = date,
                                                    device_id = device,
                                                    created_by = request.user,
                                                    employee = employee,
                                                    shift=employee.shift_name,
                                                    input_method = 'old_Data'
                                                    )
                                                except:
                                                    pass
                                            elif in_date_time == out_date_time:
                                                shift_name=working_shift_setup_models.WorkingShiftSetup.objects.get(id=28)
                                                try:
                                                    attendance_log_models.AttendanceLogs.objects.create(
                                                biometric_id = ac_no,
                                                in_time = in_date_time,
                                                out_time = out_date_time,
                                                date = date,
                                                device_id = device,
                                                created_by = request.user,
                                                employee = employee,
                                                shift=shift_name,
                                                input_method = 'old_Data'
                                                )
                                                except:
                                                    pass
                                        else:
                                            in_date_time=datetime.datetime.combine(date,in_time.time() )
                                            in_date_time=in_date_time.replace(tzinfo=pytz.UTC)
                                            if out_time.time() >= time(0, 0, 0) and out_time.time() < employee.shift_name.over_time_boundary:
                                                temp_date=date+timedelta(days=1)
                            
                                            else:
                                                temp_date=date
                                            out_date_time=datetime.datetime.combine(temp_date, out_time.time())
                                            out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                                            try:
                                                attendance_log_models.AttendanceLogs.objects.create(
                                                biometric_id = ac_no,
                                                in_time = in_date_time,
                                                out_time = out_date_time,
                                                date = date,
                                                device_id = device,
                                                created_by = request.user,
                                                employee = employee,
                                                shift=employee.shift_name,
                                                input_method = 'old_Data'
                                                )
                                            except:
                                                pass
                                elif str(checkin) != '0' and str(checkout) == '0' and str(remarks) == 'Pr(Error)':
                                    if employee.joining_date <= date.date():
                                        print('date',employee.joining_date ,employee)
                                        in_time=employee.shift_name.start_time 
                                        out_time = employee.shift_name.end_time
                                        if status == 'Pr(Error)':
                                            in_date_time=datetime.datetime.combine(date,in_time )
                                            in_date_time=in_date_time.replace(tzinfo=pytz.UTC)
                                            if out_time >= time(0, 0, 0) and out_time < employee.shift_name.over_time_boundary:
                                                temp_date=date+timedelta(days=1)
                            
                                            else:
                                                temp_date=date
                                            out_date_time=datetime.datetime.combine(temp_date, out_time)
                                            out_date_time=out_date_time.replace(tzinfo=pytz.UTC)
                                            try:
                                                attendance_log_models.AttendanceLogs.objects.create(
                                                biometric_id = ac_no,
                                                in_time = in_date_time,
                                                out_time = out_date_time,
                                                date = date,
                                                device_id = device,
                                                created_by = request.user,
                                                employee = employee,
                                                shift=employee.shift_name,
                                                input_method = 'old_Data'
                                                )
                                            except:
                                                pass
                        elif (str(checkin) == '0' and str(checkout) == '0') or  str(status) == 'Weekend':
                            print('employee',employee)
                            if str(remarks) == 'Sick Leave' or str(remarks) == 'Casual Leave' or str(remarks) == 'Earn Leave' or str(remarks) == 'Maternity Leave':
                                if remarks == 'Sick Leave':
                                    leave_type='SL'
                                elif remarks == 'Casual Leave':
                                    leave_type='CL'
                                elif remarks == 'Earn Leave':
                                    leave_type='EL'
                                elif remarks == 'Maternity Leave':
                                    leave_type='ML'
                                if leave_models.LeaveAplications.objects.filter(employee=employee,  from_date=date,to_date=date): 
                                    pass
                                else:
                                    leave_models.LeaveAplications.objects.create(employee=employee,leave_type=leave_type,from_date=date,to_date=date,reason="Old Data , personal problem",status='Approved',approver=employee,work_handover=employee,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,application_user=request.user)
                        elif  str(status) == 'Others' or str(status) == 'Weekend' :
                            if holiday_setup_models.Holidays.objects.filter(branch__id=branch_name.id,date=date):
                                pass
                            else:
                                holiday_setup_models.Holidays.objects.create(branch=branch_name,date=date,description=status,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization)

                return redirect('attendance-index')     

        context = {
            'form': form,
            'user_permission_list':user_permission_list,
        }
        return render(request, 'attendance_app/old_data/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})




# from datetime import datetime
def attendance_with_import_data_recovery_file_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_device_log_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
            
        if request.user.is_superuser == True:
            form = attendance_device_log_forms.SuperUserUploadRecoveryFileForm()
        else:
            return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
        if request.method == 'POST':

            if request.user.is_superuser == True:
                form = attendance_device_log_forms.SuperUserUploadRecoveryFileForm(request.POST, request.FILES)
                
            if form.is_valid():
                sister_organization = form.cleaned_data['sister_organization']
                branch_name = form.cleaned_data['branch']
                csv_file = request.FILES['file']

            # Read the CSV file
                try:
                    decoded_file = csv_file.read().decode('utf-8')
                    csv_data = csv.DictReader(decoded_file.splitlines())

                    for row in csv_data:
                        # Create an AttendanceLog object for each row
                        def parse_datetime(value):
                            if value and value.upper() != 'NULL':
                                return datetime.datetime.strptime(value, '%Y-%m-%d %H:%M:%S.%f')
                            return None
                            # Create an AttendanceLog object for each row
                        attendance_log_models.AttendanceLogs.objects.create(
                            biometric_id=row['biometric_id'],

                            device_id=row['device_id'],
                            in_time=datetime.datetime.strptime(row['in_time'], '%Y-%m-%d %H:%M:%S.%f'),
                            out_time=datetime.datetime.strptime(row['out_time'], '%Y-%m-%d %H:%M:%S.%f'),
                            date=datetime.datetime.strptime(row['date'], '%Y-%m-%d').date(),
                            created_by=row['created_by'],
                            updated_by=row['updated_by'],
                            employee_id=int(row['employee_id']),
                            input_method=row['input_method'],
                            actual_in_time=datetime.datetime.strptime(row['actual_in_time'], '%Y-%m-%d %H:%M:%S.%f') if row['actual_in_time'] else None,
                            actual_out_time=datetime.datetime.strptime(row['actual_out_time'], '%Y-%m-%d %H:%M:%S.%f') if row['actual_out_time'] else None,
                            # previous_in_time=datetime.strptime(row['previous_in_time'], '%Y-%m-%d %H:%M:%S.%f') if row['previous_in_time'] else None,
                            # previous_out_time=datetime.strptime(row['previous_out_time'], '%Y-%m-%d %H:%M:%S.%f') if row['previous_out_time'] else None,
                            previous_in_time=parse_datetime(row['previous_in_time']),
                            previous_out_time=parse_datetime(row['previous_out_time']),
                            log_deleted=row['log_deleted'] == '1',  # Assuming '1' means True
                            shift_id=int(row['shift_id']),
                            night_ot_deducat=int(row['night_ot_deducat']) if row['night_ot_deducat'] else None,
                            # final_out_time=datetime.strptime(row['final_out_time'], '%Y-%m-%d %H:%M:%S.%f') if row['final_out_time'] else None,
                            final_out_time=parse_datetime(row['final_out_time']),
                            # working_hour_controlled=float(row['working_hour_controled'])
                            working_hour_controled=row['working_hour_controled'] if row['working_hour_controled'] else None
                        )
                    messages.success(request, "CSV uploaded and data imported successfully!")
                    return redirect('attendance-index')  # Replace with your desired redirect
                except Exception as e:
                    messages.error(request, f"Error processing CSV file: {e}")
                        
                return redirect('attendance-index')     

        context = {
            'form': form,
            'user_permission_list':user_permission_list,
        }
        return render(request, 'attendance_app/attendance_with_file/recovery.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
