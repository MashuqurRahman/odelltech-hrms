
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..forms import global_forms
from . import global_function
from hr_app.models import employee_models, holiday_setup_models,department_models
from attendance_app.models import attendance_log_models
from django.contrib import messages
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from permission_app.views import permission_function

@login_required
def holidays_attendance_report_views(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'holiday_attendance_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            date_wise_form = global_forms.DateWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            date_wise_form = global_forms.DateWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            date_wise_form = global_forms.DateWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchForms()
            date_wise_form = global_forms.DateWiseForm()
            
        if request.method == 'POST':
            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                date_wise_form = global_forms.DateWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                date_wise_form = global_forms.DateWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                date_wise_form = global_forms.DateWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchForms(request.POST)
                date_wise_form = global_forms.DateWiseForm(request.POST)
                
            if date_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id= request.user.sister_organization.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                from_date = date_wise_form.cleaned_data['from_date']
                to_date = date_wise_form.cleaned_data['to_date']

                
                if from_date > to_date:
                    context = {
                        'date_wise_form': date_wise_form,
                        'search_form': search_form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    messages.error(request, 'Please from date greater than to date!!')
                    return render(request, 'report_app/holidays_attendance_report/index.html', context) 
                
                if branch is not None and department is not None and designation is not None:
                    report_list = []
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                    holidays = holiday_setup_models.Holidays.objects.filter(date__range=(from_date,to_date), branch__id=branch.id)
                    holidays_date = []
                    for holiday in holidays:
                        holidays_date.append(holiday.date)
                    for employee in employess:
                        user_dict = {}
                        user_dict['code'] = employee.employee_code
                        user_dict['name'] = employee.name_en
                        user_dict['department'] = employee.department.name_en
                        user_dict['designation'] = employee.designation.name_en
                        employee_ID = employee.id
                        
                        atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__range=(from_date,to_date),log_deleted = False)
            
                        for attendance in atttendances_list:
                            if attendance.date in holidays_date:
                                working_time = global_function.holiday_working_time(attendance)
                                mm,ss=divmod(working_time, 60)
                                hh,mm = divmod(mm, 60)
                                user_dict['working_time'] = f'{int(hh)}h {int(mm)}m'
                                user_dict['date'] = attendance.date
                                user_dict['status'] = 'P'
                                report_list.append(user_dict)

                    context = {
                        'date_wise_form': date_wise_form,
                        'report_list': report_list,
                        'search_form': search_form,
                        'from_date': from_date,
                        'to_date': to_date,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'report_app/holidays_attendance_report/index.html', context)
                
                
                
                if branch is not None and department is not None and designation is None:
                    report_list = []
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                    holidays = holiday_setup_models.Holidays.objects.filter(date__range=(from_date,to_date), branch__id=branch.id)
                    holidays_date = []
                    for holiday in holidays:
                        holidays_date.append(holiday.date)
                    for employee in employess:
                        user_dict = {}
                        user_dict['code'] = employee.employee_code
                        user_dict['name'] = employee.name_en
                        user_dict['department'] = employee.department.name_en
                        user_dict['designation'] = employee.designation.name_en
                        employee_ID = employee.id
                        
                        atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__range=(from_date,to_date),log_deleted = False)
            
                        for attendance in atttendances_list:
                            if attendance.date in holidays_date:
                                working_time = global_function.holiday_working_time(attendance)
                                mm,ss=divmod(working_time, 60)
                                hh,mm = divmod(mm, 60)
                                user_dict['working_time'] = f'{int(hh)}h {int(mm)}m'
                                user_dict['date'] = attendance.date
                                user_dict['status'] = 'P'
                                report_list.append(user_dict)

                    context = {
                        'date_wise_form': date_wise_form,
                        'report_list': report_list,
                        'search_form': search_form,
                        'from_date': from_date,
                        'to_date': to_date,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'report_app/holidays_attendance_report/index.html', context)
                
                
                
                if branch is not None and department is None and designation is None:
                    report_list = []
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                    holidays = holiday_setup_models.Holidays.objects.filter(date__range=(from_date,to_date), branch__id=branch.id)
                    holidays_date = []
                    for holiday in holidays:
                        holidays_date.append(holiday.date)
                    for employee in employess:
                        user_dict = {}
                        user_dict['code'] = employee.employee_code
                        user_dict['name'] = employee.name_en
                        user_dict['department'] = employee.department.name_en
                        user_dict['designation'] = employee.designation.name_en
                        employee_ID = employee.id
                        
                        atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__range=(from_date,to_date),log_deleted = False)
            
                        for attendance in atttendances_list:
                            if attendance.date in holidays_date:
                                working_time = global_function.holiday_working_time(attendance)
                                mm,ss=divmod(working_time, 60)
                                hh,mm = divmod(mm, 60)
                                user_dict['working_time'] = f'{int(hh)}h {int(mm)}m'
                                user_dict['date'] = attendance.date
                                user_dict['status'] = 'P'
                                report_list.append(user_dict)

                    context = {
                        'date_wise_form': date_wise_form,
                        'report_list': report_list,
                        'search_form': search_form,
                        'from_date': from_date,
                        'to_date': to_date,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'report_app/holidays_attendance_report/index.html', context)
                       
        context = {
            'date_wise_form': date_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/holidays_attendance_report/index.html', context)                
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 