
import pandas
import datetime
from hr_app.models import  holiday_setup_models, leave_models,employee_models,movement_models
from calendar import monthrange
from attendance_app.models import attendance_log_models,roaster_group_models,roaster_plan_models
from payroll_app.models import benefites_models,over_time_models
from hr_app.models import holiday_setup_models, leave_models,employee_models,movement_models
from itertools import chain
import pandas as pd
import pytz
from datetime import date as today
from datetime import datetime as dtdate
utc = pytz.UTC
import random
from datetime import timedelta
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

def checkin(time_list):
    try:
        return min(time_list)
    except:
        pass


def checkout(time_list):
    try:
        return max(time_list)
    except:
        pass


def checkin_in_time(cin):
    hour = cin.hour
    minute = cin.minute
    second = cin.second
    time = datetime.timedelta(hours=hour, minutes=minute, seconds=second)
    time_str = str(time)
    convert_to_12_hour = datetime.datetime.strptime(time_str, "%H:%M:%S")
    checkin_time = convert_to_12_hour.strftime("%I:%M %p")
    return checkin_time


def checkout_in_time(cout):
    out_hour = cout.hour
    out_minute = cout.minute
    out_second = cout.second
    time = datetime.timedelta(hours=out_hour, minutes=out_minute, seconds=out_second)
    time_str = str(time)
    convert_to_12_hour = datetime.datetime.strptime(time_str, "%H:%M:%S")
    checkout_time = convert_to_12_hour.strftime("%I:%M %p")
    return checkout_time


def working_days(from_date, to_date):
    day_list = [d.strftime("%Y-%m-%d") for d in pandas.date_range(from_date,to_date)]
    return len(day_list) 


def total_day_of_month(year, month):
    year = int(year)
    month = int(month)
    num_days = monthrange(year, month)[1]
    month_name = datetime.date(year, month, 1).strftime('%B')
    return num_days


# def holidays(from_date, to_date):
#     holidays = holiday_setup_models.Holidays.objects.filter(date__gte=from_date, date__lte = to_date)

#     return len(holidays)


def early_time(employee, attendance_logs):

    
    #print(type(shift_name))
    total_second = 0
    for log in attendance_logs:
        shift_name = log.shift
        cin = log.in_time
        #print('cin',cin)
        shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
        cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
        
        if shift_start_time > cin:
            early_time = shift_start_time - cin
            starting_second = datetime.timedelta.total_seconds(early_time)
            total_second += starting_second
    #print('total_second',total_second)
    return total_second


def day_wise_late_time(employee, attendance_logs, holidays_date, leave_dates):
    total_second = 0
    total_day=0
    for log in attendance_logs:
        status = day_of_status(log)
        if status !='A':
            shift_name = log.shift
            cin = log.in_time
            shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
            shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
            cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
            if holidays_date is not None:
                # print('log.date',type(log.date),holidays_date)
                
                if str(log.date) in holidays_date:
                    total_second += 0
                    total_day+=0
                    continue
                elif cin >= shift_start_time and shift_end_time >= cin:
                    late_time = cin - shift_start_time

                    late_second = datetime.timedelta.total_seconds(late_time)
                    total_second += (late_second//60)*60
                    total_day+=1

                elif cin >= shift_end_time  :
                    late_time = cin - shift_start_time

                    late_second = datetime.timedelta.total_seconds(late_time)
                    total_second += (late_second//60)*60
                    total_day+=1

            elif log.date in leave_dates:
                total_second += 0
                total_day+=0
                continue

            elif cin >= shift_start_time and shift_end_time >= cin:
                late_time = cin - shift_start_time

                late_second = datetime.timedelta.total_seconds(late_time)
                total_second += (late_second//60)*60
                total_day+=1

            elif cin >= shift_end_time  :
                late_time = cin - shift_start_time

                late_second = datetime.timedelta.total_seconds(late_time)
                total_second += (late_second//60)*60
                total_day+=1

    mm,ss=divmod(total_second, 60)
    hh,mm = divmod(mm, 60)
    hour = hh+mm/100
    
    late_dict = {
        'hour': hour,
        'days': total_day,
        'total_second':total_second
    }
    return late_dict
    # return total_second



def day_wise_over_time(employee, attendance_logs, holidays_date):
    total_seconds = 0
    
    for attendance_log in attendance_logs:
        shift_name = attendance_log.shift

        
        cin = attendance_log.in_time
        cout = attendance_log.out_time

        shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
        cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
        try:
            if attendance_log.date in holidays_date:

                shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
                cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
                if shift_start_time > cin and cout!=cin:
                    over_time = cout - shift_start_time
                    over_second = datetime.timedelta.total_seconds(over_time)
                    total_seconds += over_second
                    continue
                else:
                    over_time = cout - cin
                    over_second = datetime.timedelta.total_seconds(over_time)
                    total_seconds += over_second
                    continue
        except:
            pass
        if cout > shift_end_time :
            over_time = cout - shift_end_time
            over_second = datetime.timedelta.total_seconds(over_time)  
            total_seconds += over_second

    return total_seconds


def over_time(cout, shift_name, cin=''):
    
    shift_end_time = datetime.datetime(cout.year, cout.month, cout.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    
    if cin:
        shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
        cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
        if shift_start_time > cin:
            over_time = cout - shift_start_time
            over_second = datetime.timedelta.total_seconds(over_time)
            return over_second
        else:
            over_time = cout - cin
            over_second = datetime.timedelta.total_seconds(over_time)
            return over_second
    
    if cout > shift_end_time :
        over_time = cout - shift_end_time
        over_second = datetime.timedelta.total_seconds(over_time)  
        return over_second



def working_time(employee, attendance_logs, holidays_date):
    

    total_seconds = 0
    
    for attendance_log in attendance_logs:
        shift_name = attendance_log.shift
        working_time = 0
        
        cin = attendance_log.in_time
        cout = attendance_log.out_time
        if attendance_log.date in holidays_date:
            total_seconds += 0
            continue
        shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
        shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
        cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
        cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)

        if shift_start_time >= cin and cout >= shift_end_time and cout!=cin:
            working_time = shift_end_time - shift_start_time
        elif cin >= shift_start_time and shift_end_time >= cout and cout!=cin:
            working_time = cout - cin
        elif shift_start_time >= cin and shift_end_time >= cout and cout!=cin:
            working_time = cout - shift_start_time 
        elif cin >= shift_start_time and cout >= shift_end_time and cout!=cin:
            working_time = shift_end_time - cin

        try:
            total_seconds += datetime.timedelta.total_seconds(working_time)
        except:
            pass
    return total_seconds
       
    
    
    
def perday_working(attendance_log, holidays=''):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    shift_name = attendance_log.shift
    if holidays:  
        return True
    
    shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
    shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    # print('hello', shift_end_time - cin)
    if shift_start_time > cout:
        working_time = 0

    elif shift_start_time >= cin and cout >= shift_end_time and cout!=cin:
        working_time = shift_end_time - shift_start_time
        # print('1')
    elif cin >= shift_start_time and shift_end_time >= cout and cout!=cin:
        working_time = cout - cin
        # print('2')
    elif shift_start_time >= cin and shift_end_time >= cout and cout!=cin:
        working_time = cout - shift_start_time 
        # print('3')
    elif cin >= shift_start_time and cout >= shift_end_time and cout!=cin:
        # print('4')
        working_time = shift_end_time - cin

    try:
        work_second = datetime.timedelta.total_seconds(working_time)
        return work_second
    except:
        return 0


def total_perday_working(attendance_log, holidays=''):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    shift_name = attendance_log.shift
    if holidays:  
        return True
    shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
    shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    lunch_time=shift_name.lunch_time_minute*60
    evening_break_time_minute=shift_name.evening_break_time_minute*60

    if shift_start_time > cout:
        working_time = 0

    elif shift_start_time >= cin and cout >= shift_end_time and cout!=cin:
        working_time = cout - shift_start_time
        # print('1')
    elif cin >= shift_start_time and shift_end_time >= cout and cout!=cin:
        working_time = cout - cin
        # print('2')
    elif shift_start_time >= cin and shift_end_time >= cout and cout!=cin:
        working_time = cout - shift_start_time 
        # print('3')
    elif cin >= shift_start_time and cout >= shift_end_time and cout!=cin:
        # print('4')
        working_time = cout - cin
    try:
        # print('working_time', attendance_log.employee,working_time)

        if cout.time() < shift_name.evening_break_end:
            work_second = datetime.timedelta.total_seconds(working_time)-lunch_time
        else:
            work_second = datetime.timedelta.total_seconds(working_time)-lunch_time-evening_break_time_minute
        if cout.time() < shift_name.lunch_end  and datetime.time(0, 0, 0) > cout.time():
            work_second = datetime.timedelta.total_seconds(working_time)
        # print('work_second',work_second/3600)
        return work_second
    except:
        return 0
    
    

def day_of_status(attendance_log):
    
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    # print('hhhhh',attendance_log.employee.punch_status)
    half_day_hour = attendance_log.shift.half_day
    full_day_hour = attendance_log.shift.full_day
    starting_time = attendance_log.shift.start_time
    shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, starting_time.hour, starting_time.minute, starting_time.second)
    shift_end_time = attendance_log.shift.end_time
    
    shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_end_time.hour, shift_end_time.minute, shift_end_time.second)
    
    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    if attendance_log.shift.attendance_mode == 'double_punch':
    
        if shift_start_time >= cin and cout >= shift_end_time:
            perday_working = shift_end_time - shift_start_time
        elif cin >= shift_start_time and shift_end_time >= cout:
            perday_working = cout - cin
        elif shift_start_time >= cin and shift_end_time >= cout:
            
            perday_working = cout - shift_start_time 
            # if cout < shift_start_time:
            #     return 'A'
            if attendance_log.employee.salary_mode == 'single_punch':
                return 'P'
            elif cout < shift_start_time:
                return 'A'
            
        elif cin >= shift_start_time and cout >= shift_end_time:
            # print('attendance_log',attendance_log.date)
            # print('shift_end_time',shift_end_time,'cin',cin)
            # print('shift_end_time',attendance_log.out_time-attendance_log.in_time)
            # perday_working = shift_end_time - cin
            if cin > shift_end_time :
                perday_working=datetime.timedelta(seconds=0)
            else:
                perday_working = shift_end_time - cin
            # print('perday_working',type(perday_working))
            # print('perday_working',perday_working)
            
        if perday_working.seconds//3600 >= full_day_hour and shift_start_time >= cin and cout!=cin:
            return 'P'

        elif perday_working.seconds//3600 >= full_day_hour and cin > shift_start_time and cout!=cin:
            return 'L'

        elif perday_working.seconds//3600 >= half_day_hour and full_day_hour >= perday_working.seconds//3600 and cout!=cin:
            return 'PP'
        elif attendance_log.employee.salary_mode == 'single_punch':
            return 'P'
        else:
            # print('cin',cin, 'cout',cout)
            return 'A'
    elif attendance_log.shift.attendance_mode == 'single_punch':
        return 'P'


def day_of_status_today(attendance_log):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    
    half_day_hour = attendance_log.shift.half_day
    full_day_hour = attendance_log.shift.full_day
    starting_time = attendance_log.shift.start_time
    shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, starting_time.hour, starting_time.minute, starting_time.second)
    shift_end_time = attendance_log.shift.end_time
    
    shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_end_time.hour, shift_end_time.minute, shift_end_time.second)
    
    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    if shift_start_time >= cin:
        return 'P'
    elif shift_start_time < cin:
        return 'L'
    # if shift_start_time >= cin and cout >= shift_end_time:
    #     perday_working = shift_end_time - shift_start_time
    # elif cin >= shift_start_time and shift_end_time >= cout:
    #     perday_working = cout - cin
    # elif shift_start_time >= cin and shift_end_time >= cout:
    #     perday_working = cout - shift_start_time 
    #     if cout < shift_start_time:
    #         return 'A'
        
    # elif cin >= shift_start_time and cout >= shift_end_time:
    #     perday_working = shift_end_time - cin
        
    # if perday_working.seconds//3600 >= full_day_hour and shift_start_time >= cin and cout!=cin:
    #     return 'P'

    # elif perday_working.seconds//3600 >= full_day_hour and cin > shift_start_time and cout!=cin:
    #     return 'L'

    # elif perday_working.seconds//3600 >= half_day_hour and full_day_hour >= perday_working.seconds//3600 and cout!=cin:
    #     return 'PP'
    # else:
    #     return 'A'
    
    


def late_time(log, holidays_date):
    working_shift_time = log.shift
    log_date = log.date

    if log_date in holidays_date:
        return True

    late_time = datetime.timedelta(hours=0, minutes=0, seconds=0)
    starting_time = None
    hour = working_shift_time.start_time.hour
    minute = working_shift_time.start_time.minute
    second = working_shift_time.start_time.second
    starting_time = datetime.timedelta(hours=hour, minutes=minute, seconds=second)

    endting_time = None
    end_hour = working_shift_time.end_time.hour
    end_minute = working_shift_time.end_time.minute
    end_second = working_shift_time.end_time.second
    endting_time = datetime.timedelta(hours=end_hour, minutes=end_minute, seconds=end_second)
    # print('endting_time', endting_time)
    
    hour = log.in_time.hour
    minute = log.in_time.minute
    second = log.in_time.second
    checkin_time = datetime.timedelta(hours=hour, minutes=minute, seconds=second)
    
    if checkin_time >= starting_time and endting_time  >= checkin_time:
        late_time = checkin_time - starting_time
    late_second = datetime.timedelta.total_seconds(late_time)
    return late_second



def holiday_working_time(log):
    shift_name = log.shift
    cin = log.in_time
    cout = log.out_time

    shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
    shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    if shift_start_time > cout:
        working_time = 0
    elif shift_start_time >= cin and cout >= shift_end_time:
        working_time = shift_end_time - shift_start_time
    elif cin >= shift_start_time and shift_end_time >= cout:
        working_time = cout - cin
    elif shift_start_time >= cin and shift_end_time >= cout:
        working_time = cout - shift_start_time 
    elif cin >= shift_start_time and cout >= shift_end_time:
        working_time = shift_end_time - cin
    try:
        work_second = datetime.timedelta.total_seconds(working_time)
        return work_second
    except:
        return 0





def per_day_over_time(attendance_log, holiday):
    
    date = attendance_log.date
    if attendance_log.shift.shift_end_day=='next_day':
        date = attendance_log.date+ datetime.timedelta(days=1)
    shift_end_time =  datetime.datetime.combine(date, attendance_log.shift.end_time).replace(tzinfo=utc)

    evening_break_start = datetime.datetime.combine(date, attendance_log.shift.evening_break_start)

    evening_break_end = datetime.datetime.combine(date, attendance_log.shift.evening_break_end)

    if attendance_log.employee.over_time == 'Eligible' and shift_end_time < attendance_log.out_time.replace(tzinfo=utc):
        # print(attendance_log.date,attendance_log.shift.overtime_counting_process == 'minute_wise' and attendance_log.out_time.replace(tzinfo=utc) > shift_end_time)
            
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
        elif attendance_log.shift.overtime_counting_process == 'minute_wise' and attendance_log.out_time.replace(tzinfo=utc) > shift_end_time:
            if attendance_log.out_time.replace(tzinfo=utc) <= evening_break_start.replace(tzinfo=utc):
                ot_time = attendance_log.out_time.replace(tzinfo=utc) - shift_end_time
            elif attendance_log.out_time.replace(tzinfo=utc) > evening_break_start.replace(tzinfo=utc) and attendance_log.out_time.replace(tzinfo=utc) <= evening_break_end.replace(tzinfo=utc):
                ot_time = evening_break_start.replace(tzinfo=utc) - shift_end_time.replace(tzinfo=utc)
            elif attendance_log.out_time.replace(tzinfo=utc) > evening_break_end.replace(tzinfo=utc):
                ot_time = attendance_log.out_time.replace(tzinfo=utc) - shift_end_time.replace(tzinfo=utc)
                ot_time = ot_time - datetime.timedelta(minutes=attendance_log.shift.evening_break_time_minute)
            seconds = ot_time.total_seconds()
            ot_hours = seconds // 3600
            ot_minutes = (seconds % 3600) // 60
            if ot_minutes <= attendance_log.shift.overtime_counting_mintue:
                # print('con1',ot_minutes)
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours)  
            elif ot_minutes >= attendance_log.shift.overtime_ceiling_mintue:
                # print('con2',ot_minutes)
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours+1)
            elif ot_minutes >= attendance_log.shift.overtime_counting_mintue and ot_minutes <= attendance_log.shift.overtime_ceiling_mintue:
                # print('con3',ot_minutes)
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours,minutes=ot_minutes)
            else:
                # print('con4',ot_minutes)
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
    shift_start_time  =  datetime.datetime.combine(date, attendance_log.shift.start_time).replace(tzinfo=utc)

    if holiday:
        date = attendance_log.date
        if shift_name.shift_start_day=='next_day':     
            date = date+ datetime.timedelta(days=1)
        shift_start_time = datetime.datetime(date.year, date.month, date.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
        cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
        over_second = 0
        if shift_start_time > cin and cout!=cin:
            # print('sdfdefd')
            over_time = cout - shift_start_time
            over_second = datetime.timedelta.total_seconds(over_time)
            # print(cout,cin)
            if cout - cin <= datetime.timedelta(minutes=5):
                over_second = 0
            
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

        if shift_start_time.time() == shift_end_time.time():
            over_time = cout - shift_end_time
            over_second = datetime.timedelta.total_seconds(over_time)  
            # print('over_second ',over_second )
            #over_second -=  (attendance_log.shift.lunch_time_minute*60)
            if cout > lunch_end and cin < lunch_start:
                over_second -=  (attendance_log.shift.lunch_time_minute*60)
                # print('over_second ',over_second )
            # if  cout > evening_break_end and cin < evening_break_start:
        #     over_second -=  (attendance_log.shift.evening_break_time_minute*60)
        if attendance_log.shift.attendance_mode == 'double_punch':
            # print(attendance_log.date)
            return over_second
        else:
            return 0

    elif shift_start_time.time() == shift_end_time.time():
        over_time = cout - shift_end_time
        over_second = datetime.timedelta.total_seconds(over_time)  
        # print('over_second ',over_second )
        #over_second -=  (attendance_log.shift.lunch_time_minute*60)
        if cout > lunch_end and cin < lunch_start:
            over_second -=  (attendance_log.shift.lunch_time_minute*60)
            # print('over_second ',over_second )
    elif cout > shift_end_time and cout!=cin:
        over_time = cout - shift_end_time
  
        over_second = datetime.timedelta.total_seconds(over_time)  

    over_second= over_second-attendance_log.night_ot_deducat*60
    if attendance_log.shift.attendance_mode == 'double_punch':
        # print(attendance_log.date)
        return over_second
    else:
        return 0

def per_day_present_costing(attendance_log,id):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    half_day_hour = attendance_log.shift.half_day
    # print('half_day',half_day_hour)
    start_time = attendance_log.shift.start_time
    end_time = attendance_log.shift.end_time

    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    # print('cin',cin)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    # print('cout',cout)
    try:
        leaves = leave_models.LeaveAplications.objects.get(status='Approved', from_date__gte=attendance_log.date, to_date__lte=attendance_log.date).exclude(leave_type = 'UL')
        if leaves:
            return True
    except:
        pass
    
    try:
        holidays = holiday_setup_models.Holidays.objects.get(date=attendance_log.date,branch__id=id)
        if holidays:
            return 0
    except:
        pass
    
    half_day_hour = datetime.time(half_day_hour, 0, 0)
    
    if cin.time() <= start_time:
        cin_time = start_time
    else:
        cin_time = cin.time()
    #print('in',cin_time.hour)
    if cout.time() >= end_time:
        cout_time = end_time
    else:
        cout_time = cout.time()
    #print('out',cout_time.hour)
    #perday_working = (cout_time.hour+cout_time.minute/100) - (cin_time.hour+cin_time.minute/100)
    perday_working = (cout_time.hour)-(cin_time.hour)
    # print('perday',perday_working)
    if perday_working >= half_day_hour.hour:
        
        
        return 1
    elif perday_working < half_day_hour.hour:
        
        # print('perday',perday_working)
        return 0


def per_day_present(attendance_log,id):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    half_day_hour = attendance_log.shift.half_day
    # print('half_day',half_day_hour)
    start_time = attendance_log.shift.start_time
    end_time = attendance_log.shift.end_time

    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    # print('cin',cin)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    # print('cout',cout)
    try:
        leaves = leave_models.LeaveAplications.objects.get(status='Approved', from_date__gte=attendance_log.date, to_date__lte=attendance_log.date).exclude(leave_type = 'UL')
        if leaves:
            return True
    except:
        pass
    
    try:
        holidays = holiday_setup_models.Holidays.objects.get(date=attendance_log.date,branch__id=attendance_log.employee.branch.id)
        if holidays:
            return 0
    except:
        pass
    
    half_day_hour = datetime.time(half_day_hour, 0, 0)
    
    if cin.time() <= start_time:
        cin_time = start_time
    else:
        cin_time = cin.time()
    
    if cout.time() >= end_time:
        cout_time = end_time
    else:
        cout_time = cout.time()
    
    perday_working = (cout_time.hour)-(cin_time.hour)
    
    if perday_working >= half_day_hour.hour:       
        return 1
    elif perday_working < half_day_hour.hour:
        return 0

def ot_summary_per_day_present(attendance_log):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    half_day_hour = attendance_log.shift.half_day
    # print('half_day',half_day_hour)
    start_time = attendance_log.shift.start_time
    end_time = attendance_log.shift.end_time

    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    # print('cin',cin)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    # print('cout',cout)
    try:
        leaves = leave_models.LeaveAplications.objects.get(status='Approved', from_date__gte=attendance_log.date, to_date__lte=attendance_log.date).exclude(leave_type = 'UL')
        if leaves:
            return True
    except:
        pass
    
    try:
        holidays = holiday_setup_models.Holidays.objects.get(date=attendance_log.date,branch__id=attendance_log.employee.branch.id)
        print('sfewfewf')
        if holidays:
            return 1
    except:
        pass
    
    half_day_hour = datetime.time(half_day_hour, 0, 0)
    
    if cin.time() <= start_time:
        cin_time = start_time
    else:
        cin_time = cin.time()
    #print('in',cin_time.hour)
    if cout.time() >= end_time:
        cout_time = end_time
    else:
        cout_time = cout.time()
    #print('out',cout_time.hour)
    #perday_working = (cout_time.hour+cout_time.minute/100) - (cin_time.hour+cin_time.minute/100)
    perday_working = (cout_time.hour)-(cin_time.hour)
    # print('perday',perday_working)
    if perday_working >= half_day_hour.hour:
        
        
        return 1
    elif perday_working < half_day_hour.hour:
        
        # print('perday',perday_working)
        return 0


def over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation):
    # over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True)
    if over_time_calculation.which_amount == 'basic':
        over_time_rate = (basic / (over_time_calculation.working_days * over_time_calculation.working_hours)) * over_time_calculation.multification_time
        munite_wise_rate=over_time_rate/60
        over_time_rate=round(over_time_rate)
        overtime_payable = munite_wise_rate * munite
        overtime_payable=round(overtime_payable)
    elif over_time_calculation.which_amount == 'gross':
        over_time_rate = (gross / (over_time_calculation.working_days * over_time_calculation.working_hours)) * over_time_calculation.multification_time
        munite_wise_rate=over_time_rate/60
        over_time_rate=round(over_time_rate)
        overtime_payable = munite_wise_rate * munite
        overtime_payable=round(overtime_payable)
        
    elif over_time_calculation.which_amount == 'gross_without_benefit':
        over_time_rate = (gross_without_benefit / (over_time_calculation.working_days * over_time_calculation.working_hours)) * over_time_calculation.multification_time
        munite_wise_rate=over_time_rate/60
        over_time_rate=round(over_time_rate)
        overtime_payable = munite_wise_rate * munite
        overtime_payable=round(overtime_payable)
    else:
        overtime_payable = 1
        over_time_rate = 0

    over_time_rate_payable_dict = {
        'overtime_payable': overtime_payable,
        'over_time_rate': over_time_rate,
    }
    return over_time_rate_payable_dict

def food_allowance(employee):
    food=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='food')
   

    return food.benefit_type.amount
def conveyance_allowance(employee):
    conveyance=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='conveyance')

    return conveyance.benefit_type.amount
def medical_allowance(employee):
    # print(employee.designation)
    medical=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='medical')
    return medical.benefit_type.amount
def basic_calculation(employee):
    basic_rules=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='basic')
    if basic_rules.benefit_type.which_percent=='gross' and basic_rules.benefit_type.is_percent==True:
        basic=employee.gross_salary*(basic_rules.benefit_type.how_much)/100
        
    elif basic_rules.benefit_type.which_percent=='gorss_without_benefit' and basic_rules.benefit_type.is_percent == True:
        food=food_allowance(employee)
        # print(food)
        medical=medical_allowance(employee)
        # print(medical)
        conveyance=conveyance_allowance(employee)
        # print(conveyance)
        gross_without_benefit=employee.gross_salary-food-medical-conveyance
        basic=gross_without_benefit*(basic_rules.benefit_type.how_much)/100
    elif basic_rules.benefit_type.is_percent ==False:
        basic=basic_rules.benefit_type.amount
    else:
        basic=-1
    return  basic


def leave_date_type_wise(employee,month,year):
    leave_list = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__gte = employee.joining_date, from_date__month=month,from_date__year=year,status="Approved",)
    
    if employee.emplyment_status =='leftee' or employee.emplyment_status=='resign':
        left_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id)
        leave_list = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__gte = employee.joining_date, from_date__lte = left_employee.leftee_date, from_date__month=month,from_date__year=year,to_date__month=month,to_date__year=year,status="Approved",)

    if month==1:        
        # year=year+1   
        # print(year)
        leave_list_next_month = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=12,to_date__month=1, to_date__year=2023 ,status="Approved").first() 
        
        # print("leave_list_next_month",leave_list_next_month)
        
    else:
        
        leave_list_next_month = leave_models.LeaveAplications.objects.filter(employee=employee,to_date__month=month,to_date__year=year,status="Approved").exclude(employee=employee,from_date__gte = employee.joining_date, from_date__month=month,from_date__year=year,status="Approved").last()
        # print("leave_list_next_month",leave_list_next_month)
     
    next_month_date_list_cl=[]
    next_month_date_list_ml=[]
    next_month_date_list_ol=[]
    next_month_date_list_ul=[]
    next_month_date_list_el=[]
    next_month_date_list_sl=[]
    cl_list = []
    ml_list=[]
    ol_list=[]
    el_list=[]
    ul_list=[]
    sl_list=[]
    
    if leave_list_next_month:
        if leave_list_next_month.leave_type== 'CL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    cl_list.append(str(date_time_obj.date()))
        elif leave_list_next_month.leave_type== 'ML':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    ml_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'OL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                     ol_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'UL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    ul_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'EL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    el_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'SL':
            # print("Got the SL", leave_list_next_month.date_range)
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    sl_list.append(str(date_time_obj.date())) 
        
    

        

    # result = list(chain(leave_list, leave_list_next_month))
    if leave_list:
      
        for leave in leave_list:
            if leave.leave_type == "CL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    cl_list.append(str(date_time_obj.date()))
                # cl_list=cl_list+next_month_date_list_cl
            elif leave.leave_type == "EL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    el_list.append(str(date_time_obj.date()))
                el_list=el_list + next_month_date_list_el
            elif leave.leave_type == "ML":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    ml_list.append(str(date_time_obj.date()))
                # ml_list=ml_list + next_month_date_list_ml
            elif leave.leave_type == "SL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    sl_list.append(str(date_time_obj.date()))
                # sl_list=sl_list + next_month_date_list_sl
                # print('next_month_date_list_sl',next_month_date_list_sl)
            elif leave.leave_type == "OL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    ol_list.append(str(date_time_obj.date()))
                # ol_list=ol_list + next_month_date_list_ol
            elif leave.leave_type == "UL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    ul_list.append(str(date_time_obj.date()))
                # ul_list=ul_list + next_month_date_list_ul
    
    # print('SL list ',sl_list)
    # print("CL ",cl_list)
    leave_dict ={
        'CL':cl_list,
        'ML':ml_list,
        'SL':sl_list,
        'EL':el_list,
        'OL':ol_list,
        'UL':ul_list
    }

    return leave_dict



def today_absent_report_leave_date_type_wise(employee,month,year):
    leave_list = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__gte = employee.joining_date, from_date__month=month,from_date__year=year,status="Approved",)
    
    if employee.emplyment_status =='leftee' or employee.emplyment_status=='resign':
        left_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id)
        leave_list = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__gte = employee.joining_date, from_date__lte = left_employee.leftee_date, from_date__month=month,from_date__year=year,to_date__month=month,to_date__year=year,status="Approved",)

    if month==1:        
        # year=year+1   
        # print(year)
        leave_list_next_month = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=12,to_date__month=1, to_date__year=2023 ,status="Approved").first() 
        
        # print("leave_list_next_month",leave_list_next_month)
        
    else:
        
        leave_list_next_month = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=month-1,to_date__month=month,status="Approved").last()
        # print("leave_list_next_month",leave_list_next_month)
     
    next_month_date_list_cl=[]
    next_month_date_list_ml=[]
    next_month_date_list_ol=[]
    next_month_date_list_ul=[]
    next_month_date_list_el=[]
    next_month_date_list_sl=[]
    cl_list = []
    ml_list=[]
    ol_list=[]
    el_list=[]
    ul_list=[]
    sl_list=[]
    
    if leave_list_next_month:
        if leave_list_next_month.leave_type== 'CL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    cl_list.append(str(date_time_obj.date()))
        elif leave_list_next_month.leave_type== 'ML':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    ml_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'OL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                     ol_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'UL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    ul_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'EL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    el_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'SL':
            # print("Got the SL", leave_list_next_month.date_range)
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    sl_list.append(str(date_time_obj.date())) 
        
    

        

    # result = list(chain(leave_list, leave_list_next_month))
    if leave_list:
      
        for leave in leave_list:
            if leave.leave_type == "CL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')  
                    print('date_time_obj',date_time_obj.date(),'a',datetime.datetime.now().date())    
                    if date_time_obj.date() == datetime.datetime.now().date():    
                        cl_list.append(str(date_time_obj.date()))
                # cl_list=cl_list+next_month_date_list_cl
            elif leave.leave_type == "EL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')   
                    if date_time_obj.date()== datetime.datetime.now().date():              
                        el_list.append(str(date_time_obj.date()))
                # el_list=el_list + next_month_date_list_el
            elif leave.leave_type == "ML":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')     
                    if date_time_obj.date()== datetime.datetime.now().date():            
                        ml_list.append(str(date_time_obj.date()))
                # ml_list=ml_list + next_month_date_list_ml
            elif leave.leave_type == "SL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')    
                    if date_time_obj.date()== datetime.datetime.now().date():             
                        sl_list.append(str(date_time_obj.date()))
                # sl_list=sl_list + next_month_date_list_sl
                # print('next_month_date_list_sl',next_month_date_list_sl)
            elif leave.leave_type == "OL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')    
                    if date_time_obj.date()== datetime.datetime.now().date():             
                        ol_list.append(str(date_time_obj.date()))
                # ol_list=ol_list + next_month_date_list_ol
            elif leave.leave_type == "UL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')   
                    if date_time_obj.date()== datetime.datetime.now().date():              
                        ul_list.append(str(date_time_obj.date()))
                # ul_list=ul_list + next_month_date_list_ul
    
    # print('SL list ',sl_list)
    # print("CL ",cl_list)
    leave_dict ={
        'CL':cl_list,
        'ML':ml_list,
        'SL':sl_list,
        'EL':el_list,
        'OL':ol_list,
        'UL':ul_list
    }

    return leave_dict




def partial_leave_date_type_wise(employee,from_date,to_date):
    month=from_date.month
    year=from_date.year
    currentMonth = datetime.datetime.now().month
    currentyear=datetime.datetime.now().year
    if employee.joining_date.month==currentMonth and employee.joining_date.year==currentyear:
       leave_list = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__gte = employee.joining_date, from_date__month=month,from_date__year=year,to_date__lte=to_date,status="Approved",)
    else:
        leave_list = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=month,from_date__year=year,from_date__gte=from_date,to_date__lte=to_date,status="Approved",)
    
    if employee.emplyment_status =='leftee' or employee.emplyment_status=='resign':
        left_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id)
        leave_list = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__gte = employee.joining_date, from_date__lte = left_employee.leftee_date, from_date__month=month,from_date__year=year,to_date__month=month,to_date__year=year,status="Approved",)

    if month==1:        
        # year=year+1   
        # print(year)
        leave_list_next_month = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=12,to_date__month=1, to_date__year=2023 ,status="Approved").first() 
        
        # print("leave_list_next_month",leave_list_next_month)
        
    else:
        
        leave_list_next_month = leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=month-1,to_date__month=month,status="Approved").last()
        # print("leave_list_next_month",leave_list_next_month)
     
    next_month_date_list_cl=[]
    next_month_date_list_ml=[]
    next_month_date_list_ol=[]
    next_month_date_list_ul=[]
    next_month_date_list_el=[]
    next_month_date_list_sl=[]
    cl_list = []
    ml_list=[]
    ol_list=[]
    el_list=[]
    ul_list=[]
    sl_list=[]
    
    if leave_list_next_month:
        if leave_list_next_month.leave_type== 'CL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    cl_list.append(str(date_time_obj.date()))
        elif leave_list_next_month.leave_type== 'ML':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    ml_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'OL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                     ol_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'UL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    ul_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'EL':
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    el_list.append(str(date_time_obj.date())) 
        elif leave_list_next_month.leave_type== 'SL':
            # print("Got the SL", leave_list_next_month.date_range)
            date_list = leave_list_next_month.date_range.split(',')
            for i in range(0,len(date_list)-1):
                date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')
                if date_time_obj.month == month:
                    sl_list.append(str(date_time_obj.date())) 
        
    

        

    # result = list(chain(leave_list, leave_list_next_month))
    if leave_list:
      
        for leave in leave_list:
            if leave.leave_type == "CL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    cl_list.append(str(date_time_obj.date()))
                # cl_list=cl_list+next_month_date_list_cl
            elif leave.leave_type == "EL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    el_list.append(str(date_time_obj.date()))
                el_list=el_list + next_month_date_list_el
            elif leave.leave_type == "ML":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    ml_list.append(str(date_time_obj.date()))
                # ml_list=ml_list + next_month_date_list_ml
            elif leave.leave_type == "SL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    sl_list.append(str(date_time_obj.date()))
                # sl_list=sl_list + next_month_date_list_sl
                # print('next_month_date_list_sl',next_month_date_list_sl)
            elif leave.leave_type == "OL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    ol_list.append(str(date_time_obj.date()))
                # ol_list=ol_list + next_month_date_list_ol
            elif leave.leave_type == "UL":
                date_list = leave.date_range.split(',')
                for i in range(0,len(date_list)-1):
                    date_time_obj = datetime.datetime.strptime(date_list[i], '%Y-%m-%d')               
                    ul_list.append(str(date_time_obj.date()))
                # ul_list=ul_list + next_month_date_list_ul
    
    # print('SL list ',sl_list)
    # print("CL ",cl_list)
    leave_dict ={
        'CL':cl_list,
        'ML':ml_list,
        'SL':sl_list,
        'EL':el_list,
        'OL':ol_list,
        'UL':ul_list
    }

    return leave_dict




def today_absent_report_single_employee_attendance_parameters(employee, month, year):
    employee = employee
    month = month
    month_number = month
    year = year
    year_leave = year

    num_days = monthrange(int(year), int(month))[1]
    report_dict = {}    

    atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__year=year, date__month=month,date__gte = employee.joining_date,log_deleted=False)
    
    
    
    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month,date__gte = employee.joining_date, branch__id = employee.branch.id)

    holiday_date = []

    # if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
    #     left_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id)
    #     holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month,date__gte = employee.joining_date, date__lte = left_employee.leftee_date,  branch__id = employee.branch.id)
    for holiday in holidays:
        holiday_date.append(holiday.date)
    
    
    date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
    # if employee.emplyment_status=='left' or employee.emplyment_status=='resign':
        
        
    #     if left_employee.month==month:
    #         temp_date=str(left_employee.leftee_date.date())
    #         x=temp_date.split('-')
    #         day=int(x[2])
    #         date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{day}/{year}')]
    #     else:
    #         date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
        

    #     atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__year=year, date__month=month,date__lte = left_employee.leftee_date,log_deleted=False,date__gte = employee.joining_date)
    total_present=0
    total_over_time=0
    total_seconds = 0
    physical_present = 0
    
    leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
        

    cl_date_list=leave_type_date['CL']
    ml_date_list=leave_type_date['ML']
    sl_date_list=leave_type_date['SL']
    el_date_list=leave_type_date['EL']
    ol_date_list=leave_type_date['OL']
    ul_date_list=leave_type_date['UL']

    all_leave_list = cl_date_list+ml_date_list+sl_date_list+el_date_list+ol_date_list
    temp_list = []
    for item in all_leave_list:
            
            if int(datetime.datetime.strptime(item, '%Y-%m-%d').month) == int(month):
                temp_list.append(datetime.datetime.strptime(item, '%Y-%m-%d').date())
            
    all_leave_list = temp_list
    ul_leave_date_list=[]
    for temp in ul_date_list:
        if int(datetime.datetime.strptime(temp, '%Y-%m-%d').month) == int(month):
            ul_leave_date_list.append(datetime.datetime.strptime(temp, '%Y-%m-%d').date())
    
    holiday_count =0
    for item in holiday_date:
        if item in all_leave_list:
            continue
        elif item in ul_leave_date_list:
            continue
        else:
            holiday_count+=1
    


    for attendance in atttendances_list:
        user_dict = {}
        temp = {}

        
        
        if attendance.date in date_list and attendance.date not in all_leave_list:
            user_dict['date'] = f'{attendance.date}   {attendance.date.strftime("%A")}'
            status = day_of_status(attendance)
            # if attendance.
            
            if status !='A' and attendance.date not in holiday_date :
                total_present+=1
                physical_present+=1
                
            
            # user_dict['status'] = status
            # user_dict['in_time'] = attendance.in_time.time
            # user_dict['out_time'] = attendance.actual_out_time.time
            # user_dict['over_time'] = attendance.date
            # user_dict['created_by'] = attendance.created_by
            # user_dict['updated_by'] = attendance.updated_by
            # user_dict['input_method'] = attendance.input_method
            # user_dict['shift'] = attendance.shift
            
            # if attendance.date not in holiday_date:
            #     over_time = per_day_over_time(attendance, holiday=False)
            #     total_over_time+=over_time
            #     mm,ss=divmod(over_time, 60)
            #     hh,mm = divmod(mm, 60)

            #     total_seconds = total_seconds+ss
                

                
            #     user_dict['over_time'] = f'{hh}h {mm}m'
            
            # working_time = perday_working(attendance)
            
            # mm,ss=divmod(working_time, 60)
            # hh,mm = divmod(mm, 60)
            # user_dict['Working_time'] = f'{hh}h {mm}m'
            
            
            
            if attendance.date in holiday_date:
                
                user_dict['status'] = "H"
                
                total_present+=1
                

                # over_time = per_day_over_time(attendance, holiday=True)
                # total_over_time+=over_time
                # mm,ss=divmod(over_time, 60)
                # hh,mm = divmod(mm, 60)
                # total_seconds = total_seconds+ss
                
                # user_dict['over_time'] = f'{hh}h {mm}m'
                # user_dict['Working_time'] = f'{00}h {00}m'
            date_list.remove(attendance.date)
            report_dict[attendance.date.day] = user_dict

    
    # total_over_time-=total_seconds
    # mm,ss=divmod(total_over_time, 60)
    
    # hh,mm = divmod(mm, 60)
    # total_OT= f'{hh}h {mm}m'
    # # total_OT = hh
    # print('total_OT',total_OT)
    

    
    
    total_leave_present=len(leave_type_date['CL'])+len(leave_type_date['ML'])+len(leave_type_date['SL'])+len(leave_type_date['EL'])+len(leave_type_date['OL'])
    try:
        for i in leave_type_date['CL']:
            for date in date_list:
                
                
                if str(date) in cl_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'CL'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for i in leave_type_date['ML']:
            for date in date_list:
                    
                if str(date) in ml_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'ML'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for i in leave_type_date['SL']:
            
            for date in date_list:
                    
                if str(date) in sl_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'SL'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for i in leave_type_date['EL']:
            for date in date_list:
                    
                if str(date) in el_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'EL'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for i in leave_type_date['OL']:
            for date in date_list:
                    
                if str(date) in ol_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'OL'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for i in ul_date_list['UL']:
            for date in date_list:
                    
                if str(date) in ul_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'UL'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for holiday in holidays:
            if holiday.date in date_list:
                user_dict = {}
                user_dict['date'] = f'{holiday.date}   {holiday.date.strftime("%A")}'
                user_dict['status'] = 'H'
                if holiday.date in ul_leave_date_list:
                    total_present=0
                else:
                    total_present+=1
                report_dict[holiday.date.day] = user_dict
                date_list.remove(holiday.date)
    except:
        pass
        

    for date in date_list:
        user_dict = {}
        user_dict['date'] = f'{date}   {date.strftime("%A")}'
        user_dict['status'] = 'A'
        
        report_dict[date.day] = user_dict

    dictionary_items = report_dict.items()
    report_dict = sorted(dictionary_items)
    leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
    
    current_date = today.today()
    currentMonth = datetime.datetime.now().month
    # if employee.emplyment_status=='resign' or employee.emplyment_status=='leftee':
    #     current_date = left_employee.leftee_date
    
    first_day_of_the_month = today.today().replace(day=1)
    
    if int(month)==currentMonth:
        

        if employee.joining_date.month == currentMonth:
            current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__lte=current_date,date__gte = employee.joining_date)
        else:
            current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__gte=first_day_of_the_month,date__lte=current_date)

        holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id)
        after_holiday=len(holidays)-len(current_holidays)
        
        total_leave_holiday=total_present-after_holiday
        
        
        total_present=total_present+len(set(all_leave_list))
        total_present = total_present-holiday_count + len(current_holidays)

        
        num_days = today.today().day
        total_absent=num_days-total_present
        
        total_holiday=len(current_holidays)
        present=total_present-len(current_holidays)
        
        
        
    else:
        
        
        total_present+=len(set(all_leave_list))
    
        total_absent=num_days-total_present
        total_holiday=len(holidays)
        present=total_present-len(holidays)
    context = {
        'employee': employee,
        'report_dict': report_dict,
        
        
        'month': datetime.datetime(1900, int(month), 1).strftime('%B'),
        'year': year,
        
        'total_present':total_present,
        'present':physical_present,
        # 'total_holiday':total_holiday,
        'total_holiday':holiday_count,
        # 'total_OT':total_OT,
        'total_absent':total_absent,
        'leave_type_date':leave_type_date,
        'total_leave':len(set(all_leave_list))
    }

    return context




def single_employee_attendance_parameters(employee, month, year):
                employee = employee
                month = month
                month_number = month
                year = year
                year_leave = year

                num_days = monthrange(int(year), int(month))[1]
                report_dict = {}    


                atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__year=year, date__month=month,date__gte = employee.joining_date,log_deleted=False)
                
                
                today=datetime.date.today()
                holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month,date__gte = employee.joining_date, branch__id = employee.branch.id)

                # print('roaster_holiday_list',list(roaster_holiday_list))

                temp_holiday_date = []

                if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
                    left_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id)
                    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month,date__gte = employee.joining_date, date__lte = left_employee.leftee_date,  branch__id = employee.branch.id)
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
                    # roaster_duty_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,branch__id = employee.branch.id,date__gte = employee.joining_date,group_plan__type='weekday',employee=employee).values_list('date',flat=True)
                    # print('holiday_date66',holiday_date)
                    temp_date_list=[]
                    for item in temp_holiday_date:
                        if not roaster_plan_models.EmployeeGroupHistories.objects.filter(date=item,employee=employee).exists():
                            temp_date_list.append(item)
                    
                    holiday_date =  temp_date_list

                    # print('temp',holiday_date)
                    for date in roaster_holiday_list:
                        holiday_date.append(date)
                except:
                    pass
                holiday_date = [date for date in holiday_date if date <= today]
                # print()
                # print('temp_holiday_date',temp_holiday_date)
                # print('temp__date',temp_date_list)
                # print('roaster_holiday_list',roaster_holiday_list)
                # print('holiday_date',holiday_date)
                date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                if employee.emplyment_status=='left' or employee.emplyment_status=='resign':
                    
                    
                    if left_employee.month==month:
                        temp_date=str(left_employee.leftee_date.date())
                        x=temp_date.split('-')
                        day=int(x[2])
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{day}/{year}')]
                    else:
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                    

                    atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__year=year, date__month=month,date__lte = left_employee.leftee_date,log_deleted=False,date__gte = employee.joining_date)
                total_present=0
                total_over_time=0
                total_seconds = 0
                physical_present = 0
                
                leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
                   

                cl_date_list=leave_type_date['CL']
                ml_date_list=leave_type_date['ML']
                sl_date_list=leave_type_date['SL']
                el_date_list=leave_type_date['EL']
                ol_date_list=leave_type_date['OL']
                ul_date_list=leave_type_date['UL']

                all_leave_list = cl_date_list+ml_date_list+sl_date_list+el_date_list+ol_date_list
                temp_list = []
                for item in all_leave_list:
                        
                        if int(datetime.datetime.strptime(item, '%Y-%m-%d').month) == int(month):
                            temp_list.append(datetime.datetime.strptime(item, '%Y-%m-%d').date())
                        
                all_leave_list = temp_list
                ul_leave_date_list=[]
                for temp in ul_date_list:
                    if int(datetime.datetime.strptime(temp, '%Y-%m-%d').month) == int(month):
                        ul_leave_date_list.append(datetime.datetime.strptime(temp, '%Y-%m-%d').date())
                # print('temp',holiday_date)
                holiday_count =0
                for item in holiday_date:
                    if item in all_leave_list:
                        continue
                    elif item in ul_leave_date_list:
                        continue
                    else:
                        holiday_count+=1
                
                # print('holiday_dateuuuuuuuuu',holiday_date)
                for attendance in atttendances_list:
                    user_dict = {}
                    temp = {}

                   
                    if attendance.date in date_list and attendance.date not in all_leave_list:
                        user_dict['date'] = f'{attendance.date}   {attendance.date.strftime("%A")}'
                        status = day_of_status(attendance)
                        # if attendance.
                        # print('status',status,)
                        if status !='A' and attendance.date not in holiday_date :
                            total_present+=1
                            physical_present+=1
                            
                        
                        user_dict['status'] = status
                        if attendance.shift.start_time > attendance.in_time.time() and attendance.shift.over_time_boundary < attendance.in_time.time():
                            # print('a',type(attendance.in_time.time()))
                            # print('b',type(employee.shift_name.start_time))
                            # (hours=hour, minutes=minute, seconds=second)
                            # print('attendance.in_time',attendance.in_time)
                            enddelta = datetime.timedelta(hours=attendance.shift.start_time.hour, minutes=attendance.shift.start_time.minute, seconds=attendance.shift.start_time.second)
                            startdelta = datetime.timedelta(hours=attendance.in_time.hour, minutes=attendance.in_time.minute, seconds=attendance.in_time.second)
                            befor_intime= (enddelta - startdelta).seconds
                            mm,ss=divmod(befor_intime, 60)
                            if attendance.shift.intime_boundary_minute == 0:
                                user_dict['in_time'] = attendance.in_time.time

                            elif mm > attendance.shift.intime_boundary_minute:
                                minute_list=[60-attendance.shift.intime_boundary_minute,60-attendance.shift.intime_boundary_minute+1,60-attendance.shift.intime_boundary_minute+2,60-attendance.shift.intime_boundary_minute+3]
                                minute=random.choice(minute_list)
                                user_dict['in_time'] =attendance.in_time.replace(minute=minute).time

                            else:
                                # print(employee.shift_name.start_time)
                                user_dict['in_time'] = attendance.in_time.time
                        else:
                            user_dict['in_time'] = attendance.in_time.time                
                        
                        user_dict['out_time'] = attendance.actual_out_time.time
                        # if attendance.in_time.time() == attendance.out_time.time():
                        if attendance.out_time - attendance.in_time <= timedelta(minutes=1) and attendance.out_time - attendance.in_time >= timedelta(minutes=0):
                            if attendance.in_time.time() < attendance.shift.single_punch_time:
                                user_dict['out_time'] = None
                            else:
                                user_dict['in_time'] = None



                        if employee.designation.ot_type == 'fixed_ot':
                            shift_end_datetime = datetime.datetime.combine(
                                attendance.date,   # অথবা attendance.actual_out_time.date()
                                attendance.shift.end_time
                            )
                            actual_shift_end_datetime = shift_end_datetime + timedelta(hours=2)
                            # print('actual_out_time', actual_shift_end_datetime.time())
                            if attendance.actual_out_time.time() > actual_shift_end_datetime.time():
                                user_dict['out_time'] = actual_shift_end_datetime.time


                        user_dict['over_time'] = attendance.date
                        user_dict['created_by'] = attendance.created_by
                        user_dict['updated_by'] = attendance.updated_by
                        user_dict['input_method'] = attendance.input_method
                        user_dict['shift'] = attendance.shift
                        
                        if attendance.date not in holiday_date:
                            over_time = per_day_over_time(attendance, holiday=False)
                            total_over_time+=over_time
                            mm,ss=divmod(over_time, 60)
                            hh,mm = divmod(mm, 60)

                            total_seconds = total_seconds+ss
                           

                            
                            user_dict['over_time'] = f'{hh}h {mm}m'
                        
                        working_time = perday_working(attendance)
                        
                        mm,ss=divmod(working_time, 60)
                        hh,mm = divmod(mm, 60)
                        user_dict['Working_time'] = f'{hh}h {mm}m'
                        
                        
                        
                        if attendance.date in holiday_date:
                            
                            user_dict['status'] = "H"
                            
                            total_present+=1
                            

                            over_time = per_day_over_time(attendance, holiday=True)
                            fixid_date='02-01-2024'
                            demo_date = datetime.datetime.strptime(fixid_date,'%m-%d-%Y')
                            if attendance.date >= demo_date.date():
                                ot_hours = over_time // 3600
                                ot_minutes = (over_time % 3600) // 60
                                if ot_minutes > attendance.shift.overtime_counting_mintue:
                                    over_time = ((over_time // 3600)*3600)+3600
                                else:
                                    over_time = ((over_time // 3600)*3600)
                                # print('over time',over_time)
                            total_over_time+=over_time
                            mm,ss=divmod(over_time, 60)

                            hh,mm = divmod(mm, 60)
                            total_seconds = total_seconds+ss
                            
                            user_dict['over_time'] = f'{hh}h {mm}m'
                            user_dict['Working_time'] = f'{00}h {00}m'
                        date_list.remove(attendance.date)
                        report_dict[attendance.date.day] = user_dict

               
                total_over_time-=total_seconds
                mm,ss=divmod(total_over_time, 60)
                
                hh,mm = divmod(mm, 60)

                if employee.shift_name.overtime_counting_process=='minute_wise':
                    # total_OT= f'{hh}h {mm}m'
                    total_OT=round(hh+(mm/60),2)
                    jobcard_total_OT=f'{hh}h {mm}m'
                elif employee.shift_name.overtime_counting_process=='hour_wise' and  employee.shift_name.hour_wise_mintue_counting == "yes":
                    total_OT=round(hh+(mm/60),2)
                    jobcard_total_OT=f'{hh}h {mm}m'
                elif employee.shift_name.overtime_counting_process=='hour_wise':
                    total_OT = hh
                    jobcard_total_OT=hh
                

                
            
               
                
                total_leave_present=len(leave_type_date['CL'])+len(leave_type_date['ML'])+len(leave_type_date['SL'])+len(leave_type_date['EL'])+len(leave_type_date['OL'])
                try:
                    for i in leave_type_date['CL']:
                        for date in date_list:
                            
                            
                            if str(date) in cl_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'CL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    salary_ml_count=0
                    for i in leave_type_date['ML']:
                        for date in date_list:
                                
                            if str(date) in ml_date_list:
                                salary_ml_count +=1
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'ML'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in leave_type_date['SL']:
                        
                        for date in date_list:
                                
                            if str(date) in sl_date_list:
                              
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'SL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in leave_type_date['EL']:
                        for date in date_list:
                                
                            if str(date) in el_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'EL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in leave_type_date['OL']:
                        for date in date_list:
                                
                            if str(date) in ol_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'OL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in ul_date_list['UL']:
                        for date in date_list:
                                
                            if str(date) in ul_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'UL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for holiday in holiday_date:
                        if holiday in date_list:
                            user_dict = {}
                            user_dict['date'] = f'{holiday}   {holiday.strftime("%A")}'
                            user_dict['status'] = 'H'
                            if holiday in ul_leave_date_list:
                                total_present=0
                            else:
                                total_present+=1
                            report_dict[holiday.day] = user_dict
                            date_list.remove(holiday)
                except:
                    pass
                    
            
                for date in date_list:
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'A'
                   
                    report_dict[date.day] = user_dict

                dictionary_items = report_dict.items()
                report_dict = sorted(dictionary_items)
                leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
                
                current_date = today.today()
                currentMonth = datetime.datetime.now().month
                currentyear = datetime.datetime.now().year
                if employee.emplyment_status=='resign' or employee.emplyment_status=='leftee':
                    current_date = left_employee.leftee_date

                first_day_of_the_month = today.today().replace(day=1)
                
                if int(month)==currentMonth and int(year)== currentyear:
                    

                    if employee.joining_date.month == currentMonth:
                        
                        roaster_holiday_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,date__gte = employee.joining_date,employee=employee,group_plan__type='holiday',date__lte=current_date,).values_list('date',flat=True)
                        current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__lte=current_date,date__gte = employee.joining_date)
                        if roaster_holiday_list:
                            current_holidays=len(roaster_holiday_list)
                            # temp_holiday_date=[]
                            print('dd')
                        else:
                            current_holidays=len(current_holidays)
                        print('current_holidays',current_holidays)
                    else:
                        roaster_holiday_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,date__gte=first_day_of_the_month,date__lte=current_date,employee=employee,group_plan__type='holiday').values_list('date',flat=True)
                        current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__gte=first_day_of_the_month,date__lte=current_date).exclude(date__in=list(roaster_holiday_list))
                        # if roaster_holiday_list:
                        #     current_holidays=len(roaster_holiday_list)
                        #     # temp_holiday_date=[]
                        #     print('dd')
                        # else:
                        current_holidays=len(current_holidays)
                    roaster_holiday_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,employee=employee,group_plan__type='holiday',date__lte=current_date,).values_list('date',flat=True)
                    if roaster_holiday_list:
                        holidays=len(roaster_holiday_list)
                    else:
                        holidays = len(holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__gte = employee.joining_date,))
                    after_holiday=holidays-current_holidays
                    total_leave_holiday=total_present-after_holiday
                    total_present=total_present+len(set(all_leave_list))
                    # print('total_present',total_present)

                    # total_present = total_present-holiday_count + current_holidays

                    
                    num_days = today.today().day
                    if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
                        if left_employee.month == month:
                            num_days = left_employee.leftee_date.day
                    total_absent=num_days-total_present
                   
                    total_holiday=current_holidays
                    present=total_present-current_holidays
                else:
                    total_present+=len(set(all_leave_list))
                
                    total_absent=num_days-total_present
                    total_holiday=len(holidays)
                    present=total_present-len(holidays)
                ml_num_days = monthrange(int(year), int(month))[1]
                first_day=datetime.datetime(int(year), int(month), int(1))
                last_day=datetime.datetime(int(year), int(month), int(ml_num_days))
                salary_ml=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,leave_type='ML',status='Approved',from_date__lte=first_day.date(), to_date__gte=last_day.date())
                if salary_ml:
                    report_dict = {}    
                    for current_date in range((last_day- first_day).days + 1):
                        user_dict = {}
                        temp_date= (first_day + timedelta(days=current_date)).strftime("%Y-%m-%d")
                        temp_date= datetime.datetime.strptime(temp_date, "%Y-%m-%d")
                        # print('temp_date',temp_date)
                                           
                        user_dict['date'] = f'{temp_date.date()}   {temp_date.strftime("%A")}'
                        user_dict['status'] = 'ML'
                    
                        report_dict[temp_date.day] = user_dict
                    dictionary_items = report_dict.items()
                    report_dict = sorted(dictionary_items)
                    total_present=num_days
                    total_absent=0
                    # for report in report_dict:
                    #     print('report',report)
                    #     report_dict['status'] = 'ML'
                # print(report_dict)
                context = {
                    'employee': employee,
                    'report_dict': report_dict,
                    
                    
                    'month': datetime.datetime(1900, int(month), 1).strftime('%B'),
                    'year': year,
                    
                    'total_present':total_present,
                    'present':physical_present,
                    # 'total_holiday':total_holiday,
                    'total_holiday':holiday_count,
                    'total_OT':total_OT,
                    'total_absent':total_absent,
                    'leave_type_date':leave_type_date,
                    'total_leave':len(set(all_leave_list)),
                    'jobcard_total_OT':jobcard_total_OT,

                    'salary_ml_count':salary_ml_count if salary_ml_count is not None else 0,
                }

                return context
def single_employee_attendance_with_row_data_parameters(employee, month, year):
                employee = employee
                month = month
                month_number = month
                year = year
                year_leave = year

                num_days = monthrange(int(year), int(month))[1]
                report_dict = {}    


                atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__year=year, date__month=month,date__gte = employee.joining_date,log_deleted=False)
                
                
                today=datetime.date.today()
                holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month,date__gte = employee.joining_date, branch__id = employee.branch.id)

                # print('roaster_holiday_list',list(roaster_holiday_list))

                temp_holiday_date = []

                if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
                    left_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id)
                    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month,date__gte = employee.joining_date, date__lte = left_employee.leftee_date,  branch__id = employee.branch.id)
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
                    # roaster_duty_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,branch__id = employee.branch.id,date__gte = employee.joining_date,group_plan__type='weekday',employee=employee).values_list('date',flat=True)
                    # print('holiday_date66',holiday_date)
                    temp_date_list=[]
                    for item in temp_holiday_date:
                        if not roaster_plan_models.EmployeeGroupHistories.objects.filter(date=item,employee=employee).exists():
                            temp_date_list.append(item)
                    
                    holiday_date =  temp_date_list

                    # print('temp',holiday_date)
                    for date in roaster_holiday_list:
                        holiday_date.append(date)
                except:
                    pass
                holiday_date = [date for date in holiday_date if date <= today]
                # print()
                # print('temp_holiday_date',temp_holiday_date)
                # print('temp__date',temp_date_list)
                # print('roaster_holiday_list',roaster_holiday_list)
                # print('holiday_date',holiday_date)
                date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                if employee.emplyment_status=='left' or employee.emplyment_status=='resign':
                    
                    
                    if left_employee.month==month:
                        temp_date=str(left_employee.leftee_date.date())
                        x=temp_date.split('-')
                        day=int(x[2])
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{day}/{year}')]
                    else:
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                    

                    atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__year=year, date__month=month,date__lte = left_employee.leftee_date,log_deleted=False,date__gte = employee.joining_date)
                total_present=0
                total_over_time=0
                total_seconds = 0
                physical_present = 0
                
                leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
                   

                cl_date_list=leave_type_date['CL']
                ml_date_list=leave_type_date['ML']
                sl_date_list=leave_type_date['SL']
                el_date_list=leave_type_date['EL']
                ol_date_list=leave_type_date['OL']
                ul_date_list=leave_type_date['UL']

                all_leave_list = cl_date_list+ml_date_list+sl_date_list+el_date_list+ol_date_list
                temp_list = []
                for item in all_leave_list:
                        
                        if int(datetime.datetime.strptime(item, '%Y-%m-%d').month) == int(month):
                            temp_list.append(datetime.datetime.strptime(item, '%Y-%m-%d').date())
                        
                all_leave_list = temp_list
                ul_leave_date_list=[]
                for temp in ul_date_list:
                    if int(datetime.datetime.strptime(temp, '%Y-%m-%d').month) == int(month):
                        ul_leave_date_list.append(datetime.datetime.strptime(temp, '%Y-%m-%d').date())
                # print('temp',holiday_date)
                holiday_count =0
                for item in holiday_date:
                    if item in all_leave_list:
                        continue
                    elif item in ul_leave_date_list:
                        continue
                    else:
                        holiday_count+=1
                
                # print('holiday_dateuuuuuuuuu',holiday_date)
                for attendance in atttendances_list:
                    user_dict = {}
                    temp = {}

                   
                    if attendance.date in date_list and attendance.date not in all_leave_list:
                        user_dict['date'] = f'{attendance.date}   {attendance.date.strftime("%A")}'
                        status = day_of_status(attendance)
                        # if attendance.
                        # print('status',status,)
                        if status !='A' and attendance.date not in holiday_date :
                            total_present+=1
                            physical_present+=1
                            
                        
                        user_dict['status'] = status
                        if attendance.shift.start_time > attendance.in_time.time() and attendance.shift.over_time_boundary < attendance.in_time.time():
                            # print('a',type(attendance.in_time.time()))
                            # print('b',type(employee.shift_name.start_time))
                            # (hours=hour, minutes=minute, seconds=second)
                            # print('attendance.in_time',attendance.in_time)
                            enddelta = datetime.timedelta(hours=attendance.shift.start_time.hour, minutes=attendance.shift.start_time.minute, seconds=attendance.shift.start_time.second)
                            startdelta = datetime.timedelta(hours=attendance.in_time.hour, minutes=attendance.in_time.minute, seconds=attendance.in_time.second)
                            befor_intime= (enddelta - startdelta).seconds
                            mm,ss=divmod(befor_intime, 60)
                            if attendance.shift.intime_boundary_minute == 0:
                                user_dict['in_time'] = attendance.in_time.time

                            elif mm > attendance.shift.intime_boundary_minute:
                                minute_list=[60-attendance.shift.intime_boundary_minute,60-attendance.shift.intime_boundary_minute+1,60-attendance.shift.intime_boundary_minute+2,60-attendance.shift.intime_boundary_minute+3]
                                minute=random.choice(minute_list)
                                user_dict['in_time'] =attendance.in_time.replace(minute=minute).time

                            else:
                                # print(employee.shift_name.start_time)
                                user_dict['in_time'] = attendance.in_time.time
                        else:
                            user_dict['in_time'] = attendance.in_time.time                
                        # print('user_dict',user_dict['in_time'])
                        temp_out_time=None
                        if attendance.final_out_time is not None:
                            user_dict['out_time'] = attendance.final_out_time.time
                            temp_out_time=attendance.final_out_time
                        else:
                            user_dict['out_time'] = attendance.actual_out_time.time
                            temp_out_time=attendance.actual_out_time
                        # if attendance.in_time.time() == attendance.out_time.time():
                        if temp_out_time - attendance.in_time <= timedelta(minutes=1) and temp_out_time - attendance.in_time >= timedelta(minutes=0):
                            if attendance.in_time.time() < attendance.shift.single_punch_time:
                                user_dict['out_time'] = None
                            else:
                                user_dict['in_time'] = None
                        user_dict['over_time'] = attendance.date
                        user_dict['created_by'] = attendance.created_by
                        user_dict['updated_by'] = attendance.updated_by
                        user_dict['input_method'] = attendance.input_method
                        user_dict['shift'] = attendance.shift
                        
                        if attendance.date not in holiday_date:
                            over_time = per_day_over_time_row_data(attendance, holiday=False)
                            total_over_time+=over_time
                            mm,ss=divmod(over_time, 60)
                            hh,mm = divmod(mm, 60)

                            total_seconds = total_seconds+ss
                           

                            
                            user_dict['over_time'] = f'{hh}h {mm}m'
                        
                        working_time = perday_working(attendance)
                        
                        mm,ss=divmod(working_time, 60)
                        hh,mm = divmod(mm, 60)
                        user_dict['Working_time'] = f'{hh}h {mm}m'
                        
                        
                        
                        if attendance.date in holiday_date:
                            
                            user_dict['status'] = "H"
                            
                            total_present+=1
                            

                            over_time = per_day_over_time_row_data(attendance, holiday=True)
                            fixid_date='02-01-2024'
                            demo_date = datetime.datetime.strptime(fixid_date,'%m-%d-%Y')
                            if attendance.date >= demo_date.date():
                                ot_hours = over_time // 3600
                                ot_minutes = (over_time % 3600) // 60
                                if ot_minutes > attendance.shift.overtime_counting_mintue:
                                    over_time = ((over_time // 3600)*3600)+3600
                                else:
                                    over_time = ((over_time // 3600)*3600)
                                # print('over time',over_time)
                            total_over_time+=over_time
                            mm,ss=divmod(over_time, 60)

                            hh,mm = divmod(mm, 60)
                            total_seconds = total_seconds+ss
                            
                            user_dict['over_time'] = f'{hh}h {mm}m'
                            user_dict['Working_time'] = f'{00}h {00}m'
                        date_list.remove(attendance.date)
                        report_dict[attendance.date.day] = user_dict

               
                total_over_time-=total_seconds
                mm,ss=divmod(total_over_time, 60)
                
                hh,mm = divmod(mm, 60)

                if employee.shift_name.overtime_counting_process=='minute_wise':
                    # total_OT= f'{hh}h {mm}m'
                    total_OT=round(hh+(mm/60),2)
                    jobcard_total_OT=f'{hh}h {mm}m'
                elif employee.shift_name.overtime_counting_process=='hour_wise':
                    total_OT = hh
                    jobcard_total_OT=hh

                
            
               
                
                total_leave_present=len(leave_type_date['CL'])+len(leave_type_date['ML'])+len(leave_type_date['SL'])+len(leave_type_date['EL'])+len(leave_type_date['OL'])
                try:
                    for i in leave_type_date['CL']:
                        for date in date_list:
                            
                            
                            if str(date) in cl_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'CL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    salary_ml_count=0
                    for i in leave_type_date['ML']:
                        for date in date_list:
                                
                            if str(date) in ml_date_list:
                                salary_ml_count +=1
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'ML'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in leave_type_date['SL']:
                        
                        for date in date_list:
                                
                            if str(date) in sl_date_list:
                              
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'SL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in leave_type_date['EL']:
                        for date in date_list:
                                
                            if str(date) in el_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'EL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in leave_type_date['OL']:
                        for date in date_list:
                                
                            if str(date) in ol_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'OL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in ul_date_list['UL']:
                        for date in date_list:
                                
                            if str(date) in ul_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'UL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for holiday in holiday_date:
                        if holiday in date_list:
                            user_dict = {}
                            user_dict['date'] = f'{holiday}   {holiday.strftime("%A")}'
                            user_dict['status'] = 'H'
                            if holiday in ul_leave_date_list:
                                total_present=0
                            else:
                                total_present+=1
                            report_dict[holiday.day] = user_dict
                            date_list.remove(holiday)
                except:
                    pass
                    
            
                for date in date_list:
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'A'
                   
                    report_dict[date.day] = user_dict

                dictionary_items = report_dict.items()
                report_dict = sorted(dictionary_items)
                leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
                
                current_date = today.today()
                currentMonth = datetime.datetime.now().month
                currentyear = datetime.datetime.now().year
                if employee.emplyment_status=='resign' or employee.emplyment_status=='leftee':
                    current_date = left_employee.leftee_date

                first_day_of_the_month = today.today().replace(day=1)
                
                if int(month)==currentMonth and int(year)== currentyear:
                    

                    if employee.joining_date.month == currentMonth:
                        
                        roaster_holiday_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,date__gte = employee.joining_date,employee=employee,group_plan__type='holiday',date__lte=current_date,).values_list('date',flat=True)
                        current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__lte=current_date,date__gte = employee.joining_date)
                        if roaster_holiday_list:
                            current_holidays=len(roaster_holiday_list)
                            # temp_holiday_date=[]
                            print('dd')
                        else:
                            current_holidays=len(current_holidays)
                        print('current_holidays',current_holidays)
                    else:
                        roaster_holiday_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,date__gte=first_day_of_the_month,date__lte=current_date,employee=employee,group_plan__type='holiday').values_list('date',flat=True)
                        current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__gte=first_day_of_the_month,date__lte=current_date).exclude(date__in=list(roaster_holiday_list))
                        # if roaster_holiday_list:
                        #     current_holidays=len(roaster_holiday_list)
                        #     # temp_holiday_date=[]
                        #     print('dd')
                        # else:
                        current_holidays=len(current_holidays)
                    roaster_holiday_list=roaster_plan_models.EmployeeGroupHistories.objects.filter(date__month=month,date__year=year,employee=employee,group_plan__type='holiday',date__lte=current_date,).values_list('date',flat=True)
                    if roaster_holiday_list:
                        holidays=len(roaster_holiday_list)
                    else:
                        holidays = len(holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__gte = employee.joining_date,))
                    after_holiday=holidays-current_holidays
                    total_leave_holiday=total_present-after_holiday
                    total_present=total_present+len(set(all_leave_list))
                    # print('total_present',total_present)

                    # total_present = total_present-holiday_count + current_holidays

                    
                    num_days = today.today().day
                    if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
                        if left_employee.month == month:
                            num_days = left_employee.leftee_date.day
                    total_absent=num_days-total_present
                   
                    total_holiday=current_holidays
                    present=total_present-current_holidays
                else:
                    total_present+=len(set(all_leave_list))
                
                    total_absent=num_days-total_present
                    total_holiday=len(holidays)
                    present=total_present-len(holidays)
                ml_num_days = monthrange(int(year), int(month))[1]
                first_day=datetime.datetime(int(year), int(month), int(1))
                last_day=datetime.datetime(int(year), int(month), int(ml_num_days))
                salary_ml=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,leave_type='ML',status='Approved',from_date__lte=first_day.date(), to_date__gte=last_day.date())
                if salary_ml:
                    report_dict = {}    
                    for current_date in range((last_day- first_day).days + 1):
                        user_dict = {}
                        temp_date= (first_day + timedelta(days=current_date)).strftime("%Y-%m-%d")
                        temp_date= datetime.datetime.strptime(temp_date, "%Y-%m-%d")
                        # print('temp_date',temp_date)
                                           
                        user_dict['date'] = f'{temp_date.date()}   {temp_date.strftime("%A")}'
                        user_dict['status'] = 'ML'
                    
                        report_dict[temp_date.day] = user_dict
                    dictionary_items = report_dict.items()
                    report_dict = sorted(dictionary_items)
                    total_present=num_days
                    total_absent=0
                    # for report in report_dict:
                    #     print('report',report)
                    #     report_dict['status'] = 'ML'
                # print(report_dict)
                context = {
                    'employee': employee,
                    'report_dict': report_dict,
                    
                    
                    'month': datetime.datetime(1900, int(month), 1).strftime('%B'),
                    'year': year,
                    
                    'total_present':total_present,
                    'present':physical_present,
                    # 'total_holiday':total_holiday,
                    'total_holiday':holiday_count,
                    'total_OT':total_OT,
                    'total_absent':total_absent,
                    'leave_type_date':leave_type_date,
                    'total_leave':len(set(all_leave_list)),
                    'jobcard_total_OT':jobcard_total_OT,

                    'salary_ml_count':salary_ml_count if salary_ml_count is not None else 0,
                }

                return context



def partial_single_employee_attendance_parameters(employee, from_date,to_date, year):
                employee = employee
                year = year
                year_leave = year

                num_days = (to_date-from_date).days+1
                report_dict = {}    
                from_date=from_date
                # print('ashraful',from_date,'to_date',to_date)
                to_date=to_date
                atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__year=int(year), date__gte=from_date, date__lte=to_date,log_deleted=False)
                
                # print('employee',employee,'atttendances_list',atttendances_list)
                if from_date>employee.joining_date:
                    from_date=from_date
                else:
                    from_date=employee.joining_date
                holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__gte=from_date, date__lte=to_date, branch__id = employee.branch.id)

                holiday_date = []
                # print(employee.emplyment_status)

                if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
                    left_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id)
                    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__gte = employee.joining_date, date__lte = left_employee.leftee_date,  branch__id = employee.branch.id)
                for holiday in holidays:
                    holiday_date.append(holiday.date)
                    # print(holiday.date)
                frist_month=from_date.month
                month=int(frist_month)
                # frist_day=from_date.day()
                # frist_day=int(frist_day)
                # last_day=to_date.date.day()
                # last_day=int(last_day)
                # last_month=to_date.month
                # date_list=pd.date_range(start=from_date,end=to_date)
                # print('date_list1',date_list)
                
                date_list = [d.to_pydatetime().date() for d in pd.date_range(start=from_date, end=to_date)]
                # print('date_list',date_list)
                # date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{frist_month}/frist_day/{year}', end=f'{last_month}/{last_day}/{year}')]
                if employee.emplyment_status=='left' or employee.emplyment_status=='resign':
                    
                    
                    if left_employee.month==month:
                        temp_date=str(left_employee.leftee_date.date())
                        x=temp_date.split('-')
                        day=int(x[2])
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{day}/{year}')]
                    else:
                        date_list = [d.to_pydatetime().date() for d in pd.date_range(start=f'{month}/1/{year}', end=f'{month}/{num_days}/{year}')]
                    

                    # atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__year=year, date__month=month,date__lte = left_employee.leftee_date,log_deleted=False,date__gte = employee.joining_date)
                    atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__year=year, date__month=month,log_deleted=False,date__gte=from_date, date__lte=to_date)
                total_present=0
                total_over_time=0
                total_seconds = 0
                physical_present = 0
                month_number=from_date.month
                # leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
                leave_type_date = partial_leave_date_type_wise(employee,from_date,to_date)
                   

                cl_date_list=leave_type_date['CL']
                ml_date_list=leave_type_date['ML']
                sl_date_list=leave_type_date['SL']
                el_date_list=leave_type_date['EL']
                ol_date_list=leave_type_date['OL']
                ul_date_list=leave_type_date['UL']

                all_leave_list = cl_date_list+ml_date_list+sl_date_list+el_date_list+ol_date_list
                temp_list = []
                for item in all_leave_list:

                    if int(datetime.datetime.strptime(item, '%Y-%m-%d').month) == int(month):
                        temp_list.append(datetime.datetime.strptime(item, '%Y-%m-%d').date())
                        
                all_leave_list = temp_list
                
                
                holiday_count =0
                
                
                if ul_date_list is not None:
                    ul_date=[]
                    for ul in ul_date_list:
                        date_object = dtdate.strptime(ul, '%Y-%m-%d').date()
                        ul_date.append(date_object)
                
                
                
                
                
                for item in holiday_date:
                    if item in all_leave_list:
                        continue
                    else:
                        holiday_count+=1
                

                
                for attendance in atttendances_list:
                    # print('employee',employee,'attendance',attendance.date)
                    user_dict = {}
                    temp = {}

                   
                    
                    if attendance.date in date_list and attendance.date not in all_leave_list:
                        # print('employee',employee,'attendance',attendance)
                        user_dict['date'] = f'{attendance.date}   {attendance.date.strftime("%A")}'
                        status = day_of_status(attendance)
                        # if attendance.
                        
                        if status !='A' and attendance.date not in holiday_date :
                            print('employee',employee,'attendance',attendance.date)

                            total_present+=1
                            # print('total_present',total_present)
                            physical_present+=1
                            
                       
                        user_dict['status'] = status
                        user_dict['in_time'] = attendance.in_time.time
                        user_dict['out_time'] = attendance.out_time.time
                        user_dict['over_time'] = attendance.date
                        user_dict['created_by'] = attendance.created_by
                        user_dict['updated_by'] = attendance.updated_by
                        user_dict['input_method'] = attendance.input_method
                        user_dict['shift'] = attendance.shift
                        if attendance.date not in holiday_date:
                            over_time = per_day_over_time(attendance, holiday=False)
                            total_over_time+=over_time
                            mm,ss=divmod(over_time, 60)
                            hh,mm = divmod(mm, 60)

                            total_seconds = total_seconds+ss
                           

                            
                            user_dict['over_time'] = f'{hh}h {mm}m'
                        
                        working_time = perday_working(attendance)
                        
                        mm,ss=divmod(working_time, 60)
                        hh,mm = divmod(mm, 60)
                        user_dict['Working_time'] = f'{hh}h {mm}m'
                        
                        
                        
                        if attendance.date in holiday_date:
                            
                            user_dict['status'] = "H"
                            
                            total_present+=1
                            

                            over_time = per_day_over_time(attendance, holiday=True)
                            fixid_date='02-01-2024'
                            demo_date = datetime.datetime.strptime(fixid_date,'%m-%d-%Y')
                            if attendance.date >= demo_date.date():
                                ot_hours = over_time // 3600
                                ot_minutes = (over_time % 3600) // 60
                                if ot_minutes > attendance.shift.overtime_counting_mintue:
                                    over_time = ((over_time // 3600)*3600)+3600
                                else:
                                    over_time = ((over_time // 3600)*3600)
                                # print('over time',over_time)
                            total_over_time+=over_time
                            mm,ss=divmod(over_time, 60)

                            hh,mm = divmod(mm, 60)
                            total_seconds = total_seconds+ss
                            
                            user_dict['over_time'] = f'{hh}h {mm}m'
                            user_dict['Working_time'] = f'{00}h {00}m'
                        date_list.remove(attendance.date)
                        report_dict[attendance.date.day] = user_dict

               
                total_over_time-=total_seconds
                mm,ss=divmod(total_over_time, 60)
                
                hh,mm = divmod(mm, 60)

                if employee.shift_name.overtime_counting_process=='minute_wise':
                    # total_OT= f'{hh}h {mm}m'
                    total_OT=round(hh+(mm/60),2)
                    jobcard_total_OT=f'{hh}h {mm}m'
                elif employee.shift_name.overtime_counting_process=='hour_wise':
                    total_OT = hh
                    jobcard_total_OT=hh

                #         if attendance.date not in holiday_date:
                #             over_time = per_day_over_time(attendance, holiday=False)
                #             total_over_time+=over_time
                #             mm,ss=divmod(over_time, 60)
                #             hh,mm = divmod(mm, 60)

                #             total_seconds = total_seconds+ss
                           

                            
                #             user_dict['over_time'] = f'{hh}h {mm}m'
                        
                #         working_time = perday_working(attendance)
                        
                #         mm,ss=divmod(working_time, 60)
                #         hh,mm = divmod(mm, 60)
                #         user_dict['Working_time'] = f'{hh}h {mm}m'
                        
                        
                        
                #         if attendance.date in holiday_date:
                            
                #             user_dict['status'] = "H"
                            
                #             total_present+=1
                            

                #             over_time = per_day_over_time(attendance, holiday=True)
                #             total_over_time+=over_time
                #             mm,ss=divmod(over_time, 60)
                #             hh,mm = divmod(mm, 60)
                #             total_seconds = total_seconds+ss
                            
                #             user_dict['over_time'] = f'{hh}h {mm}m'
                #             user_dict['Working_time'] = f'{00}h {00}m'
                #         date_list.remove(attendance.date)
                #         report_dict[attendance.date.day] = user_dict

               
                # total_over_time-=total_seconds
                # mm,ss=divmod(total_over_time, 60)
                
                # hh,mm = divmod(mm, 60)
                # # total_OT= f'{hh}h {mm}m'
                # total_OT = hh
                
                
            
               
                
                total_leave_present=len(leave_type_date['CL'])+len(leave_type_date['ML'])+len(leave_type_date['SL'])+len(leave_type_date['EL'])+len(leave_type_date['OL'])
                try:
                    for i in leave_type_date['CL']:
                        for date in date_list:
                            
                            
                            if str(date) in cl_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'CL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in leave_type_date['ML']:
                        for date in date_list:
                                
                            if str(date) in ml_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'ML'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in leave_type_date['SL']:
                        
                        for date in date_list:
                                
                            if str(date) in sl_date_list:
                              
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'SL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in leave_type_date['EL']:
                        for date in date_list:
                                
                            if str(date) in el_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'EL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in leave_type_date['OL']:
                        for date in date_list:
                                
                            if str(date) in ol_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'OL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for i in ul_date_list['UL']:
                        for date in date_list:
                                
                            if str(date) in ul_date_list:
                                
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'UL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                
                except:
                    pass
                try:
                    for holiday in holidays:
                        if holiday.date in date_list:
                            user_dict = {}
                            user_dict['date'] = f'{holiday.date}   {holiday.date.strftime("%A")}'
                            user_dict['status'] = 'H'
                            # total_present+=1
                            if holiday.date in ul_date:
                                total_present+=0
                            else:
                                total_present+=1
                            report_dict[holiday.date.day] = user_dict
                            date_list.remove(holiday.date)
                except:
                    pass
                    
            
                for date in date_list:
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'A'
                   
                    report_dict[date.day] = user_dict

                dictionary_items = report_dict.items()
                report_dict = sorted(dictionary_items)
                # leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
                leave_type_date = partial_leave_date_type_wise(employee,from_date,to_date)
                
                current_date = today.today()
                currentMonth = datetime.datetime.now().month
                if employee.emplyment_status=='resign' or employee.emplyment_status=='leftee':
                    current_date = left_employee.leftee_date
                
                first_day_of_the_month = today.today().replace(day=1)
                month=from_date.month
                if int(month)==currentMonth:
                    if employee.joining_date.month == currentMonth:
                        current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__lte=current_date,date__gte = employee.joining_date)
                    else:
                        current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__gte=first_day_of_the_month,date__lte=current_date)

                    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id)
                    after_holiday=len(holidays)-len(current_holidays)
                   
                    total_leave_holiday=total_present-after_holiday
                    
                    
                    total_present=total_present+len(set(all_leave_list))
                    # total_present = total_present-holiday_count+len(current_holidays)
                    # total_present = total_present+1000

                    
                    num_days = (to_date-from_date).days+1
                    total_absent=num_days-total_present
                   
                    total_holiday=len(current_holidays)
                    present=total_present-len(current_holidays)
                   
                    
                    
                else:
                    
                    
                    total_present+=len(set(all_leave_list))
                
                    total_absent=num_days-total_present
                    total_holiday=len(holidays)
                    present=total_present-len(holidays)
                # print(report_dict)
                context = {
                    'employee': employee,
                    'report_dict': report_dict,
                    
                    
                    'month': datetime.datetime(1900, int(month), 1).strftime('%B'),
                    'year': year,
                    
                    'total_present':total_present,
                    'present':physical_present,
                    # 'total_holiday':total_holiday,
                    'total_holiday':holiday_count,
                    'total_OT':total_OT,
                    'total_absent':total_absent,
                    'leave_type_date':leave_type_date,
                    'total_leave':len(set(all_leave_list))
                }

                return context


def line_wise_ot_attendance_parameters(employee, date):
    date=date
    month_number=date.month
    month=date.month
    year_leave=date.year
    report={}
    report_dict = {}  
    holidays = holiday_setup_models.Holidays.objects.filter(date=date,branch__id = employee.branch.id)
    holiday_date = []
    for holiday in holidays:
        holiday_date.append(holiday.date)
    atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(date=date,employee__id=employee.id,log_deleted=False)
    leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
        

    cl_date_list=leave_type_date['CL']
    ml_date_list=leave_type_date['ML']
    sl_date_list=leave_type_date['SL']
    el_date_list=leave_type_date['EL']
    ol_date_list=leave_type_date['OL']
    ul_date_list=leave_type_date['UL']

    all_leave_list = cl_date_list+ml_date_list+sl_date_list+el_date_list+ol_date_list
    temp_list = []
    for item in all_leave_list:
            
            if int(datetime.datetime.strptime(item, '%Y-%m-%d').month) == int(month):
                temp_list.append(datetime.datetime.strptime(item, '%Y-%m-%d').date())
            
    all_leave_list = temp_list
    
    
    holiday_count =0
    for item in holiday_date:
        if item in all_leave_list:
            continue
        else:
            holiday_count+=1
    

    total_over_time=0
    total_seconds = 0
    for attendance in atttendances_list:
        user_dict = {}
        temp = {}

        
        
        if attendance.date not in all_leave_list:
            user_dict['date'] = f'{attendance.date}'
            status = day_of_status(attendance)
            # if attendance.
            
            # if status !='A' and attendance.date not in holiday_date :
            #     total_present+=1
            #     physical_present+=1
                
            
            user_dict['status'] = status
            user_dict['in_time'] = attendance.in_time.time
            user_dict['out_time'] = attendance.actual_out_time.time
            user_dict['over_time'] = attendance.date
            user_dict['created_by'] = attendance.created_by
            user_dict['updated_by'] = attendance.updated_by
            user_dict['input_method'] = attendance.input_method
            user_dict['shift'] = attendance.shift
            
            if attendance.date not in holiday_date:
                over_time = per_day_over_time(attendance, holiday=False)
                total_over_time+=over_time
                mm,ss=divmod(over_time, 60)
                hh,mm = divmod(mm, 60)

                total_seconds = total_seconds+ss
                

                
                user_dict['over_time'] = f'{hh}h {mm}m'
            
            working_time = total_perday_working(attendance)
            
            mm,ss=divmod(working_time, 60)
            hh,mm = divmod(mm, 60)
            user_dict['Working_time'] = f'{hh}h {mm}m'
            
            
            
            if attendance.date in holiday_date:
                
                user_dict['status'] = "H"
                
                # total_present+=1
                

                over_time = per_day_over_time(attendance, holiday=True)
                total_over_time+=over_time
                mm,ss=divmod(over_time, 60)
                hh,mm = divmod(mm, 60)
                total_seconds = total_seconds+ss
                
                user_dict['over_time'] = f'{hh}h {mm}m'
                user_dict['Working_time'] = f'{00}h {00}m'
            # date_list.remove(attendance.date)
            report_dict[attendance.date.day] = user_dict

    
    total_over_time-=total_seconds
    mm,ss=divmod(total_over_time, 60)
    
    hh,mm = divmod(mm, 60)
    # total_OT= f'{hh}h {mm}m'
    total_OT = hh
    if employee.shift_name.overtime_counting_process=='minute_wise':
        # total_OT= f'{hh}h {mm}m'
        total_OT=round(hh+(mm/60),2)
        jobcard_total_OT=f'{hh}h {mm}m'
    elif employee.shift_name.overtime_counting_process=='hour_wise':
        total_OT = hh
        jobcard_total_OT=hh
    
    

    
    
    total_leave_present=len(leave_type_date['CL'])+len(leave_type_date['ML'])+len(leave_type_date['SL'])+len(leave_type_date['EL'])+len(leave_type_date['OL'])
    try:
        for i in leave_type_date['CL']:
            for date in date_list:
                
                
                if str(date) in cl_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'CL'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for i in leave_type_date['ML']:
            for date in date_list:
                    
                if str(date) in ml_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'ML'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for i in leave_type_date['SL']:
            
            for date in date_list:
                    
                if str(date) in sl_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'SL'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for i in leave_type_date['EL']:
            for date in date_list:
                    
                if str(date) in el_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'EL'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for i in leave_type_date['OL']:
            for date in date_list:
                    
                if str(date) in ol_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'OL'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for i in ul_date_list['UL']:
            for date in date_list:
                    
                if str(date) in ul_date_list:
                    
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'UL'
                    report_dict[date.day] = user_dict
                    date_list.remove(date)
                    
    except:
        pass
    try:
        for holiday in holidays:
            if holiday.date in date_list:
                user_dict = {}
                user_dict['date'] = f'{holiday.date}   {holiday.date.strftime("%A")}'
                user_dict['status'] = 'H'
                total_present+=1
                report_dict[holiday.date.day] = user_dict
                date_list.remove(holiday.date)
    except:
        pass
    # report
    # for date in date_list:
    #     user_dict = {}
    #     user_dict['date'] = f'{date}   {date.strftime("%A")}'
    #     user_dict['status'] = 'A'
        
    #     report_dict[date.day] = user_dict

    dictionary_items = report_dict.items()
    report_dict = sorted(dictionary_items)
    # leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
    
    # current_date = today.today()
    # currentMonth = datetime.datetime.now().month
    # if employee.emplyment_status=='resign' or employee.emplyment_status=='leftee':
    #     current_date = left_employee.leftee_date
    
    # first_day_of_the_month = today.today().replace(day=1)
    
    # if int(month)==currentMonth:
        

    #     if employee.joining_date.month == currentMonth:
    #         current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__lte=current_date,date__gte = employee.joining_date)
    #     else:
    #         current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__gte=first_day_of_the_month,date__lte=current_date)

    #     holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id)
    #     after_holiday=len(holidays)-len(current_holidays)
        
    #     total_leave_holiday=total_present-after_holiday
        
        
    #     total_present=total_present+len(set(all_leave_list))
    #     total_present = total_present-holiday_count + len(current_holidays)

        
    #     num_days = today.today().day
    #     total_absent=num_days-total_present
        
    #     total_holiday=len(current_holidays)
    #     present=total_present-len(current_holidays)
        
        
        
    # else:
        
        
    #     total_present+=len(set(all_leave_list))
    
    #     total_absent=num_days-total_present
    #     total_holiday=len(holidays)
    #     present=total_present-len(holidays)
    context = {
        'employee': employee,
        'report_dict': report_dict,
        'total_OT':total_OT
        
        # 'month': datetime.datetime(1900, int(month), 1).strftime('%B'),
        # 'year': year,
        
        # 'total_present':total_present,
        # 'present':physical_present,
        # # 'total_holiday':total_holiday,
        # 'total_holiday':holiday_count,
        # 'total_OT':total_OT,
        # 'total_absent':total_absent,
        # 'leave_type_date':leave_type_date,
        # 'total_leave':len(set(all_leave_list))
    }

    return context



def food_allowance(employee):
    food=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='food')
   

    return food.benefit_type.amount
def conveyance_allowance(employee):
    conveyance=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='conveyance')

    return conveyance.benefit_type.amount
def medical_allowance(employee):
    medical=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='medical')

    return medical.benefit_type.amount
def basic_calculation(employee):
    basic_rules=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='basic')
    if basic_rules.benefit_type.which_percent=='gross' and basic_rules.benefit_type.is_percent==True:
        basic=employee.gross_salary*(basic_rules.benefit_type.how_much)/100
        
    elif basic_rules.benefit_type.which_percent=='gorss_without_benefit' and basic_rules.benefit_type.is_percent == True:
        food=food_allowance(employee)
        medical=medical_allowance(employee)
        conveyance=conveyance_allowance(employee)
        gross_without_benefit=employee.gross_salary-food-medical-conveyance
        basic=gross_without_benefit*(basic_rules.benefit_type.how_much)/100
    elif basic_rules.benefit_type.is_percent ==False:
        basic=basic_rules.benefit_type.amount
    else:
        basic=-1
    return  basic
def house_rent(employee):
    basic=basic_calculation(employee)
    if basic==-1:
        return False
    else:
        house_rent_rules=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='house_rent')
        if house_rent_rules.benefit_type.which_percent=='gross' and house_rent_rules.benefit_type.is_percent==True:
            house_rent=employee.gross_salary*(house_rent_rules.benefit_type.how_much)/100
        elif house_rent_rules.benefit_type.which_percent=='basic' and house_rent_rules.benefit_type.is_percent==True:
            house_rent=basic*(house_rent_rules.benefit_type.how_much)/100
        elif house_rent_rules.benefit_type.which_percent=='gross_without_benefit' and house_rent_rules.benefit_type.is_percent==True:
            food=food_allowance(employee)
            medical=medical_allowance(employee)
            conveyance=conveyance_allowance(employee)
            gross_without_benefit=employee.gross_salary-food-medical-conveyance
            house_rent=gross_without_benefit*(house_rent_rules.benefit_type.how_much)/100
        else:
            house_rent=-1
        return house_rent




def per_day_over_time_row_data(attendance_log, holiday):
    
    date = attendance_log.date
    if attendance_log.shift.shift_end_day=='next_day':
        date = attendance_log.date+ datetime.timedelta(days=1)
    shift_end_time =  datetime.datetime.combine(date, attendance_log.shift.end_time).replace(tzinfo=utc)

    evening_break_start = datetime.datetime.combine(date, attendance_log.shift.evening_break_start)

    evening_break_end = datetime.datetime.combine(date, attendance_log.shift.evening_break_end)
    if attendance_log.final_out_time is not None:
        temp_time=attendance_log.final_out_time
    else:
        temp_time=attendance_log.out_time
    if attendance_log.employee.over_time == 'Eligible' and shift_end_time < temp_time.replace(tzinfo=utc):
        # print(attendance_log.date,attendance_log.shift.overtime_counting_process == 'minute_wise' and attendance_log.out_time.replace(tzinfo=utc) > shift_end_time)
            
        if attendance_log.shift.overtime_counting_process == 'hour_wise' and temp_time.replace(tzinfo=utc) > shift_end_time:
            if temp_time.replace(tzinfo=utc) <= evening_break_start.replace(tzinfo=utc):
                ot_time = temp_time.replace(tzinfo=utc) - shift_end_time
            elif temp_time.replace(tzinfo=utc) > evening_break_start.replace(tzinfo=utc) and temp_time.replace(tzinfo=utc) <= evening_break_end.replace(tzinfo=utc):
                ot_time = evening_break_start.replace(tzinfo=utc) - shift_end_time.replace(tzinfo=utc)
            elif temp_time.replace(tzinfo=utc) > evening_break_end.replace(tzinfo=utc):
                ot_time = temp_time.replace(tzinfo=utc) - shift_end_time.replace(tzinfo=utc)
                ot_time = ot_time - datetime.timedelta(minutes=attendance_log.shift.evening_break_time_minute)
    
        
            # ot_time = attendance_log.out_time.replace(tzinfo=utc) - shift_end_time
            seconds = ot_time.total_seconds()
            ot_hours = seconds // 3600
            ot_minutes = (seconds % 3600) // 60
            if ot_minutes > attendance_log.shift.overtime_counting_mintue:
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours+1)
            else:
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours)   
        elif attendance_log.shift.overtime_counting_process == 'minute_wise' and temp_time.replace(tzinfo=utc) > shift_end_time:
            if temp_time.replace(tzinfo=utc) <= evening_break_start.replace(tzinfo=utc):
                ot_time = temp_time.replace(tzinfo=utc) - shift_end_time
            elif temp_time.replace(tzinfo=utc) > evening_break_start.replace(tzinfo=utc) and temp_time.replace(tzinfo=utc) <= evening_break_end.replace(tzinfo=utc):
                ot_time = evening_break_start.replace(tzinfo=utc) - shift_end_time.replace(tzinfo=utc)
            elif temp_time.replace(tzinfo=utc) > evening_break_end.replace(tzinfo=utc):
                ot_time = temp_time.replace(tzinfo=utc) - shift_end_time.replace(tzinfo=utc)
                ot_time = ot_time - datetime.timedelta(minutes=attendance_log.shift.evening_break_time_minute)
            seconds = ot_time.total_seconds()
            ot_hours = seconds // 3600
            ot_minutes = (seconds % 3600) // 60
            if ot_minutes <= attendance_log.shift.overtime_counting_mintue:
                # print('con1',ot_minutes)
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours)  
            elif ot_minutes >= attendance_log.shift.overtime_ceiling_mintue:
                # print('con2',ot_minutes)
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours+1)
            elif ot_minutes >= attendance_log.shift.overtime_counting_mintue and ot_minutes <= attendance_log.shift.overtime_ceiling_mintue:
                # print('con3',ot_minutes)
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours,minutes=ot_minutes)
            else:
                # print('con4',ot_minutes)
                calculated_out_time = shift_end_time + datetime.timedelta(hours=ot_hours)  
    else:       
            calculated_out_time = temp_time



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
    shift_start_time  =  datetime.datetime.combine(date, attendance_log.shift.start_time).replace(tzinfo=utc)

    if holiday:
        date = attendance_log.date
        if shift_name.shift_start_day=='next_day':     
            date = date+ datetime.timedelta(days=1)
        shift_start_time = datetime.datetime(date.year, date.month, date.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
        cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
        over_second = 0
        if shift_start_time > cin and cout!=cin:
            # print('sdfdefd')
            over_time = cout - shift_start_time
            over_second = datetime.timedelta.total_seconds(over_time)
            # print(cout,cin)
            if cout - cin <= datetime.timedelta(minutes=5):
                over_second = 0
            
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

        if shift_start_time.time() == shift_end_time.time():
            over_time = cout - shift_end_time
            over_second = datetime.timedelta.total_seconds(over_time)  
            # print('over_second ',over_second )
            #over_second -=  (attendance_log.shift.lunch_time_minute*60)
            if cout > lunch_end and cin < lunch_start:
                over_second -=  (attendance_log.shift.lunch_time_minute*60)
                # print('over_second ',over_second )
            # if  cout > evening_break_end and cin < evening_break_start:
        #     over_second -=  (attendance_log.shift.evening_break_time_minute*60)
        if attendance_log.shift.attendance_mode == 'double_punch':
            # print(attendance_log.date)
            return over_second
        else:
            return 0

    elif shift_start_time.time() == shift_end_time.time():
        over_time = cout - shift_end_time
        over_second = datetime.timedelta.total_seconds(over_time)  
        # print('over_second ',over_second )
        #over_second -=  (attendance_log.shift.lunch_time_minute*60)
        if cout > lunch_end and cin < lunch_start:
            over_second -=  (attendance_log.shift.lunch_time_minute*60)
            # print('over_second ',over_second )
    elif cout > shift_end_time and cout!=cin:
        over_time = cout - shift_end_time
  
        over_second = datetime.timedelta.total_seconds(over_time)  

    over_second= over_second-attendance_log.night_ot_deducat*60
    if attendance_log.shift.attendance_mode == 'double_punch':
        # print(attendance_log.date)
        return over_second
    else:
        return 0
