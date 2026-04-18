import pandas 
from django.shortcuts import render
from ..forms import attedance_general_report_forms, global_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models
from attendance_app.models import attendance_log_models
from . import global_function
from hr_app.models import holiday_setup_models, leave_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.urls import reverse

from permission_app.views import permission_function

from django.contrib import messages
from django.http import HttpResponseRedirect

from datetime import datetime
from datetime import date as dte

@login_required
def attendance_general_reports_index(request):
 
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_general_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            date_form = attedance_general_report_forms.AttendanceGeneralReportForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            date_form = attedance_general_report_forms.AttendanceGeneralReportForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            date_form = attedance_general_report_forms.AttendanceGeneralReportForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchForms()
            date_form = attedance_general_report_forms.AttendanceGeneralReportForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                date_form = attedance_general_report_forms.AttendanceGeneralReportForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                date_form = attedance_general_report_forms.AttendanceGeneralReportForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                date_form = attedance_general_report_forms.AttendanceGeneralReportForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchForms(request.POST)
                date_form = attedance_general_report_forms.AttendanceGeneralReportForm(request.POST)
                
            if date_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch_name = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch_name = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch_name = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                department_name = search_form.cleaned_data['department']
                designation_name = search_form.cleaned_data['designation']
                from_date = date_form.cleaned_data['from_date']
                to_date = date_form.cleaned_data['to_date']
                report = []
                
                if from_date > to_date:
                    context = {
                    'date_form': date_form,
                    'search_form': search_form,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    }
                    messages.error(request, 'Please from date greater than to date!!')
                    return render(request, 'report_app/attendance_general_report/index.html', context)
                    

                if branch_name is not None and department_name is not None and designation_name is not None:
                    employess = employee_models.Employees.objects.filter(branch__id = branch_name.id, department__id = department_name.id, designation__id = designation_name.id, emplyment_status = 'running')
                    
                    holidays = holiday_setup_models.Holidays.objects.filter(date__gte=from_date, date__lte = to_date, branch__id=branch_name.id)
                    holidays_date = []
                    for holiday in holidays:
                        holidays_date.append(holiday.date)
                                        
                    working_number = global_function.working_days(from_date, to_date)
                    work_day = working_number - len(holidays)
                    for employee in employess:
                        #print('work_place',work_place)
                        attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__gte=from_date, date__lte = to_date,log_deleted = False)
                        # attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee=employee,date__gte=from_date)
                        user_list =	{}
                        if employee.employee_code is None:
                            user_list["employee_code"] = employee.auto_employee_code
                        else:
                            user_list["employee_code"] = employee.employee_code
                        user_list["employee_name"] = employee.name_en
                        user_list["work_place"] = employee.work_place
                        user_list["work_day"] = work_day
                        user_list["holiday"] = len(holidays)
                        leaves_date_list = []
                        # try:
                        leaves = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__gte=from_date, to_date__lte=to_date).exclude(leave_type='UL')
                        for leave in leaves:
                            leave_from_date = leave.from_date
                            leave_to_date = leave.to_date
                            leaves_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(leave_from_date,leave_to_date)]
                        
                        
                        employee_leaves = []
                        for date in leaves_date_list:
                            employee_leaves.append(datetime.strptime(date, '%Y-%m-%d').date())
                        
                        late = global_function.day_wise_late_time(employee, attendance_logs, holidays_date, employee_leaves)
                        # late = global_function.day_wise_late_time(employee, attendance_logs, holidays_date, leaves_date_list)
                        mm,ss=divmod(late, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["late"] = str('{}:{}'.format(int(hh),int(mm)))
                        
                        early = global_function.early_time(employee, attendance_logs)
                        mm,ss=divmod(early, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["early"] = str('{}:{}'.format(int(hh),int(mm)))
                        
                        over_time = global_function.day_wise_over_time(employee, attendance_logs, holidays_date)
                        mm,ss=divmod(over_time, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["over"] = str('{}:{}'.format(int(hh),int(mm)))
                        
                        working_time = global_function.working_time(employee, attendance_logs, holidays_date)
                        mm,ss=divmod(working_time, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["working_hours"] = str('{}:{}'.format(int(hh),int(mm)))

                        report.append(user_list) 
                    context = {
                        'report_list': report,
                        'department': department_name,
                        'designation': designation_name,
                        'date_form': date_form,
                        'search_form': search_form,
                        'to_date': to_date,
                        'from_date': from_date,
                        'branch': branch_name,
                        'sister_organization':sister_organization,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        }
                    return render(request, 'report_app/attendance_general_report/index.html', context)
            
            
                if branch_name is not None and department_name is not None and designation_name is None:
                    employess = employee_models.Employees.objects.filter(branch__id = branch_name.id, department__id = department_name.id, emplyment_status = 'running')
                    
                    holidays = holiday_setup_models.Holidays.objects.filter(date__gte=from_date, date__lte = to_date, branch__id=branch_name.id)
                    holidays_date = []
                    for holiday in holidays:
                        holidays_date.append(holiday.date)
                        
                    working_number = global_function.working_days(from_date, to_date)
                    work_day = working_number - len(holidays)
                    for employee in employess:
                        attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__gte=from_date, date__lte = to_date,log_deleted = False)
                        user_list =	{}
                        if employee.employee_code is None:
                            user_list["employee_code"] = employee.auto_employee_code
                        else:
                            user_list["employee_code"] = employee.employee_code
                        user_list["employee_name"] = employee.name_en
                        user_list["work_place"] = employee.work_place
                        user_list["work_day"] = work_day
                        user_list["holiday"] = len(holidays)

                        leaves_date_list = []
                        try:
                            leaves = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__gte=from_date, to_date__lte=to_date).exclude(leave_type='UL')
                            for leave in leaves:
                                leave_from_date = leave.from_date
                                leave_to_date = leave.to_date
                                leaves_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(leave_from_date,leave_to_date)]
                        except:
                            pass
                        employee_leaves = []
                        for date in leaves_date_list:
                            employee_leaves.append(datetime.strptime(date, '%Y-%m-%d').date())
                        
                        late = global_function.day_wise_late_time(employee, attendance_logs, holidays_date, employee_leaves)
                        # late = global_function.day_wise_late_time(employee, attendance_logs, holidays_date, leaves_date_list)
                        mm,ss=divmod(late, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["late"] = str('{}:{}'.format(int(hh),int(mm)))
                        
                        early = global_function.early_time(employee, attendance_logs)
                        mm,ss=divmod(early, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["early"] = str('{}:{}'.format(int(hh),int(mm)))
                        
                        over_time = global_function.day_wise_over_time(employee, attendance_logs, holidays_date)
                        mm,ss=divmod(over_time, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["over"] = str('{}:{}'.format(int(hh),int(mm)))
                        
                        working_time = global_function.working_time(employee, attendance_logs, holidays_date)
                        mm,ss=divmod(working_time, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["working_hours"] = str('{}:{}'.format(int(hh),int(mm)))

                        report.append(user_list) 
                

                    context = {
                        'report_list': report,
                        'department': department_name,
                        'designation': designation_name,
                        'date_form': date_form,
                        'search_form': search_form,
                        'to_date': to_date,
                        'from_date': from_date,
                        'branch': branch_name,
                        'sister_organization':sister_organization,
                        'notification':notification,
                        'user_permission_list': user_permission_list
                        }
                    return render(request, 'report_app/attendance_general_report/index.html', context)
                
                if branch_name is not None and department_name is None and designation_name is None:
                    employess = employee_models.Employees.objects.filter(branch__id = branch_name.id, emplyment_status = 'running')
                    
                    holidays = holiday_setup_models.Holidays.objects.filter(date__gte=from_date, date__lte = to_date, branch__id=branch_name.id)
                    holidays_date = []
                    for holiday in holidays:
                        holidays_date.append(holiday.date)
                        
                    working_number = global_function.working_days(from_date, to_date)
                    work_day = working_number - len(holidays)
                    
                    for employee in employess:
                        
                        attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__gte=from_date, date__lte = to_date,log_deleted = False)
                        user_list =	{}
                        if employee.employee_code is None:
                            user_list["employee_code"] = employee.auto_employee_code
                        else:
                            user_list["employee_code"] = employee.employee_code
                        user_list["employee_name"] = employee.name_en
                        user_list["work_place"] = employee.work_place
                        user_list["work_day"] = work_day
                        user_list["holiday"] = len(holidays)

                        leaves_date_list = []
                        try:
                            leaves = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__gte=from_date, to_date__lte=to_date).exclude(leave_type='UL')
                            for leave in leaves:
                                leave_from_date = leave.from_date
                                leave_to_date = leave.to_date
                                leaves_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(leave_from_date,leave_to_date)]
                        except:
                            pass
                        
                        employee_leaves = []
                        for date in leaves_date_list:
                            employee_leaves.append(datetime.strptime(date, '%Y-%m-%d').date())
                        
                        late = global_function.day_wise_late_time(employee, attendance_logs, holidays_date, employee_leaves)
                        # late = global_function.day_wise_late_time(employee, attendance_logs, holidays_date, leaves_date_list)
                        mm,ss=divmod(late, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["late"] = str('{}:{}'.format(int(hh),int(mm)))
                        
                        early = global_function.early_time(employee, attendance_logs)
                        mm,ss=divmod(early, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["early"] = str('{}:{}'.format(int(hh),int(mm)))
                        
                        over_time = global_function.day_wise_over_time(employee, attendance_logs, holidays_date)
                        mm,ss=divmod(over_time, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["over"] = str('{}:{}'.format(int(hh),int(mm)))
                        
                        working_time = global_function.working_time(employee, attendance_logs, holidays_date)
                        mm,ss=divmod(working_time, 60)
                        hh,mm = divmod(mm, 60)
                        user_list["working_hours"] = str('{}:{}'.format(int(hh),int(mm)))

                        report.append(user_list) 

                    context = {
                        'report_list': report,
                        'department': department_name,
                        'designation': designation_name,
                        'date_form': date_form,
                        'search_form': search_form,
                        'to_date': to_date,
                        'from_date': from_date,
                        'branch': branch_name,
                        'sister_organization':sister_organization,
                        'user_permission_list': user_permission_list,
                        }
                    return render(request, 'report_app/attendance_general_report/index.html', context)
        
        context = {
            'date_form': date_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/attendance_general_report/index.html', context)

    context = {
        'date_form': date_form,
        'search_form': search_form,
        'notification':notification,
        'user_permission_list': user_permission_list,
        }
    return render(request, 'permission_app/permission_denied/index.html', context)