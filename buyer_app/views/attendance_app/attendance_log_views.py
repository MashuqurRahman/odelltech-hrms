import random
from django.shortcuts import render,redirect, get_object_or_404
from attendance_app.models import attendance_log_models
from attendance_app.forms import global_forms
from attendance_app.forms import attendance_log_forms
from django.contrib.auth.decorators import login_required
from attendance_app.models import working_shift_setup_models
from hr_app.models import employee_models
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.core.serializers import serialize
from hr_app.models import employee_models
from datetime import  timedelta
from datetime import date
from django.urls import reverse
from django.http import HttpResponseRedirect
from hr_app.models import department_models,employee_models,attendance_device_models
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views import permission_function
import datetime
from django.http import JsonResponse
from django.db.models import F
from attendance_app.views import global_function
from django.db.models import Count
from hr_app.models import employee_models,movement_models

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
                print('log_list_query',log_list_query)
                try:
                    if from_date > to_date:
                        context = {
                            'search_form':search_form,
                            'date_filter_form': date_filter_form,
                            'user_permission_list': user_permission_list,

                        }
                        messages.error(request, 'Please from date greater than to date!!')
                        return render(request,'buyer_app/attendance_app/attendance_log/index/index.html',context)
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
                        
                        return render(request,'buyer_app/attendance_app/attendance_log/index/regular_user_index.html',context)
                    except:
                        messages.error(request, 'Sorry User You are not employee')
                        return render(request,'buyer_app/attendance_app/attendance_log/index/regular_user_index.html',context)

                
                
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
                            "out_time": log.out_time
                            
                        })
                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list': log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'buyer_app/attendance_app/attendance_log/index/index.html',context)
                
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
                            "out_time": log.out_time
                            
                        })

                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list': log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'buyer_app/attendance_app/attendance_log/index/index.html',context)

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
                            "out_time": log.out_time
                            
                        })


                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list': log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'buyer_app/attendance_app/attendance_log/index/index.html',context)
                
                
                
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
                            "out_time": log.out_time
                            
                        })

                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list': log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'buyer_app/attendance_app/attendance_log/index/index.html',context)
                
                if from_date != None and to_date != None and department == None and designation == None:
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date), employee__branch__id=branch.id, log_deleted = False)

                    log_list=[]
                    for log in log_list_query:
                        log_list.append({
                            'id': log.id,
                            'department': log.employee.department.name_en,
                            'designation':log.employee.designation.name_en,
                            'name': log.employee.name_en,
                            "in_time": log.in_time,
                            "out_time": log.out_time
                            
                        })

                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list':log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'buyer_app/attendance_app/attendance_log/index/index.html',context)
                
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
                            "out_time": log.out_time
                            
                        })

                    context = {
                        'log_list':log_list,
                        'search_form': search_form,
                        'date_filter_form': date_filter_form,
                        'attendance_log_list': log_list,
                        'user_permission_list': user_permission_list,
                        
                    }
                    
                    return render(request,'buyer_app/attendance_app/attendance_log/index/index.html',context)
        
        context = {
            'search_form':search_form,
            'date_filter_form': date_filter_form,
            'user_permission_list': user_permission_list,

        }
        return render(request,'buyer_app/attendance_app/attendance_log/index/index.html',context)
    else:
        context = {
            'user_permission_list': user_permission_list,
        }
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})
    

def log_create_view(request):
    user_permission_list = permission_function.has_permissions(request)
    # 'attendance_log_add' in user_permission_list 
    if request.user.user_type == 'Branch' or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            attendance_log_create_form = attendance_log_forms.MotherAdminAttendenceLogCreateForm()
            attendance_log_create_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            attendance_log_create_form = attendance_log_forms.SisterAdminAttendenceLogCreateForm()
            attendance_log_create_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            attendance_log_create_form = attendance_log_forms.BranchAdminAttendenceLogCreateForm()
            attendance_log_create_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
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
                attendance_log_create_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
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
                department = attendance_log_create_form.cleaned_data['department']
                employee = attendance_log_create_form.cleaned_data['employee']
                # device_id = attendance_log_create_form.cleaned_data['device_id']
                date = attendance_log_create_form.cleaned_data['date']
                time = attendance_log_create_form.cleaned_data['time']
                log_type = attendance_log_create_form.cleaned_data['log_type']
                
                date_input = date
                print(datetime.time(0,0), 'type', type(time))

                if log_type =='out' and time>=datetime.time(0,0) and time  <= employee.shift_name.over_time_boundary:
                    next_date = date + timedelta(days=1) 
                    date_time =  datetime.datetime.combine(next_date, time)
                else:
                    date_time =  datetime.datetime.combine(date, time)
                    

                
                # get_workings_shift = working_shift_setup_models.WorkingShiftSetup.objects.get(branch__id = branch.id)
                
                if employee is not None:
                    if log_type == 'in':
                        employee = employee
                        
                        if attendance_log_models.AttendanceLogs.objects.filter(date = date_input, employee__id = employee.id,log_deleted=False).exists():
                        
                            previous_attendance=attendance_log_models.AttendanceLogs.objects.get(date = date_input, employee__id = employee.id, log_deleted=False)
                            attendance_log_models.AttendanceLogs.objects.filter(date = date_input, employee__id = employee.id).update(
                                    date = date_input,
                                    previous_in_time=previous_attendance.in_time,
                                    in_time = date_time,
                                    # intime = date_time,
                                    updated_by = request.user.username,
                                    input_method = 'menually updated',

                                )
                            messages.success(request, 'Attendance Updated !!')
                            return redirect('attendance-create-buyer')
                        else:
                        
                            attendance_log_models.AttendanceLogs.objects.create(
                                biometric_id = employee_models.BiometricIDs.objects.filter(employee__id = employee.id)[0],
                                employee=employee,
                                # device_id = device_id,
                                date = date_input,
                                in_time = date_time,
                                # intime = date_time,
                                out_time = date_time,
                                created_by = request.user,
                                input_method = 'menually created',
                                )
                            messages.success(request, 'Attendance Created !!')
                            return redirect('attendance-create-buyer')
                    
                    if log_type == 'out':
                        
                        
                        # try:
                        #         get_attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date = date_input, employee__id = employee.id).update(
                        #         out_time = date_time       
                        #         )
                        #         return redirect('attendance-index')
                        # except:
                        #         pass
                                
                            
                        # employee=employee
                        # try:
                        #     get_attendance_log = attendance_log_models.AttendanceLogs.objects.get(date = date_input, employee__id = employee.id)
                        #     if get_attendance_log:
                        #         attendance_log_models.AttendanceLogs.objects.filter(date = date_input, employee__id = employee.id).update(
                        #             date = date_input,
                        #             out_time = date_time,
                        #             updated_by = request.user.username,
                        #         )
                        #         messages.success(request, 'Attendance Update !!')
                        #         return redirect('attendance-index')
                        # except:
                        #     pass
                        
                        if attendance_log_models.AttendanceLogs.objects.filter(date = date_input, employee__id = employee.id,log_deleted=False).exists():
                            attendance_log_models.AttendanceLogs.objects.filter(date = date_input, employee__id = employee.id,log_deleted=False).update(
                                    date = date_input,
                                    updated_by = request.user.username,
                                    out_time = date_time,
                                    input_method = 'menually updated',

                                    )
                            messages.warning(request, 'Attendance Updated !!')
                            
                            return redirect('attendance-create-buyer')


                        else:
                            attendance_log_models.AttendanceLogs.objects.create(
                                biometric_id = employee_models.BiometricIDs.objects.filter(employee__id = employee.id)[0],
                                employee=employee,
                                # device_id = device_id,
                                date = date_input,
                                in_time = date_time,
                                out_time = date_time,
                                created_by = request.user,
                                input_method = 'menually',
                                
                                )
                            messages.success(request, 'Attendance Created !!')
                            return redirect('attendance-create-buyer')
                
                if department is not None and employee is None:
                    if log_type == 'in':
                        employee_list = employee_models.Employees.objects.filter(department__id=department.id, branch__id = branch.id)
                        for employee in employee_list:
                            try:
                                get_attendance_log = attendance_log_models.AttendanceLogs.objects.get(date = date_input, employee__id = employee.id,log_deleted=False)
                                if get_attendance_log:
                                    attendance_log_models.AttendanceLogs.objects.filter(date = date_input, employee__id = employee.id,log_deleted=False).update(
                                        date = date_input,
                                        in_time = date_time,
                                        updated_by = request.user.username,
                                    )
                                    continue
                            except:
                                pass
                            
                            attendance_log_models.AttendanceLogs.objects.create(
                                biometric_id = employee_models.BiometricIDs.objects.get(employee__id = employee.id),
                                employee=employee,
                                # device_id = device_id,
                                date = date_input,
                                in_time = date_time,
                                out_time = date_time,
                                created_by = request.user,
                                input_method = 'menually',
                                log_deleted=False
                                )
                        messages.success(request, 'Attendance Created !!')
                        return redirect('attendance-index-buyer')
                    
                    if log_type == 'out':

                        # get_workings_shift = working_shift_setup_models.WorkingShiftSetup.objects.get(branch__id = branch.id)

                        employee_list=employee_models.Employees.objects.filter(department__id=department.id, branch__id = branch.id)
                        for employee in employee_list:
                            
                            if employee.shift_name.over_time_boundary > date_time.time():
                                previous_date = date_input - timedelta(days=1)
                                # try:
                                
                                get_attendance_log = attendance_log_models.AttendanceLogs.objects.filter(date = previous_date, employee__id = employee.id,log_deleted=False).update(
                                out_time = attendance_log_update_out_time(employee, date_time)       
                                )
                                continue
                                    # return redirect('attendance-index')
                                # except:
                                #     pass
                            
                            try:
                            
                                get_attendance_log = attendance_log_models.AttendanceLogs.objects.get(date = date_input, employee__id = employee.id,log_deleted=False)
                                if get_attendance_log:
                                    # if get_attendance_log.date == date_input:
                                    print('out time block ')
                                    print('attendance_log_update_out_time',attendance_log_update_out_time(employee, date_time).date())
                                    attendance_log_models.AttendanceLogs.objects.filter(date = date_input, employee__id = employee.id,log_deleted=False).update(
                                        date = date_input,
                                        out_time = attendance_log_update_out_time(employee, date_time),
                                        updated_by = request.user.username,
                                    )
                                    continue
                            except:
                                pass
                            
                            try:
                                attendance_log_models.AttendanceLogs.objects.create(
                                    biometric_id = employee_models.BiometricIDs.objects.get(employee__id = employee.id),
                                    employee=employee,
                                    # device_id = device_id,
                                    date = date_input,
                                    in_time = date_time,
                                    out_time = date_time,
                                    created_by = request.user,
                                    input_method = 'menually',
                                    log_deleted=False
                                    )
                            except:
                                pass
                        messages.success(request, 'Attendance Out Time !!')
                        return redirect('attendance-index-buyer')

                    
        context = {
            'form': attendance_log_create_form,
            'user_permission_list': user_permission_list
        }
        return render(request,'buyer_app/attendance_app/attendance_log/create/create.html',context)

    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})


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
    print("this view is calling")
    if 'attendance_log_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        get_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id=id,log_deleted=False)
        form = attendance_log_forms.SuperUserAttendenceLogUpdateForm(instance=get_attendance_log)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(id=get_attendance_log.employee.id).order_by('name_en')
        
        if request.method == 'POST':
            form = attendance_log_forms.SuperUserAttendenceLogUpdateForm(request.POST, instance=get_attendance_log)
            if form.is_valid():
                form = form.save(commit=False)
                form.input_method = 'menually'
                form.save()
                messages.success(request, 'Success: Attendance Update!!')
                return redirect('attendance-index-buyer')
        context = {
            'form': form,
            'user_permission_list':user_permission_list
        }
        return render(request, 'buyer_app/attendance_app/attendance_log/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})



@login_required
def log_delete_view(request,pk):
    print("MASUM")
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_log_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        try:
            selected_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id = pk,log_deleted=False)   
            selected_attendance_log.log_deleted = True
            selected_attendance_log.save()
            return redirect('attendance-index-buyer')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('department_index'))
    
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})
    
    
    
    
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
                request.session['attendance_log_sister'] = int(sister_organization.id)
                request.session['attendance_log_branch'] = int(branch.id)
                request.session['attendance_log_month'] = int(month)
                request.session['attendance_log_year'] = int(year)
                request.session['attendance_log_employee']=int(employee.id)
                return redirect('employee-wise-delete-index-buyer')
        context = {
            'year_wise_form': year_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'buyer_app/attendance_app/employee_wise_log_delate/index.html', context)
    
    return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list}) 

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
    return render(request, 'buyer_app/attendance_app/employee_wise_log_delate/delate_redirect_index.html', context)



@login_required
def employee_wise_log_delete_view(request,pk):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_log_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        # try:
        
        prev_log = attendance_log_models.AttendanceLogs.objects.get(id = pk)
        if attendance_log_models.AttendanceLogs.objects.filter(employee = prev_log.employee, date = prev_log.date, log_deleted = True).exists():
            
            log = attendance_log_models.AttendanceLogs.objects.filter(employee = prev_log.employee, date = prev_log.date, log_deleted = True).delete()
       
        # except:
            # try:
        
        selected_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id = pk,log_deleted=False)   
        selected_attendance_log.log_deleted = True
        selected_attendance_log.save()
        return redirect('employee-wise-delete-index-buyer')
            # except:
                # messages.error(request, 'Delete is not possible')
                # return HttpResponseRedirect(reverse('employee-wise-delete-index'))
    
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})
    