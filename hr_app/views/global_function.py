
from math import ceil, floor
from hr_app.models import leave_models
from django.db.models import Sum
from calendar import monthrange
import datetime
from hr_app.models import holiday_setup_models, leave_models,employee_models,movement_models
from attendance_app.models import attendance_log_models
from datetime import datetime,timedelta
from datetime import date
from payroll_app.models import benefites_models,over_time_models

def day_of_status_leftee_sheet(attendance_log):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    
    half_day_hour = attendance_log.employee.shift_name.half_day
    full_day_hour = attendance_log.employee.shift_name.full_day
    starting_time = attendance_log.employee.shift_name.start_time
    shift_start_time = datetime(cin.year, cin.month, cin.day, starting_time.hour, starting_time.minute, starting_time.second)
    shift_end_time = attendance_log.employee.shift_name.end_time
    
    shift_end_time = datetime(cin.year, cin.month, cin.day, shift_end_time.hour, shift_end_time.minute, shift_end_time.second)
    
    cin = datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    
    if shift_start_time >= cin and cout >= shift_end_time:
        perday_working = shift_end_time - shift_start_time
    elif cin >= shift_start_time and shift_end_time >= cout:
        perday_working = cout - cin
    elif shift_start_time >= cin and shift_end_time >= cout:
        perday_working = cout - shift_start_time 
        if cout < shift_start_time:
            return 'A'
        
    elif cin >= shift_start_time and cout >= shift_end_time:
        perday_working = shift_end_time - cin
        
    if perday_working.seconds//3600 >= full_day_hour and shift_start_time >= cin and cout!=cin:
        return 'P'

    elif perday_working.seconds//3600 >= full_day_hour and cin > shift_start_time and cout!=cin:
        return 'L'

    elif perday_working.seconds//3600 >= half_day_hour and full_day_hour >= perday_working.seconds//3600 and cout!=cin:
        return 'PP'
    else:
        return 'A'
def day_of_status_with_leave_leftee_sheet(attendance_log):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    
    half_day_hour = attendance_log.employee.shift_name.half_day
    full_day_hour = attendance_log.employee.shift_name.full_day
    starting_time = attendance_log.employee.shift_name.start_time
    shift_start_time = datetime(cin.year, cin.month, cin.day, starting_time.hour, starting_time.minute, starting_time.second)
    shift_end_time = attendance_log.employee.shift_name.end_time
    
    shift_end_time = datetime(cin.year, cin.month, cin.day, shift_end_time.hour, shift_end_time.minute, shift_end_time.second)
    
    cin = datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    
    if shift_start_time >= cin and cout >= shift_end_time:
        perday_working = shift_end_time - shift_start_time
    elif cin >= shift_start_time and shift_end_time >= cout:
        perday_working = cout - cin
    elif shift_start_time >= cin and shift_end_time >= cout:
        perday_working = cout - shift_start_time 
        if cout < shift_start_time:
            return 'A'
        
    elif cin >= shift_start_time and cout >= shift_end_time:
        perday_working = shift_end_time - cin
        
    if perday_working.seconds//3600 >= full_day_hour and shift_start_time >= cin and cout!=cin:
        return 'P'

    elif perday_working.seconds//3600 >= full_day_hour and cin > shift_start_time and cout!=cin:
        return 'L'

    elif perday_working.seconds//3600 >= half_day_hour and full_day_hour >= perday_working.seconds//3600 and cout!=cin:
        return 'PP'
    else:
        return 'A'
    
    


def earn_leave(from_date,employee):
    employee=employee_models.Employees.objects.get(id=employee.id)
    joining_date=employee.joining_date
    in_total_present=total_present_el(employee,from_date,joining_date)
    total_earn_leave=in_total_present/18
    day=(from_date-joining_date).days
    if day>364:
        return total_earn_leave
    else:
        return 0
from report_app.views import global_function as report_global_function
def total_present_el(employee,form_date,joining_date):
    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id,date__gte=joining_date, date__lte = form_date,log_deleted=False)
    total_present = 0
    for attendance_log in attendance_logs:
        status=report_global_function.day_of_status(attendance_log)
        if status == "P" or  status == "PP":
            total_present+=1
    return total_present  
def total_day_of_month(year, month):
    year = int(year)
    month = int(month)
    num_days = monthrange(year, month)[1]
    month_name = datetime.date(year, month, 1).strftime('%B')
    return num_days
def leftee_report_total_day_of_month(year, month):
    year = int(year)
    month = int(month)
    currentMonth = datetime.now().month
    if month==currentMonth:
        num_days = datetime.now().day
    else:
        num_days = monthrange(year, month)[1]
    return num_days

def leftee_report_total_weekend_of_month(year, month, branch):
    month = int(month)
    current_date = date.today()
    currentMonth = datetime.now().month
    first_day_of_the_month = date.today().replace(day=1)
    if currentMonth==month:
        weekend_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year,date__lt=current_date, date__month=month,branch__id=branch,description__icontains='weekly-holiday',date__gte=first_day_of_the_month)
    else:
        weekend_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, description__icontains='weekly-holiday',branch__id=branch)
    return len(weekend_holidays)

def leftee_report_total_general_holiday_of_month(year, month, branch):
    month = int(month)
    current_date = datetime.today()
    currentMonth = datetime.now().month
    first_day_of_the_month = date.today().replace(day=1)
    if month==currentMonth:
        total_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year,date__lte=current_date, date__month=month,branch__id=branch,date__gte=first_day_of_the_month)
    else:
        total_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month,branch__id=branch) 
    weekend_holidays = leftee_report_total_weekend_of_month(year, month, branch)
    
    total_general_holidays = len(total_holidays) - weekend_holidays
    return total_general_holidays

def leftee_report_total_working_days(year, month, branch):
    total_holidays = leftee_report_total_general_holiday_of_month(year, month, branch) + leftee_report_total_weekend_of_month(year, month, branch)
    # print('total_holidays',total_holidays)
    total_working_days = leftee_report_total_day_of_month(year, month) - total_holidays
    return total_working_days

def total_weekend_of_month(year, month):
    weekend_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, description__icontains='weekly-holiday')
    return len(weekend_holidays)

def total_general_holiday_of_month(year, month):
    total_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month)
    weekend_holidays = total_weekend_of_month(year, month)
    
    total_general_holidays = len(total_holidays) - weekend_holidays
    return total_general_holidays

def total_working_days(year, month):
    total_holidays = total_general_holiday_of_month(year, month) + total_weekend_of_month(year, month)
    total_working_days = total_day_of_month(year, month) - total_holidays
    return total_working_days









def per_day_present(attendance_log):
    # print('dgvchjgfhjvfe',attendance_log)
    cin = attendance_log.in_time
    # print('cin',cin)
    cout = attendance_log.out_time
    half_day_hour = attendance_log.employee.shift_name.half_day
    # print('half_day',half_day_hour)
    start_time = attendance_log.employee.shift_name.start_time
    # print('start_time',attendance_log.employee.shift_name.start_time)
    end_time = attendance_log.employee.shift_name.end_time
    # print('end',end_time)
    cin = datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    # print('cin',cin.time())
    cout = datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    # print('cout',cout)

    leaves = leave_models.LeaveAplications.objects.get(status='Approved', from_date__gte=attendance_log.date, to_date__lte=attendance_log.date).exclude(leave_type = 'UL')
    if leaves:
        return True


    try:
        holidays = holiday_setup_models.Holidays.objects.get(date=attendance_log.date,branch__id=attendance_log.employee.branch.id)
        if holidays:
            return 0
    except:
        pass
    
    half_day_hour = datetime(half_day_hour, 0, 0)
    # print('half_day_hour',half_day_hour)
    if cin.time() <= start_time:
        cin_time = start_time
    else:
        cin_time = cin.time()
    # print('in',cin_time.hour)
    if cout.time() >= end_time:
        cout_time = end_time
    else:
        cout_time = cout.time()
    # print('out',cout_time.hour)
    #perday_working = (cout_time.hour+cout_time.minute/100) - (cin_time.hour+cin_time.minute/100)
    perday_working = (cout_time.hour)-(cin_time.hour)
    # print('perday',perday_working)
    if perday_working >= half_day_hour.hour:
        
        
        return 1
    elif perday_working < half_day_hour.hour:
        
        # print('perday',perday_working)
        return 0

def leftee_report_per_day_present(attendance_log):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    
    half_day_hour = attendance_log.employee.shift_name.half_day
    start_time = attendance_log.employee.shift_name.start_time
    end_time = attendance_log.employee.shift_name.end_time

    cin = datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    
    try:
        leaves = leave_models.LeaveAplications.objects.get(status='Approved', from_date__gte=attendance_log.date, to_date__lte=attendance_log.date).exclude(leave_type = 'UL')
        if leaves:
            return True
    except:
        pass
    
    try:
        holidays = holiday_setup_models.Holidays.objects.get(date=attendance_log.date)
        if holidays:
            return 0
    except:
        pass
    # print(half_day_hour)
    # half_day_hour = datetime.time(half_day_hour, 0, 0)
    
    if cin.time() <= start_time:
        cin_time = start_time
    else:
        cin_time = cin.time()
    if cout.time() >= end_time:
        cout_time = end_time
    else:
        cout_time = cout.time()
    perday_working = (cout_time.hour+cout_time.minute/100) - (cin_time.hour+cin_time.minute/100)
    # print(type(perday_working))
    if int(perday_working) >= half_day_hour:
        return 1
    else:
        return 0

def leftee_report_total_present(year,month,employee):
    year = int(year)
    month=int(month)
    
    if int(employee.joining_date.month) != int(datetime.now().month):
        first_day_of_the_month = date.today().replace(day=1)
    else:
        first_day_of_the_month = employee.joining_date

    print("Employee {} First Day {} ".format(employee, first_day_of_the_month))
    
    current_date = datetime.today()
    month = int(month)
    currentMonth = datetime.now().month
    if month==currentMonth:
        total_days = datetime.now().day
    else:
        total_days = monthrange(year, month)[1]
    date_of_month = []
    starting_date = int(first_day_of_the_month.day)
    print("starting_date",starting_date)
    for i in range(starting_date, total_days+1):
        input = f'{year}-{month}-{i}'
        format = '%Y-%m-%d'
        datetimea = datetime.strptime(input, format)
        date_of_month.append(datetimea.date())
    
    print("Employee {} Days {} ".format(employee, date_of_month))

    
    if month==currentMonth:
        attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__lte =current_date,date__gte= first_day_of_the_month,log_deleted = False)
    else:
        attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year =year,date__month=month,log_deleted = False)
    
    if attendance_logs:
        count = 0
        for attendance_log in attendance_logs:
        
            # print(attendance_log.employee)
            # print(attendance_log.in_time)
            # print(attendance_log.out_time)
            present=day_of_status_leftee_sheet(attendance_log)
            # print('present',present)
            if present !='A':
                count+=1
        # print('total present',count)

        return count



def total_present(year,month,employee):
    year = int(year)
    month = int(month)
    # print('year', year, 'month', month)
    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,log_deleted = False)
    total_present = 0
    for attendance_log in attendance_logs:
        try:
            total_present += per_day_present(attendance_log)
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
        leaves = leave_models.LeaveAplications.objects.get(status='Approved', from_date__gte=attendance_log.date, to_date__lte=attendance_log.date).exclude(leave_type = 'UL').aggregate(Sum('allocated_day'))
        if leaves:
            return False
    except:
        pass
    
    try:
        holidays = holiday_setup_models.Holidays.objects.filter(date=attendance_log.date)
        if holidays:
            return False
    except:
        pass
  
    perday_working = cout - cin
    half_day_hour = datetime.time(half_day_hour, 0, 0)
    if perday_working >= half_day_hour:
        return 0
    else:
        return 1
    
    
def continue_absent(year,month,employee):
    year = int(year)
    month = int(month)
    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,log_deleted =False)

    total_present = 0
    
    for attendance_log in attendance_logs:
        try:
            total_present += per_day_present(attendance_log)
        except:
            pass

    return 





def continue_present(year,month,employee,number_of_days):
    print("function employeee", employee)
    year = int(year)
    
    if int(employee.joining_date.month) == int(month) and int(employee.joining_date.year) == int(year):
        first_day_of_the_month = employee.joining_date 

    else:
        first_day_of_the_month = date.today().replace(day=1)

    # first_day_of_the_month = date.today().replace(day=1)
    current_date = datetime.today()
    month = int(month)
    currentMonth = datetime.now().month
    if month==currentMonth:
        total_days = datetime.now().day
    else:
        total_days = monthrange(year, month)[1]
    date_of_month = []
    starting_date = int(first_day_of_the_month.day)
    print("first_day_of_the_month",first_day_of_the_month)
    for i in range(starting_date, total_days+1):
        input = f'{year}-{month}-{i}'
        format = '%Y-%m-%d'
        datetimea = datetime.strptime(input, format)
        date_of_month.append(datetimea.date())
    count = 0
    print("date_of_month",date_of_month)
    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__lte =current_date,date__gte= first_day_of_the_month, log_deleted=False)
    # print("AKRAM ATTENDANCE LOG LEN", len(attendance_logs))
    for day in date_of_month:
        if attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date= day, log_deleted=False).exists():
            log = attendance_log_models.AttendanceLogs.objects.get(employee__id = employee.id, date= day, log_deleted=False)
            present = day_of_status_leftee_sheet(log)
            if present =='A':
                count += 1
                
            else:
                count = 0
        else:
            count+=1
            print("Count",count)
    print(count)
    if number_of_days <= count:
        return employee
    else:
        return None
    

    # print("Employee {} Count {}".format(employee,count))

    # if attendance_logs:
    #     for attendance_log in attendance_logs:
    #         # print("EMPLOYEE {} LOG {} Count {}".format(employee,attendance_log,count))
    #         # present=leftee_report_per_day_present(attendance_log)
    #         present = day_of_status_leftee_sheet(attendance_log)
    #         # print("LOG Date {} Status {}".format(attendance_log.date, present))
    #         if present !='A':
    #             count=0
    #             # continue #changed for leftee sheet
    #         else:
    #             count+=1
    #     # print("Number of Days ",number_of_days)
    #     # print("Employee {} Count {}".format(employee,count))
    #     # print("Status {} Log {}".format(present, attendance_log))
    #     if number_of_days <= count:
    #         return employee
    # else:
    #     return employee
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


# def continue_ten_days_absent(employee, number_of_days=10):
#     today = date.today()
#     date_range = [today - timedelta(days=i) for i in range(number_of_days+1)]
#     date_range.reverse()  

#     # If employee joined later than the oldest date in the range, adjust start date
#     join_date = employee.joining_date
#     if join_date > date_range[0]:
#         date_range = [d for d in date_range if d >= join_date]
#     print('date_range',date_range)
#     # Fetch attendance logs for these dates
#     logs = attendance_log_models.AttendanceLogs.objects.filter(
#         employee=employee,
#         date__in=date_range,
#         log_deleted=False
#     )
#     log_map = {log.date: log for log in logs}

#     absent_count = 0
#     for day in date_range:
#         log = log_map.get(day)
#         if log:
#             status = day_of_status_with_leave_leftee_sheet(log)
#             if status == 'A':
#                 absent_count += 1
#             else:
#                 # Found presence, reset count
#                 absent_count = 0
#         else:
#             # No log counts as absent
#             absent_count += 1
#     if absent_count >= number_of_days:
#         print(f"Employee {employee} is continuously absent for {absent_count} days ending on {day}.")
#         return employee

#     return None

def continue_ten_days_absent(employee, number_of_days=11):
    today = date.today()
    
    if today - timedelta(days=number_of_days) >= employee.joining_date:
        date_range = [today - timedelta(days=i) for i in range(number_of_days + 1)]
        date_range.reverse()
        print('date_range',date_range[0])
        holidays = holiday_setup_models.Holidays.objects.filter(
            branch=employee.branch,
            date__in=date_range
        ).values_list('date', flat=True)
        holiday_dates = len(holidays)
        if len(date_range) == holiday_dates:
            return None
        # Fetch attendance logs
        logs = attendance_log_models.AttendanceLogs.objects.filter(
            employee=employee,
            date__in=date_range,
            log_deleted=False
        )
        log_map = {log.date: log for log in logs}
    
        # Fetch leave applications overlapping date range
        leave_qs = leave_models.LeaveAplications.objects.filter(
            employee=employee,
            status__in=['Approved'],
            from_date__lte=date_range[-1],  # to_date must be within or after the range
            to_date__gte=date_range[0]      # from_date must be within or before the range
        )
    
        # Create a set of all leave-covered dates
        leave_dates = set()
        for leave in leave_qs:
            leave_dates.update([
                leave.from_date + timedelta(days=i)
                for i in range((leave.to_date - leave.from_date).days + 1)
            ])
    
        absent_count = 0
        for day in date_range:
            if day in leave_dates:
                # On leave — not considered absent
                absent_count = 0
                continue
    
            log = log_map.get(day)
            if log:
                status = day_of_status_with_leave_leftee_sheet(log)
                if status == 'A':
                    absent_count += 1
                else:
                    absent_count = 0
            else:
                absent_count += 1
    
            if absent_count >= number_of_days:
                return employee
    else:
        return None

    