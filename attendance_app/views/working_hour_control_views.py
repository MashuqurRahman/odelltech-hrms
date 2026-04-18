from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..forms import workgin_setup_forms,global_forms,working_hour_control_forms
from ..models import working_shift_setup_models,attendance_log_models
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from report_app.views import global_function
from attendance_app .models import working_shift_setup_models,attendance_log_models,roaster_group_models,roaster_plan_models
from hr_app.models import employee_models,department_models,working_place_models,holiday_setup_models
from permission_app.views import permission_function
from django.http import HttpResponse
from payroll_app.models import payroll_models
import random
from datetime import timedelta,datetime
from calendar import monthrange
import pandas as pd
from attendance_app.views import global_function as attendance_global_function
@login_required
def data_pruning_create_view(request):
    get_working_hour_control=working_shift_setup_models.WorkHourControllers.objects.get(branch=request.user.branch)
    form=working_hour_control_forms.BranchUserDataPruningForm(instance=get_working_hour_control)
    form.fields['Work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id =request.user.branch.id)
    if request.method == 'POST':
        form=working_hour_control_forms.BranchUserDataPruningForm(request.POST,instance=get_working_hour_control)
        if form.is_valid():
            branch_id = request.user.branch
            month=form.cleaned_data['month'] 
            year=form.cleaned_data['year'] 
            working_place=form.cleaned_data['Work_place'] 
            employee_list=employee_models.Employees.objects.filter(working_place=working_place)
            # employee_list=employee_models.Employees.objects.filter(id=3275)
            for employee in employee_list:
                print('employee',employee)
                holidays = holiday_setup_models.Holidays.objects.filter(date__gte = employee.joining_date, branch__id = employee.branch.id,date__month=month,date__year=year)

                # print('roaster_holiday_list',list(roaster_holiday_list))

                temp_holiday_date = []

                if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
                    left_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id)
                    holidays = holiday_setup_models.Holidays.objects.filter(date__month=month,date__year=year,date__gte = employee.joining_date, date__lte = left_employee.leftee_date,  branch__id = employee.branch.id)
                for holiday in holidays:
                    temp_holiday_date.append(holiday.date)
                # print('holiday_date1',len(holiday_date))=[]
                roaster_holiday_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,date__gte = employee.joining_date,employee=employee,group_plan__type='holiday').values_list('date',flat=True)
                if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
                    roaster_holiday_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,date__gte = employee.joining_date,employee=employee,group_plan__type='holiday',date__lte = left_employee.leftee_date).values_list('date',flat=True)
                holiday_date=[]
                if roaster_holiday_list:

                    # temp_holiday_date=[]
                    print('dd')
                else:
                    
                    holiday_date=[]
                    for item in holidays:
                        holiday_date.append(item.date)
                try:
                    employee_group_obj=roaster_group_models.EmployeeGroups.objects.get(employee=employee)
                    roaster_holiday_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,date__gte = employee.joining_date,group_plan__type='holiday',employee=employee).values_list('date',flat=True)
                    if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
                        roaster_holiday_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,date__gte = employee.joining_date,employee=employee,group_plan__type='holiday',date__lte = left_employee.leftee_date).values_list('date',flat=True)
                    temp_date_list=[]
                    for item in temp_holiday_date:
                        if not roaster_plan_models.EmployeeGroupHistories.objects.filter(date=item,employee=employee).exists():
                            temp_date_list.append(item)
                    
                    holiday_date =  temp_date_list
                    for date in roaster_holiday_list:
                        holiday_date.append(date)
                except:
                    pass
                all_date_list=[]
                work_hour_check=attendance_global_function.work_hour_check_weakly(employee,month,year,get_working_hour_control)
                # print('work_hour_check',work_hour_check)
                for item_date in work_hour_check:
                    # print('item_date',item_date)
                    all_date_list.append(item_date)
                attendance_log=attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id,date__in=all_date_list,log_deleted = False,working_hour_controled=False).order_by('date')
                for log in attendance_log:
                    if log.date in holiday_date:
                        per_over_time=global_function.per_day_over_time(log, holiday=True)
                        ot_minutes = (per_over_time % 3600) // 60
                        if ot_minutes > log.shift.overtime_counting_mintue:
                            per_over_time=(((per_over_time // 3600)*3600)+3600)//3600
                        else:
                            per_over_time=(((per_over_time // 3600)*3600))//3600
                        if int(per_over_time) >=8:
                            per_over_time=per_over_time-8
                        else:
                            per_over_time=0

                    else:
                        per_over_time=global_function.per_day_over_time(log, holiday=False)
                        ot_minutes = (per_over_time % 3600) // 60
                        if ot_minutes > log.shift.overtime_counting_mintue:
                            per_over_time=(((per_over_time // 3600)*3600)+3600)//3600
                        else:
                            per_over_time=(((per_over_time // 3600)*3600))//3600
                    # print(type(per_over_time))
                    if get_working_hour_control.per_day_maximum_ot_hour<per_over_time:
                        log.final_out_time=log.actual_out_time
                        random_hour=random.randint(int(get_working_hour_control.per_day_minimum_ot_hour),int(get_working_hour_control.per_day_maximum_ot_hour))
                        cuttable_hour=int(per_over_time)-random_hour
                        replace_out_time=log.out_time-timedelta(hours=cuttable_hour)
                        print('replace_out_time',replace_out_time,log.out_time)
                        log.out_time=replace_out_time
                        log.actual_out_time=replace_out_time
                        log.working_hour_controled=True
                        log.save()
                        # attendance_log_models.AttendanceLogs.objects.filter(id=log.id).update(final_out_time=log.out_time,out_time=replace_out_time,actual_out_time=replace_out_time)
                        # print('random_hour',log.shift.end_time.hour+random_hour,employee)
                        
                        # log.final_out_time=log.out_time
                        # log.out_time.time().replace(hour=log.shift.end_time.hour-random_hour)
                        # log.save()
                        # print('log.out_time',log.out_time,'log.final_out_time',log.final_out_time)
                        # print(log.date)
            messages.success(request, 'Success: Data Pruning is Created!!')


        else:
            print('hdsvkdhvkj')
    context={
        'form':form,
    }
    return render(request, 'attendance_app/data_pruning/create.html', context)
    

    
@login_required
def working_hour_control_view_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'daily_attendance_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
      
            
        if request.user.user_type == 'Branch':
            notification=global_function.notifications(request)
            try:
                get_working_hour_control=working_shift_setup_models.WorkHourControllers.objects.get(branch=request.user.branch)
            except:
                messages.error(request, 'Please set working hour')
                context = {
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'permission_app/permission_denied/index.html', context)
                
            form = working_hour_control_forms.BranchUserDataPruningIndexForm(instance=get_working_hour_control)
            form.fields['Work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id =request.user.branch.id)
            
            
        if request.method == 'POST':
            if request.user.user_type == 'Branch':
                form = working_hour_control_forms.BranchUserDataPruningIndexForm(request.POST,instance=get_working_hour_control)
                form.fields['Work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id =request.user.branch.id)
                
            if form.is_valid():
  
                if request.user.user_type == 'Branch':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                work_place = form.cleaned_data['Work_place']
                year = int(form.cleaned_data['year'])
                month = int(form.cleaned_data['month'])
                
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
                    # print('day_name',day_name)
                    # print('day_name',day_name)
                    if day_name==get_working_hour_control.week_end_day:
                        weeken+=1
                        date_name['week']='W'+str(weeken)
                    date_name['name']=day_name
                    
                    date_with_name.append(date_name)

                report_list = []
                if branch is not None:
                    
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id,working_place=work_place ,emplyment_status = 'running').order_by('id')
                    # employess = employee_models.Employees.objects.filter(id=13551).order_by('id')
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
                            if day_name == get_working_hour_control.week_end_day:
                                user_dict.append(weekly_hour)
                                if weekly_hour>get_working_hour_control.alert_hour:
                                    user_dict.append(11111)
                                else:
                                    user_dict.append('ALT')
                                weekly_hour=0
                        
                        user_dict.append(total_hour)
                        report_list.append(user_dict)
         
             

                context = {
                'branch': branch,
                'sister_organization':sister_organization,
                'form': form,
                'report_list': report_list,
                'day_of_month': date_with_name,
                'get_working_hour_control':get_working_hour_control,
      
                'month': datetime(1900, month, 1).strftime('%B'),
                # 'month': month,
                'year': year,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
                return render(request, 'report_app/working_hour_control_report/data_pruning_attendance_index_view.html', context)

        context = {
            'form': form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/working_hour_control_report/data_pruning_attendance_index_view.html', context)
    
    context = {
            'user_permission_list': user_permission_list,
        }
    return render(request, 'permission_app/permission_denied/index.html', context)