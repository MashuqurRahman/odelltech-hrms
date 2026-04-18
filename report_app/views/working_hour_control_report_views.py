
from calendar import monthrange
import pandas as pd
import gc
import datetime
from django.shortcuts import render
from ..forms import global_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models, department_models
from attendance_app.models import attendance_log_models
from . import global_function
from permission_app.views import permission_function
from mother_organization_app.models import branch_models, sister_organization_models

@login_required
def working_hour_control_report_index(request):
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
                # print(num_days)
                date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                date_with_name=[]
                
                weeken=0
                for date in date_list:
                    date_name={}
                    # print(type(date))
                    dt=date
                    day=f'{dt:%d}'
                    date_name['date']=day
                    day_name=f'{dt:%a}'
                    print('day_name',day_name)
                    if day_name=='Fri':
                        weeken+=1
                        date_name['week']='W'+str(weeken)
                    if date.day == num_days:
                        date_name['week']='W'+str(weeken+1)
                    date_name['name']=day_name
                    
                    date_with_name.append(date_name)

                report_list = []
                if branch is not None and department is not None and designation is not None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Fri':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                            elif date.day ==num_days:
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        user_dict.append(total_hour)
                        report_list.append(user_dict)
         
                if branch is not None and department is not None and designation is None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Fri':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                            elif date.day ==num_days:
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        user_dict.append(total_hour)
                        report_list.append(user_dict)
                        
                if branch is not None and department is None and designation is None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Fri':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                            elif date.day ==num_days:
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0                       
                        user_dict.append(total_hour)
                        report_list.append(user_dict)

                context = {
                'branch': branch,
                'sister_organization':sister_organization,
                'year_month_wise_form': year_month_wise_form,
                'search_form': search_form,
                'report_list': report_list,
                'day_of_month': date_with_name,
                'department': department,
                'designation': designation,
                'month': datetime.date(1900, month, 1).strftime('%B'),
                'year': year,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
                return render(request, 'report_app/working_hour_control_report/index.html', context)

        context = {
            'year_month_wise_form': year_month_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/working_hour_control_report/index.html', context)
    
    context = {
            'user_permission_list': user_permission_list,
        }
    return render(request, 'permission_app/permission_denied/index.html', context)



@login_required
def working_hour_control_report_index_thu_to_fri(request):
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
                # print(num_days)
                date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                date_with_name=[]
                
                weeken=0
                for date in date_list:
                    date_name={}
                    # print(type(date))
                    dt=date
                    day=f'{dt:%d}'
                    date_name['date']=day
                    day_name=f'{dt:%a}'
                    print('day_name',day_name)
                    if day_name=='Thu':
                        weeken+=1
                        date_name['week']='W'+str(weeken)
                    if date.day == num_days:
                        date_name['week']='W'+str(weeken+1)
                    date_name['name']=day_name
                    
                    date_with_name.append(date_name)

                report_list = []
                if branch is not None and department is not None and designation is not None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Thu':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                            elif date.day ==num_days:
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        user_dict.append(total_hour)
                        report_list.append(user_dict)
         
                if branch is not None and department is not None and designation is None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Thu':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                            elif date.day ==num_days:
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        user_dict.append(total_hour)
                        report_list.append(user_dict)
                        
                if branch is not None and department is None and designation is None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Thu':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                            elif date.day ==num_days:
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0                       
                        user_dict.append(total_hour)
                        report_list.append(user_dict)

                context = {
                'branch': branch,
                'sister_organization':sister_organization,
                'year_month_wise_form': year_month_wise_form,
                'search_form': search_form,
                'report_list': report_list,
                'day_of_month': date_with_name,
                'department': department,
                'designation': designation,
                'month': datetime.date(1900, month, 1).strftime('%B'),
                'year': year,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
                return render(request, 'report_app/working_hour_control_report/thu_to_fri_index.html', context)

        context = {
            'year_month_wise_form': year_month_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/working_hour_control_report/thu_to_fri_index.html', context)
    
    context = {
            'user_permission_list': user_permission_list,
        }
    return render(request, 'permission_app/permission_denied/index.html', context)







@login_required
def attendance_working_hour_control_view_index(request):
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
                date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                date_with_name=[]
                weeken=0
                for date in date_list:
                    date_name={}
                    # print(type(date))
                    dt=date
                    day=f'{dt:%d}'
                    date_name['date']=day
                    day_name=f'{dt:%a}'
                    print('day_name',day_name)
                    if day_name=='Fri':
                        weeken+=1
                        date_name['week']='W'+str(weeken)
                    date_name['name']=day_name
                    
                    date_with_name.append(date_name)

                report_list = []
                if branch is not None and department is not None and designation is not None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Fri':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        
                        user_dict.append(total_hour)
                        report_list.append(user_dict)
         
                if branch is not None and department is not None and designation is None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id,emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        # employee_ID=9968
                        # print(employee_ID)
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            print(date)
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    print('working_hour',working_hour)
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Fri':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        
                        user_dict.append(total_hour)
                        report_list.append(user_dict)
                        
                if branch is not None and department is None and designation is None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Fri':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        
                        user_dict.append(total_hour)
                        report_list.append(user_dict)

                context = {
                'branch': branch,
                'sister_organization':sister_organization,
                'year_month_wise_form': year_month_wise_form,
                'search_form': search_form,
                'report_list': report_list,
                'day_of_month': date_with_name,
                'department': department,
                'designation': designation,
                'month': datetime.date(1900, month, 1).strftime('%B'),
                'year': year,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
                return render(request, 'report_app/working_hour_control_report/attendance_index_view.html', context)

        context = {
            'year_month_wise_form': year_month_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/working_hour_control_report/attendance_index_view.html', context)
    
    context = {
            'user_permission_list': user_permission_list,
        }
    return render(request, 'permission_app/permission_denied/index.html', context)





@login_required
def attendance_working_hour_control_view_index_thu_to_fri(request):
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
                date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                date_with_name=[]
                weeken=0
                for date in date_list:
                    date_name={}
                    # print(type(date))
                    dt=date
                    day=f'{dt:%d}'
                    date_name['date']=day
                    day_name=f'{dt:%a}'
                    print('day_name',day_name)
                    if day_name=='Thu':
                        weeken+=1
                        date_name['week']='W'+str(weeken)
                    date_name['name']=day_name
                    
                    date_with_name.append(date_name)

                report_list = []
                if branch is not None and department is not None and designation is not None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Thu':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        
                        user_dict.append(total_hour)
                        report_list.append(user_dict)
         
                if branch is not None and department is not None and designation is None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id,emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        # employee_ID=9968
                        # print(employee_ID)
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            print(date)
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    print('working_hour',working_hour)
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Thu':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        
                        user_dict.append(total_hour)
                        report_list.append(user_dict)
                        
                if branch is not None and department is None and designation is None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                    for employee in employess:
                        employee_ID = employee.id
                        user_dict = []
                        
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                        # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
                        user_dict.append(employee.name_en)
                        user_dict.append(str(employee.employee_code))
                        total_hour=0
                        weekly_hour=0
                        for date in date_list:
                            atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
                            dt=date
                            day=f'{dt:%d}'
                            date_name['date']=day
                            day_name=f'{dt:%a}'
                            if atttendances_list:
                                for attendance in atttendances_list:
                                    working_hour= global_function.total_perday_working(attendance)/3600
                                    user_dict.append(round(working_hour))
                                    weekly_hour+=round(working_hour)
                                    total_hour+=round(working_hour)
                             
                            else:
                                user_dict.append(0)
                            if day_name == 'Thu':
                                user_dict.append(weekly_hour)
                                if weekly_hour>75:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        
                        user_dict.append(total_hour)
                        report_list.append(user_dict)

                context = {
                'branch': branch,
                'sister_organization':sister_organization,
                'year_month_wise_form': year_month_wise_form,
                'search_form': search_form,
                'report_list': report_list,
                'day_of_month': date_with_name,
                'department': department,
                'designation': designation,
                'month': datetime.date(1900, month, 1).strftime('%B'),
                'year': year,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
                return render(request, 'report_app/working_hour_control_report/attendance_index_thu_to_fri.html', context)

        context = {
            'year_month_wise_form': year_month_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/working_hour_control_report/attendance_index_thu_to_fri.html', context)
    
    context = {
            'user_permission_list': user_permission_list,
        }
    return render(request, 'permission_app/permission_denied/index.html', context)
