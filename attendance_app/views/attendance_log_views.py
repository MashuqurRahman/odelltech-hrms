import random
from django.shortcuts import render,redirect, get_object_or_404
from ..models import attendance_log_models
from ..forms import global_forms
from ..forms import attendance_log_forms
from django.contrib.auth.decorators import login_required
from attendance_app.models import working_shift_setup_models
from hr_app.models import employee_models,working_place_models
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.core.serializers import serialize
from hr_app.models import employee_models,leave_models
from datetime import  timedelta
from datetime import date
from django.urls import reverse
from django.http import HttpResponseRedirect
from hr_app.models import department_models,employee_models,attendance_device_models,holiday_setup_models
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views import permission_function
import datetime
from django.http import JsonResponse
from django.db.models import F
from . import global_function
from django.db.models import Count
from hr_app.models import employee_models,movement_models
import pandas as pd
import pytz
from datetime import date as today
from datetime import datetime as dt
utc = pytz.UTC
from payroll_app.models import benefites_models,payroll_models
@login_required
def attendence_log_index_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_log_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = attendance_log_forms.MotherAadminAttendenceLogSearchForm()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = attendance_log_forms.SisterAadminAttendenceLogSearchForm()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            search_form = attendance_log_forms.BranchAadminAttendenceLogSearchForm()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
            
        elif request.user.is_superuser == True:
            search_form = attendance_log_forms.SuperUserAttendenceLogSearchForm()
            date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)

        
        if request.method == 'POST':
            
            if request.user.user_type == 'Mother_Organization_admin':
                search_form = attendance_log_forms.MotherAadminAttendenceLogSearchForm(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = attendance_log_forms.SisterAadminAttendenceLogSearchForm(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = attendance_log_forms.BranchAadminAttendenceLogSearchForm(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = attendance_log_forms.SuperUserAttendenceLogSearchForm(request.POST)
                date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
            

            if search_form.is_valid() and date_filter_form.is_valid():
                # print('request.post', request.POST)
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                from_date=date_filter_form.cleaned_data['from_date']
                to_date=date_filter_form.cleaned_data['to_date']
                date_now=datetime.datetime.now().date()
                log_list_query = attendance_log_models.AttendanceLogs.objects.filter(employee__branch__id=branch.id,date=date_now, log_deleted = False)
                
             

                try:
                    if from_date > to_date:
                        context = {
                            'search_form':search_form,
                            'date_filter_form': date_filter_form,
                            'user_permission_list': user_permission_list,

                        }
                        messages.error(request, 'Please from date greater than to date!!')
                        return render(request,'attendance_app/attendance_log/index/index.html',context)
                except:
                    pass
                
                if from_date != None and to_date != None and request.user.user_type=='Regular':
                    try:
                        employee= employee_models.Employees.objects.get(user__id=request.user.id)
                        log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date), employee__id=employee.id, log_deleted = False)

                        log_list=[]
                        for log in log_list_query:
                            log_list.append({
                                'id': log.id,
                                'name': log.employee.name_en,
                                "in_time": log.in_time,
                                "out_time": log.out_time
                                
                            })
                        context = {
                            'log_list':log_list,
                            'search_form': search_form,
                            'date_filter_form': date_filter_form,
                            'attendance_log_list': log_list,
                            'user_permission_list': user_permission_list,
                            
                        }
                        
                        return render(request,'attendance_app/attendance_log/index/regular_user_index.html',context)
                    except:
                        messages.error(request, 'Sorry User You are not employee')
                        return render(request,'attendance_app/attendance_log/index/regular_user_index.html',context)

                
                
                if from_date != None and to_date != None and department != None and designation != None:
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date), employee__branch__id=branch.id, employee__designation__id=designation.id, log_deleted = False)
                    print('log_list_query',log_list_query)
                    log_list=[]
                    for log in log_list_query:
                        log_list.append({
                            'id': log.id,
                            'department': log.employee.department.name_en,
                            'designation':log.employee.designation.name_en,
                            'name': log.employee.name_en,
                            "in_time": log.in_time,
                            "out_time": log.out_time,
                            'date':log.date,
                            'code':log.employee.employee_code
                            
                        })
                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list': log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'attendance_app/attendance_log/index/index.html',context)
                
                if from_date == None and to_date == None and department != None and designation != None:
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date=date_now, employee__branch__id=branch.id, employee__designation__id=designation.id, log_deleted = False)

                    log_list=[]
                    for log in log_list_query:
                        log_list.append({
                            'id': log.id,
                            'department': log.employee.department.name_en,
                            'designation':log.employee.designation.name_en,
                            'name': log.employee.name_en,
                            "in_time": log.in_time,
                            "out_time": log.out_time,
                            'date':log.date,
                            'code':log.employee.employee_code,
                            
                        })

                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list': log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'attendance_app/attendance_log/index/index.html',context)

                if from_date == None and to_date == None and department != None and designation == None:
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date=date_now, employee__branch__id=branch.id, employee__department__id=department.id, log_deleted = False)

                    log_list=[]
                    for log in log_list_query:
                        log_list.append({
                            'id': log.id,
                            'department': log.employee.department.name_en,
                            'designation':log.employee.designation.name_en,
                            'name': log.employee.name_en,
                            "in_time": log.in_time,
                            "out_time": log.out_time,
                            'date':log.date,
                            'code':log.employee.employee_code
                            
                        })


                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list': log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'attendance_app/attendance_log/index/index.html',context)
                
                
                
                if from_date == None and to_date == None and department == None and designation == None:
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date=date_now, employee__branch__id=branch.id, log_deleted = False)

                    log_list=[]
                    for log in log_list_query:
                        log_list.append({
                            'id': log.id,
                            'department': log.employee.department.name_en,
                            'designation':log.employee.designation.name_en,
                            'name': log.employee.name_en,
                            "in_time": log.in_time,
                            "out_time": log.out_time,
                            'date':log.date,
                            'code':log.employee.employee_code
                            
                        })

                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list': log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'attendance_app/attendance_log/index/index.html',context)
                
                if from_date != None and to_date != None and department == None and designation == None:
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date), employee__branch__id=branch.id, log_deleted = False)

                    log_list=[]
                    for log in log_list_query:
                        # log.delete()
                        log_list.append({
                            'id': log.id,
                            'department': log.employee.department.name_en,
                            'designation':log.employee.designation.name_en,
                            'name': log.employee.name_en,
                            "in_time": log.in_time,
                            "out_time": log.out_time,
                            'date':log.date,
                            'code':log.employee.employee_code
                            
                        })

                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list':log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    return render(request,'attendance_app/attendance_log/index/index.html',context)
                if from_date != None and to_date != None and department != None and designation == None:
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date), employee__branch__id=branch.id, employee__department__id = department.id, log_deleted = False)

                    log_list=[]
                    for log in log_list_query:
                        log_list.append({
                            'id': log.id,
                            'department': log.employee.department.name_en,
                            'designation':log.employee.designation.name_en,
                            'name': log.employee.name_en,
                            "in_time": log.in_time,
                            "out_time": log.out_time,
                            'date':log.date,
                            'code':log.employee.employee_code
                            
                        })

                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list': log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'attendance_app/attendance_log/index/index.html',context)
        
        context = {
            'search_form':search_form,
            'date_filter_form': date_filter_form,
            'user_permission_list': user_permission_list,

        }
        return render(request,'attendance_app/attendance_log/index/index.html',context)
    else:
        context = {
            'user_permission_list': user_permission_list,
        }
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    

def log_create_view(request):
    print("test")
    user_permission_list = permission_function.has_permissions(request)
    # 'attendance_log_add' in user_permission_list 
    if request.user.user_type == 'Branch' or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            attendance_log_create_form = attendance_log_forms.MotherAdminAttendenceLogCreateForm()
            attendance_log_create_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            attendance_log_create_form = attendance_log_forms.SisterAdminAttendenceLogCreateForm()
            attendance_log_create_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            attendance_log_create_form.fields['employee'].queryset= employee_models.Employees.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            attendance_log_create_form = attendance_log_forms.BranchAdminAttendenceLogCreateForm()
            # attendance_log_create_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            # attendance_log_create_form.fields['device_id'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
            attendance_log_create_form.fields['employee'].queryset= employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser is True:
            attendance_log_create_form = attendance_log_forms.SuperUserAttendenceLogCreateForm()
        
        if request.method == 'POST':
            
            if request.user.user_type == 'Mother_Organization_admin':
                attendance_log_create_form = attendance_log_forms.MotherAdminAttendenceLogCreateForm(request.POST)
                attendance_log_create_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                attendance_log_create_form = attendance_log_forms.SisterAdminAttendenceLogCreateForm(request.POST)
                attendance_log_create_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                attendance_log_create_form = attendance_log_forms.BranchAdminAttendenceLogCreateForm(request.POST)
                # attendance_log_create_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                # attendance_log_create_form.fields['device_id'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser is True:
                attendance_log_create_form = attendance_log_forms.SuperUserAttendenceLogCreateForm(request.POST)
                

            if attendance_log_create_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = attendance_log_create_form.cleaned_data['sister_organization']
                    branch = attendance_log_create_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = attendance_log_create_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                # department = attendance_log_create_form.cleaned_data['department']
                employee = attendance_log_create_form.cleaned_data['employee']
                # device_id = attendance_log_create_form.cleaned_data['device_id']
                date = attendance_log_create_form.cleaned_data['date']
                in_time = attendance_log_create_form.cleaned_data['in_time']
                out_time = attendance_log_create_form.cleaned_data['out_time']
                
                date_input = date
                print('out_time',out_time)
                if out_time >=datetime.time(0,0) and out_time  <= employee.shift_name.over_time_boundary:
                    next_date = date + timedelta(days=1) 
                    out_time =  datetime.datetime.combine(next_date, out_time)
                    print('out_time',out_time)
                    in_time =datetime.datetime.combine(date, in_time)

                else:
                    in_time =datetime.datetime.combine(date, in_time)
                    out_time =  datetime.datetime.combine(date, out_time)

                salary_obj=payroll_models.SalarySheets.objects.filter(employee=employee,month=date.month,year=date.year,salary_submitted=True)
                if salary_obj:
                    messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                    return redirect('attendance-create')
                if employee is not None:
                    employee = employee
                    
                    if attendance_log_models.AttendanceLogs.objects.filter(date = date_input, employee__id = employee.id,log_deleted=False).exists():
                    
                        previous_attendance=attendance_log_models.AttendanceLogs.objects.get(date = date_input, employee__id = employee.id, log_deleted=False)
                        attendance_log_models.AttendanceLogs.objects.filter(date = date_input, employee__id = employee.id).update(
                                date = date_input,
                                previous_in_time=previous_attendance.in_time,
                                in_time = in_time,
                                actual_in_time = in_time,
                                out_time = out_time,
                                actual_out_time=out_time,
                                # intime = date_time,
                                updated_by = request.user.username,
                                input_method = 'menually updated',
                                shift = previous_attendance.shift

                            )
                        messages.success(request, 'Attendance Updated !!')
                        return redirect('attendance-create')
                    else:
                    
                        attendance_log_models.AttendanceLogs.objects.create(
                            biometric_id = employee_models.BiometricIDs.objects.filter(employee__id = employee.id)[0],
                            employee=employee,
                            # device_id = device_id,
                            date = date_input,
                            in_time =in_time,
                            # intime = date_time,
                            out_time = out_time,
                            created_by = request.user,
                            input_method = 'menually created',
                            shift = employee.shift_name
                            )
                        messages.success(request, 'Attendance Created !!')
                        return redirect('attendance-create')
        context = {
            'form': attendance_log_create_form,
            'user_permission_list': user_permission_list
        }
        return render(request,'attendance_app/attendance_log/create/create.html',context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


# def log_update_view(request, id):
#     get_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id=id)
#     form = attendance_log_forms.SuperUserAttendenceLogUpdateForm(instance=get_attendance_log)
#     form.fields['employee'].queryset = employee_models.Employees.objects.filter(id=get_attendance_log.employee.id).order_by('name_en')
    
#     if request.method == 'POST':
#         form = attendance_log_forms.SuperUserAttendenceLogUpdateForm(request.POST, instance=get_attendance_log)
#         if form.is_valid():
#             form.save()
#             messages.success(request, 'Success: Attendance Update!!')
#             return redirect('attendance-index')
#     context = {
#         'form': form
#     }
#     return render(request, 'attendance_app/attendance_log/update.html', context)



def log_update_view(request, id):
    user_permission_list = permission_function.has_permissions(request)
    print("this view is callingffklk")
    if 'attendance_log_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        get_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id=id,log_deleted=False)
        form = attendance_log_forms.SuperUserAttendenceLogUpdateForm(instance=get_attendance_log)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(id=get_attendance_log.employee.id).order_by('name_en')
        
        if request.method == 'POST':
            salary_obj=payroll_models.SalarySheets.objects.filter(employee=get_attendance_log.employee,month=get_attendance_log.date.month,year=get_attendance_log.date.year,salary_submitted=True)
            if salary_obj:
                messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                return redirect('attendance-update-hr',get_attendance_log.id)
            form = attendance_log_forms.SuperUserAttendenceLogUpdateForm(request.POST, instance=get_attendance_log)
            if form.is_valid():
                form = form.save(commit=False)
                form.input_method = 'menually'
                form.save()
                messages.success(request, 'Success: Attendance Update!!')
                return redirect('attendance-index')
        context = {
            'form': form,
            'user_permission_list':user_permission_list
        }
        return render(request, 'attendance_app/attendance_log/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def log_delete_view(request,pk):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_log_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        try:
            selected_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id = pk,log_deleted=False)   
            selected_attendance_log.log_deleted = True
            selected_attendance_log.save()
            return redirect('attendance-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('department_index'))
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    
    
    
    
def attendance_log_update_out_time(employee, out_time):
    print('type of employee', employee.name_en)
    minute_list_one = [59, 58,]
    minute_list_two = [0,1, 2,]
    selected_list=random.choice([1,2] )
    if employee.over_time == 'Eligible':
        if employee.shift_name.overtime_counting_process== 'minute_wise' and out_time.time()> employee.shift_name.end_time:
    
            if out_time.minute<=employee.shift_name.overtime_counting_mintue:
                if out_time.hour == employee.shift_name.end_time.hour:
                    minute=random.choice(minute_list_two)
                    out_time=out_time.replace(minute=minute)
                else:
                    if selected_list==1:
                        minute=random.choice(minute_list_one)
                        out_time=out_time.replace(hour=out_time.hour-1,minute=minute)
                    else:
                        minute=random.choice(minute_list_two)
                        out_time=out_time.replace(minute=minute)
        elif employee.shift_name.overtime_counting_process == 'hour_wise' and out_time.time()> employee.shift_name.end_time:

            if out_time.minute<=employee.shift_name.overtime_counting_mintue:
                if out_time.hour == employee.shift_name.end_time.hour:
                    minute=random.choice(minute_list_two)
                    out_time=out_time.replace(minute=minute)
                else:
                    if selected_list==1:
                        minute=random.choice(minute_list_one)
                        out_time=out_time.replace(hour=out_time.hour-1,minute=minute)
                    else:
                        minute=random.choice(minute_list_two)
                        out_time=out_time.replace(minute=minute)
            elif out_time.minute>=employee.shift_name.overtime_counting_mintue:
                minute=random.choice(minute_list_two)
                out_time=out_time.replace(hour=out_time.hour+1,minute=minute)
    return out_time

def ajax_employee_log_load(request):
        employee_id = request.GET.get('employee_id')
        date = request.GET.get('date')
        try:
            log = attendance_log_models.AttendanceLogs.objects.get(date = date, employee__id = employee_id,log_deleted=False)
            context={'employee':log.employee.name_en,'department':log.employee.department.name_en,'designation':log.employee.designation.name_en,'in_time':log.in_time.time(), 'out_time': log.out_time.time(),'date':date}

            
        except:
            employee = employee_models.Employees.objects.get(id=employee_id)
            context={'employee':employee.name_en,'department':employee.department.name_en,'designation':employee.designation.name_en,'in_time':"No Entry", 'out_time': "No Entry",'date':date}
        return JsonResponse(context)


@login_required
def employee_attendence_log_delate_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_log_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSingleEmployeeWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSingleEmployeeWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSingleEmployeeWiseForms()
            search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchSingleEmployeeWiseForms()
            year_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':
            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchSingleEmployeeWiseForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if year_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True:
                    mother_organization = search_form.cleaned_data['mother_organization']
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                    
                        
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                employee = search_form.cleaned_data['employee']
                month = year_wise_form.cleaned_data['month']
                month_number = year_wise_form.cleaned_data['month']
                year = year_wise_form.cleaned_data['year']
                year_leave = year_wise_form.cleaned_data['year']    
                if branch is None:
                    branch=employee.branch
                request.session['attendance_log_sister'] = int(sister_organization.id)
                request.session['attendance_log_branch'] = int(branch.id)
                request.session['attendance_log_month'] = int(month)
                request.session['attendance_log_year'] = int(year)
                request.session['attendance_log_employee']=int(employee.id)
                return redirect('employee-wise-delete-index')
        context = {
            'year_wise_form': year_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'attendance_app/employee_wise_log_delate/index.html', context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 

@login_required
def employee_attendence_log_delate_index_views(request):
    user_permission_list = permission_function.has_permissions(request)
    notification=global_function.notifications(request)
    branch_id=request.session['attendance_log_branch']
    month=request.session['attendance_log_month']
    year=request.session['attendance_log_year']
    employee=request.session['attendance_log_employee']
    atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee, date__year=year, date__month=month, log_deleted = False).order_by('date')
    context = {
        'employee': employee,
        'atttendances_list': atttendances_list,
        'notification':notification,
        'user_permission_list': user_permission_list,
        
    }
    return render(request, 'attendance_app/employee_wise_log_delate/delate_redirect_index.html', context)



@login_required
def employee_wise_log_delete_view(request,pk):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_log_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        # try:
        
        prev_log = attendance_log_models.AttendanceLogs.objects.get(id = pk)
        salary_obj=payroll_models.SalarySheets.objects.filter(employee=prev_log.employee,month=prev_log.date.month,year=prev_log.date.year,salary_submitted=True)
        if salary_obj:
            messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
            return redirect('employee-wise-delete-index')
        if attendance_log_models.AttendanceLogs.objects.filter(employee = prev_log.employee, date = prev_log.date, log_deleted = True).exists():
            
            log = attendance_log_models.AttendanceLogs.objects.filter(employee = prev_log.employee, date = prev_log.date, log_deleted = True).delete()
       
        # except:
            # try:
        
        selected_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id = pk,log_deleted=False)   
        selected_attendance_log.log_deleted = True
        selected_attendance_log.save()
        return redirect('employee-wise-delete-index')
            # except:
                # messages.error(request, 'Delete is not possible')
                # return HttpResponseRedirect(reverse('employee-wise-delete-index'))
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    



def ot_deducation_index_view(request):
    if request.user.user_type == 'Branch':
        if request.method == 'POST':
            form=attendance_log_forms.OTDeductionForm(request.POST)
            if form.is_valid():
                mother_organization_id = request.user.mother_organization.id
                sister_organization_id = request.user.sister_organization.id
                branch_id = request.user.branch.id
                from_date=form.cleaned_data['from_date']
                to_date=form.cleaned_data['to_date']
                year=from_date.year
                month=from_date.month
                employee=form.cleaned_data['employee']
                emplyment_status=form.cleaned_data['emplyment_status']
                input_Ot_hour=form.cleaned_data['Ot_hour']
                work_place=form.cleaned_data['work_place']
                if employee is None and work_place is None:
                    employee_list=employee_models.Employees.objects.filter(branch__id=request.user.branch_id,emplyment_status=emplyment_status,over_time='Eligible').exclude(joining_date__month=month,joining_date__year=year)
                    for employee in employee_list:
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=from_date, end=to_date)]
                        temp=0
                        for date in date_list:
                            attendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date=date, log_deleted = False)
                            if temp<=input_Ot_hour:
                                for attendance in attendances_list:
                                    req_hour=input_Ot_hour-temp
                                    hour_ot=global_function.per_day_over_time(attendance,holiday=False)
                                    actual_ot=hour_ot//3600
                                    if actual_ot>=req_hour:
                                        attendance.out_time=attendance.out_time-timedelta(hours=req_hour)
                                        attendance.save()
                                        temp+=req_hour
                                    else:
                                        attendance.out_time=attendance.out_time-timedelta(hours=actual_ot)
                                        attendance.save()
                                        temp+=actual_ot
                elif employee is None and work_place is not None:
                    employee_list=employee_models.Employees.objects.filter(branch__id=request.user.branch_id,emplyment_status=emplyment_status,over_time='Eligible',working_place=work_place.id).exclude(joining_date__month=month,joining_date__year=year)
                    for employee in employee_list:
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=from_date, end=to_date)]
                        temp=0
                        for date in date_list:
                            attendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date=date, log_deleted = False)
                            if temp<=input_Ot_hour:
                                for attendance in attendances_list:
                                    req_hour=input_Ot_hour-temp
                                    hour_ot=global_function.per_day_over_time(attendance,holiday=False)
                                    actual_ot=hour_ot//3600
                                    if actual_ot>=req_hour:
                                        attendance.out_time=attendance.out_time-timedelta(hours=req_hour)
                                        attendance.save()
                                        temp+=req_hour
                                    else:
                                        attendance.out_time=attendance.out_time-timedelta(hours=actual_ot)
                                        attendance.save()
                                        temp+=actual_ot
                elif employee is not None and work_place is None:
                    employee_list=employee_models.Employees.objects.filter(id=employee.id)
                    for employee in employee_list:
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=from_date, end=to_date)]
                        temp=0
                        for date in date_list:
                            print('date',date)
                            attendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date=date, log_deleted = False)
                            if temp<=input_Ot_hour:
                                for attendance in attendances_list:
                                    req_hour=input_Ot_hour-temp
                                    hour_ot=global_function.per_day_over_time(attendance,holiday=False)
                                    actual_ot=hour_ot//3600
                                    if actual_ot>=req_hour:
                                        attendance.out_time=attendance.out_time-timedelta(hours=req_hour)
                                        attendance.save()
                                        temp+=req_hour
                                    else:
                                        attendance.out_time=attendance.out_time-timedelta(hours=actual_ot)
                                        attendance.save()
                                        temp+=actual_ot
                context = {
                    'form': form,
                }
                return render(request,'attendance_app/otdeducaton/index.html',context)
        else:
            form=attendance_log_forms.OTDeductionForm()
            form.fields['employee'].queryset =employee_models.Employees.objects.filter(branch__id=request.user.branch_id)
            form.fields['work_place'].queryset=working_place_models.WorkingPlace.objects.filter(branch__id=request.user.branch_id)
            context={
                'form': form,
            }
            return render(request,'attendance_app/otdeducaton/index.html',context)
    elif request.user.user_type == 'Sister_Organization_admin':
        if request.method == 'POST':
            form=attendance_log_forms.OTDeductionForm(request.POST)
            if form.is_valid():
                mother_organization_id = request.user.mother_organization.id
                sister_organization_id = request.user.sister_organization.id
                branch_id = request.user.branch.id
                from_date=form.cleaned_data['from_date']
                to_date=form.cleaned_data['to_date']
                year=from_date.year
                month=from_date.month
                employee=form.cleaned_data['employee']
                emplyment_status=form.cleaned_data['emplyment_status']
                input_Ot_hour=form.cleaned_data['Ot_hour']
                work_place=form.cleaned_data['work_place']
                if employee is None and work_place is None:
                    employee_list=employee_models.Employees.objects.filter(branch__id=request.user.branch_id,emplyment_status=emplyment_status,over_time='Eligible').exclude(joining_date__month=month,joining_date__year=year)
                    for employee in employee_list:
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=from_date, end=to_date)]
                        temp=0
                        for date in date_list:
                            attendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date=date, log_deleted = False)
                            if temp<=input_Ot_hour:
                                for attendance in attendances_list:
                                    req_hour=input_Ot_hour-temp
                                    hour_ot=global_function.per_day_over_time(attendance,holiday=False)
                                    actual_ot=hour_ot//3600
                                    if actual_ot>=req_hour:
                                        attendance.out_time=attendance.out_time-timedelta(hours=req_hour)
                                        attendance.save()
                                        temp+=req_hour
                                    else:
                                        attendance.out_time=attendance.out_time-timedelta(hours=actual_ot)
                                        attendance.save()
                                        temp+=actual_ot
                elif employee is None and work_place is not None:
                    employee_list=employee_models.Employees.objects.filter(branch__id=request.user.branch_id,emplyment_status=emplyment_status,over_time='Eligible',working_place=work_place.id).exclude(joining_date__month=month,joining_date__year=year)
                    for employee in employee_list:
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=from_date, end=to_date)]
                        temp=0
                        for date in date_list:
                            attendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date=date, log_deleted = False)
                            if temp<=input_Ot_hour:
                                for attendance in attendances_list:
                                    req_hour=input_Ot_hour-temp
                                    hour_ot=global_function.per_day_over_time(attendance,holiday=False)
                                    actual_ot=hour_ot//3600
                                    if actual_ot>=req_hour:
                                        attendance.out_time=attendance.out_time-timedelta(hours=req_hour)
                                        attendance.save()
                                        temp+=req_hour
                                    else:
                                        attendance.out_time=attendance.out_time-timedelta(hours=actual_ot)
                                        attendance.save()
                                        temp+=actual_ot
                elif employee is not None and work_place is None:
                    employee_list=employee_models.Employees.objects.filter(id=employee.id)
                    for employee in employee_list:
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=from_date, end=to_date)]
                        temp=0
                        for date in date_list:
                            print('date',date)
                            attendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date=date, log_deleted = False)
                            if temp<=input_Ot_hour:
                                for attendance in attendances_list:
                                    req_hour=input_Ot_hour-temp
                                    hour_ot=global_function.per_day_over_time(attendance,holiday=False)
                                    actual_ot=hour_ot//3600
                                    if actual_ot>=req_hour:
                                        attendance.out_time=attendance.out_time-timedelta(hours=req_hour)
                                        attendance.save()
                                        temp+=req_hour
                                    else:
                                        attendance.out_time=attendance.out_time-timedelta(hours=actual_ot)
                                        attendance.save()
                                        temp+=actual_ot
                context = {
                    'form': form,
                }
                return render(request,'attendance_app/otdeducaton/index.html',context)
        else:
            form=attendance_log_forms.OTDeductionForm()
            form.fields['employee'].queryset =employee_models.Employees.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            form.fields['work_place'].queryset=working_place_models.WorkingPlace.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            context={
                'form': form,
            }
            return render(request,'attendance_app/otdeducaton/index.html',context)



def attendence_log_all_delete_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_log_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = attendance_log_forms.MotherAadminAttendenceLogSearchForm()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = attendance_log_forms.SisterAadminAttendenceLogSearchForm()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            search_form = attendance_log_forms.BranchAadminAttendenceLogSearchForm()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
            
        elif request.user.is_superuser == True:
            search_form = attendance_log_forms.SuperUserAttendenceLogDelateSearchForm()
            date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)

        
        if request.method == 'POST':
            
            if request.user.user_type == 'Mother_Organization_admin':
                search_form = attendance_log_forms.MotherAadminAttendenceLogSearchForm(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = attendance_log_forms.SisterAadminAttendenceLogSearchForm(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = attendance_log_forms.BranchAadminAttendenceLogSearchForm(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = attendance_log_forms.SuperUserAttendenceLogDelateSearchForm(request.POST)
                date_filter_form=global_forms.AttendenceLogFilterForm(request.POST)
            

            if search_form.is_valid() and date_filter_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                work_place = search_form.cleaned_data['work_place']
                from_date=date_filter_form.cleaned_data['from_date']
                to_date=date_filter_form.cleaned_data['to_date']
                date_now=datetime.datetime.now().date()




                
                try:
                    if from_date > to_date:
                        context = {
                            'search_form':search_form,
                            'date_filter_form': date_filter_form,
                            'user_permission_list': user_permission_list,

                        }
                        messages.error(request, 'Please from date greater than to date!!')
                        return render(request,'attendance_app/attendance_log/index/delete.html',context)
                except:
                    pass
                print('work_place',work_place)
                if work_place :
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date), employee__branch__id=branch.id,employee__working_place__id=work_place.id,)
                else:
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date), employee__branch__id=branch.id,)
                print('log_list_query',log_list_query)
                for item in log_list_query:
                    print('item',item)
                    item.delete()
                context = {
                    'search_form': search_form,
                    'date_filter_form': date_filter_form,
                    'user_permission_list': user_permission_list,
                    
                }
                
                return render(request,'attendance_app/attendance_log/index/delete.html',context)
        
        context = {
            'search_form':search_form,
            'date_filter_form': date_filter_form,
            'user_permission_list': user_permission_list,

        }
        return render(request,'attendance_app/attendance_log/index/delete.html',context)
    else:
        context = {
            'user_permission_list': user_permission_list,
        }
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    
