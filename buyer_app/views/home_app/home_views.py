from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from mother_organization_app.models import mother_organization_models,sister_organization_models,branch_models
from hr_app.models import employee_models,leave_models,holiday_setup_models,movement_models
from attendance_app.models import attendance_log_models
from buyer_app.views.home_app import global_function
from datetime import date
from django.db.models import Sum,Count
import pandas
import pandas as pd
import datetime
import calendar
from django.core.exceptions import ObjectDoesNotExist
from permission_app.views.permission_function import has_permissions
# from payroll_app.views import global_function
# Create your views here.

@login_required
def HomeView(request):
    user_permission_list = has_permissions(request)
    if request.user.is_superuser == True:
        today=datetime.date.today()
        year=today.year
        print(today)
        mother_organization_list=mother_organization_models.MotherOrganizations.objects.all()
        group_info =[]
        for item in mother_organization_list:
            today_total_movement_list=movement_models.Movements.objects.filter(mother_organization__id=item.id,intime__date=today,status='Approved').values('id').distinct().aggregate(Count('id'))
            today_movement=today_total_movement_list['id__count']
            info=[]
            employee_list=employee_models.Employees.objects.filter(mother_organization__id=item.id,emplyment_status='running')|employee_models.Employees.objects.filter(mother_organization__id=item.id,emplyment_status='provision')
            mother=item
            info.append(mother)
            count=0
            t_absent=0
            t_present=0
            for employee in employee_list:
                
                count+=1
                present=global_function.total_present(year, today, employee)
                if present==1:
                    t_present+=1
                elif present==0:
                    t_absent+=1
            info.append(count)
            info.append(t_absent)
            info.append(t_present)
            info.append(today_movement)
            group_info.append(info)
        context={
            'group_info':group_info,
            'user_permission_list': user_permission_list,
        }
        return render(request,'deshboard/superuser_deshboard..html',context)
    elif request.user.user_type == 'Mother_Organization_admin':
        notification=global_function.notifications(request)
        today=datetime.date.today()
        year=today.year
        mother_organization=request.user.mother_organization
        sister_organization_list=sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization.id)
        mother_info =[]
        for item in sister_organization_list:
            today_total_movement_list=movement_models.Movements.objects.filter(sister_organization__id=item.id,intime__date=today,status='Approved').values('id').distinct().aggregate(Count('id'))
            today_movement=today_total_movement_list['id__count']
            info=[]
            employee_list=employee_models.Employees.objects.filter(sister_organization__id=item.id,emplyment_status="running")| employee_models.Employees.objects.filter(sister_organization__id=item.id,emplyment_status="provision")
            sister=item
            info.append(sister)
            count=0
            t_absent=0
            t_present=0
            for employee in employee_list:
                
                count+=1
                present=global_function.total_present(year, today, employee)
                if present==1:
                    t_present+=1
                elif present==0:
                    t_absent+=1
            info.append(count)
            info.append(t_absent)
            info.append(t_present)
            info.append(today_movement)
            mother_info.append(info)
        context={
            'mother_info':mother_info,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'deshboard/mother_user_deshboard.html',context)
    elif request.user.user_type == 'Sister_Organization_admin':
        notification=global_function.notifications(request)
        today=datetime.date.today()
        year=today.year
        mother_organization=request.user.mother_organization
        sister_organization=request.user.sister_organization
        branch=request.user.branch 
        branch_list=branch_models.Branches.objects.filter(sister_organization__id=sister_organization.id)
        print('a',branch_list)
        today_total_movement_list=movement_models.Movements.objects.filter(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,intime__date=today,status='Approved').values('id').distinct().aggregate(Count('id'))
        today_movement=today_total_movement_list['id__count']
        sister_info =[]
        for item in branch_list:
            info=[]
            branch_total_movement_list=movement_models.Movements.objects.filter(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,intime__date=today,status='Approved',branch__id=item.id).values('id').distinct().aggregate(Count('id'))
            today_branch_movement=branch_total_movement_list['id__count']
            employee_list=employee_models.Employees.objects.filter(branch__id=item.id)
            print(employee_list)
            sister=item
            info.append(sister)
            count=0
            t_absent=0
            t_present=0
            for employee in employee_list:
                count+=1
                present=global_function.total_present(year, today, employee)
                print(present)
                if present==1:
                    t_present+=1
                elif present==0:
                    t_absent+=1
            info.append(count)
            info.append(t_absent)
            info.append(t_present)
            info.append(today_branch_movement)
            sister_info.append(info)
        print(sister_info)
        context={
            'sister_info':sister_info,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'deshboard/sister_user_deshboard.html',context)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular' and request.user.user_mode == 'buyer_mode':
        notification=global_function.notifications(request)
        # print(notification)
        today=datetime.date.today()
        month=today.month
        year=today.year
        # print(type(year))
        mother_organization=request.user.mother_organization
        sister_organization=request.user.sister_organization
        branch=request.user.branch 
        user=request.user
        employee_list=employee_models.Employees.objects.filter(branch__id=branch.id,emplyment_status='running')|employee_models.Employees.objects.filter(branch__id=branch.id,emplyment_status='provision')

        employee_list_ids=employee_models.Employees.objects.filter(branch__id=branch.id,emplyment_status='running').values_list('id')|employee_models.Employees.objects.filter(branch__id=branch.id,emplyment_status='provision').values('id')
        # print("employee_list_ids",employee_list_ids)
        
        employees=0
        t_absent=0
        t_present=0
        for employee in employee_list:
            employees+=1
            present=global_function.total_present(year, today, employee)
            if present==1:
                t_present+=1
            elif present==0:
                t_absent+=1
        try:
            employee=employee_models.Employees.objects.get(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,branch__id=branch.id,user=user)
            # print(employee)
        except ObjectDoesNotExist:
            employee=None
        today_total_movement_list=movement_models.Movements.objects.filter(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,branch__id=branch.id,intime__date=today,status='Approved').values('id').distinct().aggregate(Count('id'))
        today_movement=today_total_movement_list['id__count']
        employee_total_absent=0
        employee_total_present=0
        # print('dsvfdlk')
        if employee is not None:
           
            employee_total_absent=global_function.single_employee_total_absent(year, month, employee)
            # print('a',employee_total_absent)
            employee_total_present=global_function.single_employee_total_present(year, month, employee)
            # employee_total_leave=global_function.single_employee_per_month_late(employee, year, month)
            # print('employee_total_absent',employee_total_absent)
            print('employee_total_present',employee_total_present)
            # print('employee_total_leave',employee_total_leave)
            total_leave=leave_models.LeaveAllocations.objects.filter(designation=employee.designation,year=year)
            today_total_movement_list=movement_models.Movements.objects.filter(mother_organization__id=mother_organization.id,sister_organization__id=sister_organization.id,branch__id=branch.id,intime__date=today,status='Approved').values('id').distinct().aggregate(Count('id'))
            today_movement=today_total_movement_list['id__count']
            # print(today_movement)
            # print(total_leave)
            leave_balance=[]
            for item in total_leave:
                temp=[]
                # name=item.employee
                # temp.append(name)
                leave_type=item.leave_type
                temp.append(leave_type)
                total_leave=item.allocated
                temp.append(total_leave)
                year=item.year
                temp.append(year)
                spent_leave=leave_models.LeaveAplications.objects.filter(status='Approved',leave_type=item.leave_type,to_date__year=item.year,employee=employee).aggregate(Sum('allocated_day'))
                spent_leave=spent_leave['allocated_day__sum']

                if spent_leave is None: 
                    spent_leave=0  
                temp.append(spent_leave)
                balance=total_leave-spent_leave
                temp.append(balance)
                leave_balance.append(temp)
            # print(leave_balance)
            current_year=datetime.datetime.now().year
            current_month = datetime.datetime.now().month
            num_days = calendar.monthrange(current_year, current_month)[1]
            month_name = datetime.date(current_year, current_month, 1).strftime('%B')
            report_list = []
            day_list = [d.strftime("%Y-%m-%d") for d in pandas.date_range(datetime.date.today().replace(day=1),datetime.date.today())]
            # print(day_list)
            for day in day_list:
                # print(day)
                date = datetime.datetime.strptime(day, '%Y-%m-%d')
                # print(date)
                user_list = []
                temp=[]
                
                if attendance_log_models.AttendanceLogs.objects.filter(employee_id = employee.id,employee__emplyment_status='running' ).filter(in_time__date = date,out_time__date=date,log_deleted=False).exists():
                    # print('fdkj')
                    
                    query_set=attendance_log_models.AttendanceLogs.objects.filter(employee_id = employee.id ).filter(in_time__date = date,out_time__date=date,log_deleted=False)
                    # print(query_set)
                    for log in query_set:
                        temp.append(log.in_time)
                        temp.append(log.out_time)
                        user_list.append(f'{date.date()} {date.strftime("%A")}')

                        cin = global_function.checkin(temp)
                        cout = global_function.checkout(temp)
                        status = global_function.attendence_status(cin, cout,employee)
                        user_list.append(status['status'])

                        checkin_time = global_function.checkin_in_time(cin) 
                        
                        user_list.append(checkin_time)

                        checkout_time = global_function.checkout_in_time(cout)
                        
                        user_list.append(checkout_time)

                        working_hour = global_function.working_hours(cin, cout)
                        user_list.append(working_hour)
                        
                        report_list.append(user_list)

                else:
                    temp.append(f'{date} {date.strftime("%A")}')
                    temp.append('A')
                
                    report_list.append(temp)
            # print(report_list)
            leave_list=[]
            day_list = [d.strftime("%Y-%m-%d") for d in pandas.date_range(datetime.date.today().replace(day=1),datetime.date.today())]
            all_leave=leave_models.LeaveAplications.objects.filter(status='Approved',to_date__gte=datetime.date.today().replace(day=1),from_date__lte=datetime.date.today(),employee=employee)
            leave_list_employee=[]
            for item in all_leave:
                day1=item.from_date.strftime("%d")
                j=int(day1)
                # leave_list_employee.append(j)
                day=item.to_date.strftime("%d")
                i=int(day)
                while j<=i:
                    leave_list_employee.append(j)
                    j+=1
            # print('leave_list',leave_list_employee)
            # print('employee',employee)
            holiday=holiday_setup_models.Holidays.objects.filter(date__month=current_month,branch__id=employee.branch.id, date__year = current_year).order_by('id')
            holiday_day_list=[]
            for item in holiday:
                day=item.date.strftime("%d")
                i=int(day)
                holiday_day_list.append(i)
            present_list=[]
            absent_list=[]
            halfday_list=[]
            late_list=[]
            for item in report_list:
                if item[1]=='A':
                    absent_list.append(datetime.datetime.strptime(item[0], '%Y-%m-%d %H:%M:%S %A').day)
                elif item[1]=='P':
                    present_list.append(datetime.datetime.strptime(item[0], '%Y-%m-%d %A').day)
                elif item[1]=='PP':
                    halfday_list.append(datetime.datetime.strptime(item[0], '%Y-%m-%d %A').day)
                elif item[1]=='AA':
                    absent_list.append(datetime.datetime.strptime(item[0], '%Y-%m-%d %A').day)
                elif item[1] =='L':
                    late_list.append(datetime.datetime.strptime(item[0], '%Y-%m-%d %A').day)
            absent_list=[item for item in absent_list if item not in holiday_day_list]
            
            absent_list=[item for item in absent_list if item not in leave_list_employee]
            
            num_days = calendar.monthrange(current_year, current_month)[1]
            days=[]
            for i in range(1,num_days+1):
                if i  in present_list:
                    temp=[i,'P']
                elif i in absent_list:
                    temp=[i,'A']
                elif i in leave_list_employee:
                    temp=[i,'LL']
                elif i in late_list:
                    temp=[i,'L']
                elif i in holiday_day_list:
                    temp=[i,'H']
                elif i in halfday_list:
                    temp=[i,'PP']
                else:
                    temp=[i,'W']
                days.append(temp)
            count=0
            # print(days)
            day_list=[]
            temp=[]
            iteration =int(num_days/7)
            count=0
            extra=num_days%7
            for i in range(1,iteration+1):
                temp=[]
                temp_dict={}
                for j in range(1,8):
                    temp.append(days[count])
                    count+=1
                day_list.append(temp)
            temp=[]
            for i in range(count,count+extra):
                temp.append(days[i])
            day_list.append(temp)
            month_list=[]
            for i in range(1,8):
                day_name_list=[]
                date=str('{}-{}-{}'.format(current_year,current_month,i))
                day_name=pd.Timestamp(date).day_name()
                date=str('{}-{}-{}'.format(i,current_month,current_year))
                month_list.append(day_name) 
            x = datetime.datetime.now().replace(day=1)
            frist_day= x.strftime("%A")
            #print(day_list)

            context={
                'employees':employees,
                't_absent':t_absent,
                't_present':t_present,
                'month_list':month_list,
                'day_list':day_list,
                'leave_balance':leave_balance,
                'today_movement':today_movement,
                'notification':notification,   
                'employee_total_absent':employee_total_absent,
                'employee_total_present':employee_total_present,
                'user_permission_list': user_permission_list,

            }
            return render(request,'deshboard/buyer_mode_deshboard.html',context)
        else:
            context={
            'employees':employees,
            't_absent':t_absent,
            't_present':t_present,
            'today_movement':today_movement,
            'notification':notification,
            'employee_total_absent':employee_total_absent,
            'employee_total_present':employee_total_present,
            'user_permission_list': user_permission_list,
            
        }
        return render(request,'deshboard/buyer_mode_deshboard.html',context)