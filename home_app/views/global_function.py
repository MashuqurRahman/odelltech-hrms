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

def total_absent(year,date,employee):
    year = int(year)
    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id,  date=date,log_deleted=False)
    total_log = len(attendance_logs)
    holidays = holiday_setup_models.Holidays.objects.filter(date=date)
    leaves = leave_models.LeaveAplications.objects.filter(employee__id=employee.id,from_date=date,status='Approved').exclude(leave_type = 'UL').aggregate(Sum('allocated_day'))

    total_absents = 0
    
    for attendance_log in attendance_logs:
        try:
            total_absents += per_day_absent(attendance_log)
            
        except:
            pass
    return total_absents


def total_present(year,date,employee):
    year = int(year)
    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date=date,log_deleted = False)
    total_present = 0
    for attendance_log in attendance_logs:
        try:
            total_present += 1
        except:
            pass
    return total_present  

def per_day_absent(attendance_log):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    half_day_hour = attendance_log.employee.shift_name.half_day

    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    
    try:
        leaves = leave_models.LeaveAplications.objects.get(status='Approved', from_date__gte=attendance_log.date, to_date__lte=attendance_log.date,branch__id=request.user.branch.id)
        if leaves:
            return False
    except:
        pass
  
    perday_working = cout - cin
    half_day_hour = datetime.time(half_day_hour, 0, 0)
    if perday_working >= half_day_hour:
        return 0
    else:
        return 1


def per_day_present(attendance_log):
    
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    print('intime',cin,'outtime',cout)
    half_day_hour = attendance_log.employee.shift_name.half_day
    # print('half_day',half_day_hour)
    start_time = attendance_log.employee.shift_name.start_time
    end_time = attendance_log.employee.shift_name.end_time

    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    # print('cin',cin)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    # print('cout',cout)
    try:
        leaves = leave_models.LeaveAplications.objects.get(status='Approved', from_date__gte=attendance_log.date, to_date__lte=attendance_log.date,branch__id=request.user.branch.id).exclude(leave_type = 'UL')
        print('leaves',leaves)
        if leaves:
            return True
    except:
        pass
    
    try:
        holidays = holiday_setup_models.Holidays.objects.get(date=attendance_log.date,branch__id=request.user.branch.id)
        print('holidays',holidays)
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
    # if perday_working>1:
    #     print('dhv')
    # print(perday_working >= half_day_hour.hour)
    # print( perday_working < half_day_hour.hour)
    if perday_working >= half_day_hour.hour:
        #print('intime',cin,'outtime',cout)
        
        return 1
    
    elif perday_working < half_day_hour.hour:
        # print('intime',cin,'outtime',cout)
        # print('perday',perday_working)
        return 0
    

def single_employee_total_absent(year,month,employee):
    year = int(year)
    month = int(month)
    today = date.today()
    # print(today)
    date_range=date.today().strftime('%d')
    date_range=int(date_range)
    #print(date_range)
    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,date__lte=today,log_deleted=False).order_by('date')
    total_log = len(attendance_logs)
    print('total_log',total_log)
    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month,branch__id=employee.branch.id,date__gte=datetime.date.today().replace(day=1),date__lte=datetime.date.today())
    holiday_day_list=[]
    for item in holidays:
        day=item.date.strftime("%d")
        i=int(day)
        holiday_day_list.append(i)
    # print('holidays',holiday_day_list)

    leaves = leave_models.LeaveAplications.objects.filter(employee__id=employee.id,branch__id=employee.branch.id,to_date__gte=datetime.date.today().replace(day=1),from_date__lte=datetime.date.today(),status='Approved').exclude(leave_type = 'UL').aggregate(Sum('allocated_day'))
    all_leave=leaves['allocated_day__sum']
    # print('all_leave',all_leave)
    all_leave_list=leave_models.LeaveAplications.objects.filter(status='Approved',to_date__gte=datetime.date.today().replace(day=1),from_date__lte=datetime.date.today(),employee__id=employee.id)
    leave_list_employee=[]
    for item in all_leave_list:
        day1=item.from_date.strftime("%d")
        j=int(day1)
        # leave_list_employee.append(j)
        day=item.to_date.strftime("%d")
        i=int(day)
        while j<=i:
            leave_list_employee.append(j)
            j+=1
    # print(leave_list_employee)
    holiday_day_list=[item for item in holiday_day_list if item not in leave_list_employee]
    # print('a',holiday_day_list)
    if all_leave is None:
        all_leave=0
    total_present = 0
    for attendance_log in attendance_logs:
        # print('date',attendance_log.date)
        try:
            total_present += per_day_present(attendance_log)
            
            
        except:
            pass
    #print('total_present899',total_present)
    # total_days = monthrange(year, month)[date_range]
    # print('total_days',total_days)
    total_holidays = len(holiday_day_list)
    #print('total_holidays',total_holidays)
    return date_range - total_present - total_holidays-all_leave

def single_employee_total_present(year,month,employee):
    year = int(year)
    month = int(month)
    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,log_deleted = False).order_by('date')
    total_present = 0
    for attendance_log in attendance_logs:
        
        try:
            total_present += per_day_present(attendance_log)
        except:
            pass
    return total_present   


def single_employee_per_month_late(employee, year, month):
    total_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id, date__year=year, date__month=month,log_deleted = False)
    shift_name = employee.shift_name
    days = 0
    total_second = 0
    for log in total_logs:
        cin = log.in_time
        shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
        cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    
        try:
            holidays = holiday_setup_models.Holidays.objects.get(date = log.date())
            if holidays:
                if holidays.date == cin.date():
                    return False
        except:
            pass
        try:
            leaves = leave_models.LeaveAplications.objects.get(status='Approved', from_date__gte=log.date, to_date__lte=log.date)
            if leaves:
                return False
        except:
            pass
        if cin >= shift_start_time:
            late_time = cin - shift_start_time

            late_second = datetime.timedelta.total_seconds(late_time)
            total_second += late_second
            days += 1
            
    mm,ss=divmod(total_second, 60)
    hh,mm = divmod(mm, 60)
    hour = hh+mm/100
    late_dict = {
        'hour': hour,
        'days': days,
    }
    return late_dict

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
    

def attendence_status(cin, cout,employee):
    status = ''
    starting_time = ''
    full_day_hour = ''
    
    half_day_hour = ''
    branch=employee.branch.id
    sister_organization=employee.sister_organization.id
    mother_organization=employee.mother_organization.id
    
    starting_time_obj = working_shift_setup_models.WorkingShiftSetup.objects.filter(mother_organization__id=mother_organization,sister_organization__id=sister_organization,branch__id=branch,id=employee.shift_name.id)
    for time in starting_time_obj:
        full_day_hour = time.full_day
        half_day_hour = time.half_day
        # print('full_day_hour',half_day_hour)
        # print('half_day_hour',half_day_hour)
        hour = time.start_time.hour            
        minute = time.start_time.minute            
        second = time.start_time.second
        starting_time = datetime.timedelta(hours=hour, minutes=minute, seconds=second)
        # print(starting_time)

    cin_hour = cin.hour
    cin_minute = cin.minute
    cin_second = cin.second
    cin_time = datetime.timedelta(hours=cin_hour, minutes=cin_minute, seconds=cin_second)
    #print('cin_time',cin_time)

    cout_hour = cout.hour
    #print('cout_hour',cout_hour)
    perday_working = cout_hour - cin_hour
    #print('perday_working',perday_working)
    
    if perday_working >= full_day_hour and starting_time >= cin_time:
        status = 'P'

    elif perday_working >= full_day_hour and cin_time > starting_time:
        status = 'L'

    elif perday_working >= half_day_hour and full_day_hour >= perday_working:
        
        status = 'PP'
    elif perday_working < half_day_hour:
        #print('p',perday_working)
        status ='AA'
    elif perday_working <0:
        print('perday_working',perday_working)
    else:
        status = 'A'
    temp = {
        'status': status,
        'perday': perday_working
    }
    return temp
def checkout_in_time(cout):
    out_hour = cout.hour
    out_minute = cout.minute
    out_second = cout.second
    time = datetime.timedelta(hours=out_hour, minutes=out_minute, seconds=out_second)
    time_str = str(time)

    convert_to_12_hour = datetime.datetime.strptime(time_str, "%H:%M:%S")
    checkout_time = convert_to_12_hour.strftime("%I:%M %p")
    return checkout_time

def checkin_in_time(cin):
    hour = cin.hour
    minute = cin.minute
    second = cin.second
    time = datetime.timedelta(hours=hour, minutes=minute, seconds=second)
    time_str = str(time)

    convert_to_12_hour = datetime.datetime.strptime(time_str, "%H:%M:%S")
    checkin_time = convert_to_12_hour.strftime("%I:%M %p")
    return checkin_time

def working_hours(cin, cout):
    return str(cout - cin)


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