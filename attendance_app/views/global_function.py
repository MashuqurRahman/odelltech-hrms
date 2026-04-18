from math import ceil, floor
from hr_app.models import leave_models,employee_models,movement_models
import datetime 
from datetime import datetime
import calendar
from datetime import date
from datetime import date
from django.db.models import Sum,Count
from calendar import monthrange
import datetime
from hr_app.models import holiday_setup_models, employee_models, leave_models
from attendance_app.models import attendance_log_models,working_shift_setup_models
from payroll_app.models import over_time_models
from itertools import chain
import pandas as pd
import pytz
from datetime import date as today
utc = pytz.UTC
from report_app.views import global_function
def notifications(request):
    user=request.user
    leave_approvals=0
    movement_approvals=0
    all_messages=0
    causes_is_answered =0
    causes_is_not_ans = 0
    employee_show_causes = 0
    try:
        approver= employee_models.Employees.objects.get(user=user)
    except:
        pass
    try:
        leave_approver=leave_models.LeaveAplications.objects.filter(approver=approver,status='pending')
        for item in leave_approver:
            leave_approvals=leave_approvals+1
    except:
        pass
    try:
        movement_pending=movement_models.Movements.objects.filter(approver=approver,status='pending')
        for item in movement_pending:
            movement_approvals=movement_approvals+1
    except:
        pass

    all_messages=leave_approvals+movement_approvals
    context={
        'leave_approvals':leave_approvals,
        'movement_approvals':movement_approvals,
        'all_messages':all_messages,  
        }
    return context


def per_day_over_time(attendance_log, holiday):
    


    date = attendance_log.date
    if attendance_log.shift.shift_end_day=='next_day':
            date = attendance_log.date+ datetime.timedelta(days=1)
    shift_end_time =  datetime.datetime.combine(date, attendance_log.shift.end_time).replace(tzinfo=utc)

    evening_break_start = datetime.datetime.combine(attendance_log.out_time.date(), attendance_log.shift.evening_break_start)

    evening_break_end = datetime.datetime.combine(attendance_log.out_time.date(), attendance_log.shift.evening_break_end)

    if attendance_log.employee.over_time == 'Eligible' and shift_end_time < attendance_log.out_time.replace(tzinfo=utc):
        
            
        if attendance_log.shift.overtime_counting_process == 'hour_wise' and attendance_log.out_time.replace(tzinfo=utc) > shift_end_time:
                      
            if attendance_log.out_time.replace(tzinfo=utc) <= evening_break_start.replace(tzinfo=utc):
                ot_time = attendance_log.out_time.replace(tzinfo=utc) - shift_end_time
            elif attendance_log.out_time.replace(tzinfo=utc) > evening_break_start.replace(tzinfo=utc) and attendance_log.out_time.replace(tzinfo=utc) <= evening_break_end.replace(tzinfo=utc):
                ot_time = evening_break_start.replace(tzinfo=utc) - shift_end_time.replace(tzinfo=utc)
            elif attendance_log.out_time.replace(tzinfo=utc) > evening_break_end.replace(tzinfo=utc):
                ot_time = attendance_log.out_time.replace(tzinfo=utc) - shift_end_time.replace(tzinfo=utc)
                ot_time = ot_time - datetime.timedelta(minutes=attendance_log.shift.evening_break_time_minute)
    
        
            # ot_time = attendance_log.out_time.replace(tzinfo=utc) - shift_end_time
            seconds = ot_time.total_seconds()
            ot_hours = seconds // 3600
            ot_minutes = (seconds % 3600) // 60
            
            if ot_minutes > attendance_log.shift.overtime_counting_mintue:
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours+1)
            else:
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours)   
    else:       
            calculated_out_time = attendance_log.out_time



    shift_name = attendance_log.shift
    cin = attendance_log.in_time
    cout = calculated_out_time
    over_second = 0
    date = attendance_log.date

    lunch_end = datetime.datetime(date.year, date.month, date.day, attendance_log.shift.lunch_end.hour, attendance_log.shift.lunch_end.minute,attendance_log.shift.lunch_end.second)
    
    lunch_start = datetime.datetime(date.year, date.month, date.day, attendance_log.shift.lunch_start.hour, attendance_log.shift.lunch_start.minute,attendance_log.shift.lunch_start.second)
   

    # if shift_name.evening_break_day=='next_day':
    #     evening_break_end = evening_break_end+datetime.timedelta(days=1)
    #     evening_break_start = evening_break_start+datetime.timedelta(days=1)

    if shift_name.lunch_break_day=='next_day':
        lunch_end = lunch_end+datetime.timedelta(days=1)
        lunch_start = lunch_start+datetime.timedelta(days=1)
   
    if shift_name.shift_end_day=='next_day':
        date = attendance_log.date
        shift_end_time = datetime.datetime(date.year, date.month, date.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second) #new change
        shift_end_time = shift_end_time + datetime.timedelta(days=1)

    else:
        shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)

    if holiday:
        date = attendance_log.date
        if shift_name.shift_start_day=='next_day':        
            date = date+ datetime.timedelta(days=1)
        shift_start_time = datetime.datetime(date.year, date.month, date.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
        cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
        over_second = 0
        if shift_start_time > cin and cout!=cin:
            over_time = cout - shift_start_time
            over_second = datetime.timedelta.total_seconds(over_time)
            
        else:
            over_time = cout - cin
            over_second = datetime.timedelta.total_seconds(over_time)
        # ot_hours = over_second // 3600
        # ot_minutes = (over_second % 3600) // 60
        
        # if ot_minutes > attendance_log.shift.overtime_counting_mintue:
        #     over_second = ((over_second // 3600)*3600)+3600
        # else:
        #     over_second = ((over_second // 3600)*3600)

        if  cout > lunch_end and cin < lunch_start:
            over_second -=  (attendance_log.shift.lunch_time_minute*60)
        # if  cout > evening_break_end and cin < evening_break_start:
        #     over_second -=  (attendance_log.shift.evening_break_time_minute*60)
        return over_second
        
    
    elif cout > shift_end_time and cout!=cin:
        
        over_time = cout - shift_end_time
  
        over_second = datetime.timedelta.total_seconds(over_time)  
      
    # if over_second:
    #     # if attendance_log.out_time.time() >= shift_name.evening_break_end:
    #     #     over_second = over_second-(shift_name.evening_break_time_minute*60)
    #     print("Date", date,'cout',cout,'evening_break_end', evening_break_end, 'condition',cout > evening_break_end and cin < evening_break_start)

    #     if  cout > evening_break_end and cin < evening_break_start:
    #         over_second -=  (attendance_log.shift.evening_break_time_minute*60)
        

    return over_second




def work_hour_check_weakly(employee,month,year,get_working_hour_control):
    year = int(year)
    month = int(month)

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
        

    employee_ID = employee.id
    user_dict = []
    
    date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
    # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date__month=month,log_deleted=False).order_by('date')
    user_dict.append(employee.name_en)
    user_dict.append(str(employee.employee_code))
    total_hour=0
    weekly_hour=0
    date_temp_list=[]
    all_date_temp_list=[]
    for date in date_list:
        atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__year=year, date=date, date__month=month,log_deleted=False)
        dt=date
        day=f'{dt:%d}'
        date_name['date']=day
        day_name=f'{dt:%a}'
        date_temp_list.append(date)
        if atttendances_list:
            for attendance in atttendances_list:
                # print('date',date,attendance.date)
                working_hour= global_function.total_perday_working(attendance)/3600
                user_dict.append(round(working_hour))
                weekly_hour+=round(working_hour)
                total_hour+=round(working_hour)    
        else:
            user_dict.append(0)
        if day_name == get_working_hour_control.week_end_day:
            user_dict.append(weekly_hour)
            if weekly_hour>get_working_hour_control.weekly_maximum_hour:
                if date_temp_list!=None:
                    for temp_list in date_temp_list:
                        all_date_temp_list.append(temp_list)
            if weekly_hour>get_working_hour_control.alert_hour:
                user_dict.append(11111)
                
            else:
                user_dict.append('ALT')
            weekly_hour=0
            date_temp_list.clear()
    
 

    return all_date_temp_list
