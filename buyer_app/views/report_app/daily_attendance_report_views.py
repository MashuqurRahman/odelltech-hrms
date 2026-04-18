
from calendar import monthrange
import pandas as pd
import gc
import datetime
from django.shortcuts import render
from report_app.forms import global_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models, department_models
from attendance_app.models import attendance_log_models
from buyer_app.views.report_app import global_function
from permission_app.views import permission_function
from mother_organization_app.models import branch_models, sister_organization_models

@login_required
def daily_attendence_report_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'daily_attendance_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchForms(request.POST)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if year_month_wise_form.is_valid() and search_form.is_valid():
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
                year = int(year_month_wise_form.cleaned_data['year'])
                month = int(year_month_wise_form.cleaned_data['month'])
                
                num_days = monthrange(year, month)[1]
                report_list = []
                if branch is not None and department is not None and designation is not None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = {}
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False)
                        for attendance in atttendances_list:
                            if attendance.date in date_list:
                                status = global_function.day_of_status(attendance)
                                user_dict[attendance.date.day] = status
                                date_list.remove(attendance.date)
                        
                        for date in date_list:
                            user_dict[date.day] = 'A'
                        
                        dictionary_items = user_dict.items()
                        user_dict = sorted(dictionary_items)
                        user_dict.insert(0,('employee_name', employee.name_en))
                        user_dict.insert(1,('employee_code', employee.employee_code))

                        report_list.append(user_dict)
                        
                if branch is not None and department is not None and designation is None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = {}
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False)
                        for attendance in atttendances_list:
                            if attendance.date in date_list:
                                status = global_function.day_of_status(attendance)
                                user_dict[attendance.date.day] = status
                                date_list.remove(attendance.date)
                        
                        for date in date_list:
                            user_dict[date.day] = 'A'
                        
                        dictionary_items = user_dict.items()
                        user_dict = sorted(dictionary_items)
                        user_dict.insert(0,('employee_name', employee.name_en))
                        user_dict.insert(1,('employee_code', employee.employee_code))

                        report_list.append(user_dict)
                        
                if branch is not None and department is None and designation is None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = {}
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False)
                        for attendance in atttendances_list:
                            if attendance.date in date_list:
                                status = global_function.day_of_status(attendance)
                                user_dict[attendance.date.day] = status
                                date_list.remove(attendance.date)
                        
                        for date in date_list:
                            user_dict[date.day] = 'A'
                        
                        dictionary_items = user_dict.items()
                        user_dict = sorted(dictionary_items)
                        user_dict.insert(0,('employee_name', employee.name_en))
                        user_dict.insert(1,('employee_code', employee.employee_code))

                        report_list.append(user_dict)

                context = {
                'branch': branch,
                'sister_organization':sister_organization,
                'year_month_wise_form': year_month_wise_form,
                'search_form': search_form,
                'report_list': report_list,
                'day_of_month': range(1, num_days+1),
                'department': department,
                'designation': designation,
                'month': datetime.date(1900, month, 1).strftime('%B'),
                'year': year,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
                return render(request, 'buyer_app/report_app/daily_attendance_report/index.html', context)

        context = {
            'year_month_wise_form': year_month_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'buyer_app/report_app/daily_attendance_report/index.html', context)
    
    context = {
            'user_permission_list': user_permission_list,
        }
    return render(request, 'permission_app/permission_denied/factory_index.html', context)




