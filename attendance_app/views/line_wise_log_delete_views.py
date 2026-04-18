import random
from django.shortcuts import render,redirect, get_object_or_404
from ..models import attendance_log_models
from ..forms import line_wise_log_delete_forms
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
from payroll_app.models import payroll_models

@login_required
def line_wise_employee_log_delete_views(request):
    user_permission_list = permission_function.has_permissions(request)
    # 'salary_sheet_index' in user_permission_list
    if  request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True or request.user.user_type == 'Branch':
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = line_wise_log_delete_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            date_form = line_wise_log_delete_forms.AttendenceLogFilterDateForm()

        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = line_wise_log_delete_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            date_form = line_wise_log_delete_forms.AttendenceLogFilterDateForm()

        elif request.user.user_type == 'Branch':
            search_form = line_wise_log_delete_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id =request.user.branch.id)
            date_form = line_wise_log_delete_forms.AttendenceLogFilterDateForm()

        elif request.user.is_superuser == True:
            search_form = line_wise_log_delete_forms.SuperUserSearchLineWiseForms()
            date_form = line_wise_log_delete_forms.AttendenceLogFilterDateForm()
            
        if request.method == 'POST':
            if request.user.user_type == 'Mother_Organization_admin':
                search_form = line_wise_log_delete_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                date_form = line_wise_log_delete_forms.AttendenceLogFilterDateForm(request.POST)

            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = line_wise_log_delete_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                date_form = line_wise_log_delete_forms.AttendenceLogFilterDateForm(request.POST)

            elif request.user.user_type == 'Branch':
                search_form = line_wise_log_delete_forms.BranchAdminSearchLineWiseForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id =request.user.branch.id)
                date_form = line_wise_log_delete_forms.AttendenceLogFilterDateForm(request.POST)

            elif request.user.is_superuser == True:
                search_form = line_wise_log_delete_forms.SuperUserSearchLineWiseForms(request.POST)
                date_form = line_wise_log_delete_forms.AttendenceLogFilterDateForm(request.POST)
                
            if search_form.is_valid() and date_form.is_valid():
                
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                work_place = search_form.cleaned_data['work_place']
                date = date_form.cleaned_data['date']
             
                if branch is not None and department is not None and designation is not None and work_place is None:
                    salary_obj=payroll_models.SalarySheets.objects.filter(designation__id=designation.id,month=date.month,year=date.year,salary_submitted=True)
                    if salary_obj:
                        messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                        return redirect('line-wise-log-delete')
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date=date, employee__branch__id=branch.id, employee__designation__id=designation.id, log_deleted = False)
                    
                    context = {
                        'log_list_query':log_list_query,
                        'search_form': search_form,
                        'date_form':date_form,
                        'branch': branch,
                        'notification':notification,
                        'date':date,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'attendance_app/attendance_log/line_wise/index/index.html', context)
                
                elif branch is not None and department is not None and designation is None and  work_place is None:
                    salary_obj=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=date.month,year=date.year,salary_submitted=True)
                    if salary_obj:
                        messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                        return redirect('line-wise-log-delete')
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date=date, employee__branch__id=branch.id, employee__department__id=department.id, log_deleted = False)
                    
                  
        
                    context = {
                        'log_list_query':log_list_query,
                        'search_form': search_form,
                        'date_form':date_form,
                        'branch': branch,
                        'notification':notification,
                        'date':date,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'attendance_app/attendance_log/line_wise/index/index.html', context)
                
                elif branch is not None and department is  None and designation is None and  work_place is not None:
                    salary_obj=payroll_models.SalarySheets.objects.filter(employee__working_place__id=work_place.id,month=date.month,year=date.year,salary_submitted=True)
                    if salary_obj:
                        messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                        return redirect('line-wise-log-delete')
                    log_list_query = attendance_log_models.AttendanceLogs.objects.filter(date=date, employee__branch__id=branch.id, employee__working_place__id=work_place.id, log_deleted = False)
                    
                    context = {
                        'log_list_query':log_list_query,
                        'search_form': search_form,
                        'date_form':date_form,
                        'branch': branch,
                        'notification':notification,
                        'date':date,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'attendance_app/attendance_log/line_wise/index/index.html', context)
        
                else:
                    messages.error(request, 'please Select Department, Designation Or Work Place')
                    context = {
                        'search_form': search_form,
                        'date_form':date_form,
                    }
                    return render(request,'attendance_app/attendance_log/line_wise/index/index.html', context)

            
        context = {
            'search_form': search_form,
            'date_form':date_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'attendance_app/attendance_log/line_wise/index/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    

@login_required
def log_delete_view(request):
    try:
        log_quary = request.POST.getlist('delete_log')
        for log in log_quary:
            try:
                selected_attendance_log = attendance_log_models.AttendanceLogs.objects.get(id = log,log_deleted=False)  
                # print('selected_attendance_log',selected_attendance_log.employee) 
                selected_attendance_log.log_deleted = True
                selected_attendance_log.save()
                # return redirect('attendance-index')
            except:
                messages.error(request, 'Delete is not possible')
                return HttpResponseRedirect(reverse('line-wise-log-delete'))
        messages.success(request, 'Attendance  is Deleted')
        return redirect('line-wise-log-delete')
    except ValueError:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('line-wise-log-delete'))
   