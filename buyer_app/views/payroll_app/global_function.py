from numpy import sort
from attendance_app.models import attendance_log_models
from payroll_app.models import benefites_models
import datetime 
from datetime import datetime
from django.db.models import Sum
from calendar import monthrange
import datetime
import math
import pandas as pd
from hr_app.models import holiday_setup_models, leave_models,employee_models,movement_models


def day_of_status(attendance_log):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    
    half_day_hour = attendance_log.employee.shift_name.half_day
    full_day_hour = attendance_log.employee.shift_name.full_day
    starting_time = attendance_log.employee.shift_name.start_time
    shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, starting_time.hour, starting_time.minute, starting_time.second)
    shift_end_time = attendance_log.employee.shift_name.end_time
    
    shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_end_time.hour, shift_end_time.minute, shift_end_time.second)
    
    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    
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

def salary_leave_calculation(employee,month,year):

   CL=leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=month,from_date__year=year, leave_type='CL',status='Approved').aggregate(Sum('allocated_day'))
   CL=CL['allocated_day__sum']
   SL=leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=month,from_date__year=year, leave_type='SL',status='Approved').aggregate(Sum('allocated_day'))
   SL=SL['allocated_day__sum']
   ML=leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=month,from_date__year=year, leave_type='ML',status='Approved').aggregate(Sum('allocated_day'))
   ML=ML['allocated_day__sum']
   EL=leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=month,from_date__year=year, leave_type='EL',status='Approved').aggregate(Sum('allocated_day'))
   EL=EL['allocated_day__sum']
   OL=leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=month,from_date__year=year, leave_type='OL',status='Approved').aggregate(Sum('allocated_day'))
   OL=OL['allocated_day__sum']
   UL=leave_models.LeaveAplications.objects.filter(employee=employee,from_date__month=month,from_date__year=year, leave_type='UL',status='Approved').aggregate(Sum('allocated_day'))
   UL=UL['allocated_day__sum']
   if CL is None:
       CL = 0
   if SL is None:
       SL = 0
   if ML is None:
       ML = 0
   if EL is None:
       EL = 0
   if OL is None:
       OL = 0
   if UL is None:
       UL = 0   
   leave_dict={
       'CL':CL,
       'ML':ML,
       'SL':SL,
       'EL':EL,
       'OL':OL,
       'UL':UL,
   }
   return leave_dict
   
# def elegible_test(employee,benefit,month=4,year=2022):
#     joining_date=employee.joining_date
#     ##print('employee',joining_date)
#     last_day=calendar.monthrange(year, month)[1]
#     my_date = datetime.date(2022, 4, 3)
#     ##print(my_date)
#     # last_date=date(year,month,last_day)
#     # ##print('last',last_date)
#     day_defference=(last_date-joining_date).days
   
    # elegible_days=benefit.benefit_type.eligible_days
    # ##print(day_defference)
    # ##print(elegible_days)
    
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


def total_day_of_month(year, month):
    year = int(year)
    month = int(month)
    num_days = monthrange(year, month)[1]
    return num_days

def total_holiday_of_month_list(year, month, branch):
    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = branch.id)
    return holidays

def total_weekend_of_month(year, month, branch):
    weekend_holidays = holiday_setup_models.Holidays.objects.filter(branch__id = branch.id, date__year=year, date__month=month, description__icontains='weekly-holiday')
    return weekend_holidays

def total_general_holiday_of_month(year, month, branch):
    total_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = branch.id)
    weekend_holidays = total_weekend_of_month(year, month, branch)
    
    total_general_holidays = len(total_holidays) - weekend_holidays
    return total_general_holidays

def total_working_days(year, month, branch):
    total_holidays = total_general_holiday_of_month(year, month, branch) + total_weekend_of_month(year, month, branch)
    total_working_days = total_day_of_month(year, month) - total_holidays
    return total_working_days



# def per_month_over_time(attendance_logs, total_holidays_date):

#     total_seconds = 0

#     for attendance_log in attendance_logs:
#         shift_name = attendance_log.employee.shift_name
#         cin = attendance_log.in_time
#         cout = attendance_log.out_time

#         shift_end_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
#         cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
#         try:

#             if attendance_log.date in total_holidays_date:
#                 total_second += 0
#                 shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
#                 cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
#                 if shift_start_time > cin:
#                     over_time = cout - shift_start_time
#                     over_second = datetime.timedelta.total_seconds(over_time)
#                     total_seconds += over_second
#                     continue
#                 else:
#                     over_time = cout - cin
#                     over_second = datetime.timedelta.total_seconds(over_time)
#                     total_seconds += over_second
#                     continue
#         except:
#             pass
#         if cout > shift_end_time :
#             over_time = cout - shift_end_time
#             over_second = datetime.timedelta.total_seconds(over_time)  
#             total_seconds += over_second
#     mm,ss=divmod(total_seconds, 60)
#     hh,mm = divmod(mm, 60)
#     hour = hh+mm/100

#     return hour





def per_month_over_time(attendance_logs, holidays_date):
    
    total_seconds = 0
    
    for attendance_log in attendance_logs:
        shift_name = attendance_log.employee.shift_name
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
            
    mm,ss=divmod(total_seconds, 60)
    hh,mm = divmod(mm, 60)
    hour = hh+mm/100

    return hour

    # return total_seconds

    
    

def over_time_calculation(hour, basic, gross, gross_without_benefit, over_time_calculation):
    # over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True)
    if over_time_calculation.which_amount == 'basic':
        over_time_rate = (basic / (over_time_calculation.working_days * over_time_calculation.working_hours)) * over_time_calculation.multification_time
        overtime_payable = over_time_rate * math.floor(hour)
        
    elif over_time_calculation.which_amount == 'gross':
        over_time_rate = (gross / (over_time_calculation.working_days * over_time_calculation.working_hours)) * over_time_calculation.multification_time

        overtime_payable = over_time_rate * math.floor(hour)
        
    elif over_time_calculation.which_amount == 'gross_without_benefit':
        over_time_rate = (gross_without_benefit / (over_time_calculation.working_days * over_time_calculation.working_hours)) * over_time_calculation.multification_time
        overtime_payable = over_time_rate * math.floor(hour)
        
    else:
        overtime_payable = 1
        over_time_rate = 0

    over_time_rate_payable_dict = {
        'overtime_payable': overtime_payable,
        'over_time_rate': over_time_rate
    }
    return over_time_rate_payable_dict
    


    
def late_time_penalty_calculation(late_time, mercy_time, on_which_penalty, deduction_process, basic, gross, gross_without_benefit, shift_name, per_month_late_days, mercy_days):
    shift_working_hour = shift_name.full_day
    
    deducted_amount = 0
    if mercy_time >= late_time and deduction_process == 'hour_wise':
        return deducted_amount
    elif mercy_time < late_time and deduction_process == 'hour_wise':    
        if on_which_penalty == 'basic':
            per_min_deduction = (basic)/(shift_working_hour * 30 * 60)
            deducted_amount = per_min_deduction * late_time
            return deducted_amount
        elif on_which_penalty == 'gross':
            per_min_deduction = (gross)/(shift_working_hour * 30 * 60)
            deducted_amount = per_min_deduction * late_time
            return deducted_amount
        elif on_which_penalty == 'gross_without_benefit':
            per_min_deduction = (gross_without_benefit)/(shift_working_hour * 30 * 60)
            deducted_amount = per_min_deduction * late_time
            return deducted_amount
    elif deduction_process == 'day_wise':
        if mercy_days == 0:
            mercy_days = 1  
        if mercy_days <= per_month_late_days: 
            late_days = round(per_month_late_days/mercy_days)
            if on_which_penalty == 'basic':
                per_day_deduction = (basic)/30
                deducted_amount = per_day_deduction * late_days
                return deducted_amount
            elif on_which_penalty == 'gross':
                per_day_deduction = (gross)/30
                deducted_amount = per_day_deduction * late_days
                return deducted_amount
            elif on_which_penalty == 'gross_without_benefit':
                per_day_deduction = (gross_without_benefit)/30
                deducted_amount = per_day_deduction * late_days
                return deducted_amount
        else:
            deducted_amount = 0
            return deducted_amount
        

def per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list):
    
    days = 0
    total_second = 0
    for log in attendance_logs:
        shift_name = log.employee.shift_name
        cout = log.out_time
        shift_end_time = datetime.datetime(cout.year, cout.month, cout.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
        cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    
        try:
            if log.date in total_holidays_date:
                # return False
                total_second += before_second
                days += 1
        except:
            pass
        try:
            if log.date in leaves_of_month_date_list:
                # return False
                total_second += before_second
                days += 1
        except:
            pass
        if cout <= shift_end_time:
            before_time = shift_end_time - cout

            before_second = datetime.timedelta.total_seconds(before_time)
            total_second += before_second
            days += 1
            
    mm,ss=divmod(total_second, 60)
    hh,mm = divmod(mm, 60)
    hour = hh+mm/100
    before_dict = {
        'hour': hour,
        'days': days,
    }
    return before_dict

def before_out_time_penalty_calculation(before_time, mercy_time, on_which_penalty, deduction_process, basic, gross, gross_without_benefit, shift_name, per_month_before_days, mercy_days):
    shift_working_hour = shift_name.full_day
    
    deducted_amount = 0
    if mercy_time >= before_time and deduction_process == 'hour_wise':
        return deducted_amount
    elif mercy_time < before_time and deduction_process == 'hour_wise':    
        if on_which_penalty == 'basic':
            per_min_deduction = (basic)/(shift_working_hour * 30 * 60)
            deducted_amount = per_min_deduction * before_time
            return deducted_amount
        elif on_which_penalty == 'gross':
            per_min_deduction = (gross)/(shift_working_hour * 30 * 60)
            deducted_amount = per_min_deduction * before_time
            return deducted_amount
        elif on_which_penalty == 'gross_without_benefit':
            per_min_deduction = (gross_without_benefit)/(shift_working_hour * 30 * 60)
            deducted_amount = per_min_deduction * before_time
            return deducted_amount
    elif deduction_process == 'day_wise':
        if mercy_days == 0:
            mercy_days = 1  
        if mercy_days <= per_month_before_days: 
            late_days = round(per_month_before_days/mercy_days)
            if on_which_penalty == 'basic':
                per_day_deduction = (basic)/30
                deducted_amount = per_day_deduction * late_days
                return deducted_amount
            elif on_which_penalty == 'gross':
                per_day_deduction = (gross)/30
                deducted_amount = per_day_deduction * late_days
                return deducted_amount
            elif on_which_penalty == 'gross_without_benefit':
                per_day_deduction = (gross_without_benefit)/30
                deducted_amount = per_day_deduction * late_days
                return deducted_amount
        else:
            deducted_amount = 0
            return deducted_amount
             

def absent_penalty_calculation(num_days_of_month, absent_days, on_which_penalty, gross, gross_without_benefit, basic):
    total_days = num_days_of_month
    if on_which_penalty == 'basic':
        if absent_days == total_days:
            deducted_amount = basic
        else:
            deducted_amount = (basic / 30) * absent_days
    elif on_which_penalty == 'gross':
        if absent_days == total_days:
            deducted_amount = gross
        else:
            deducted_amount = (gross / 30) * absent_days
    elif on_which_penalty == 'gross_without_benefit':
        if absent_days == total_days:
            deducted_amount = gross_without_benefit
        else:
            deducted_amount = (gross_without_benefit / 30) * absent_days
    return deducted_amount


def holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch):
    count = 0
    try:
        holiday = total_holidays_date[0]
        holiday_month = holiday.month
        holiday_year = holiday.year
        first_date_of_month = datetime.date(holiday_year, holiday_month, 1)

        pre_month_holiday_list = []
        last_date_pre_month =  first_date_of_month - datetime.timedelta(days=1)
        pre_month_holiday_query = holiday_setup_models.Holidays.objects.filter(date__year=holiday_year, date__month=holiday_month-1, branch__id= branch.id)
        for day in pre_month_holiday_query:
            pre_month_holiday_list.append(day.date)

        while last_date_pre_month in pre_month_holiday_list:
            total_holidays_date.append(last_date_pre_month)
            last_date_pre_month = last_date_pre_month - datetime.timedelta(days=1)
        for holiday_date in total_holidays_date:
            current_date = holiday_date
            
            pre_date = holiday_date - datetime.timedelta(days=1)
            next_date = holiday_date + datetime.timedelta(days=1)
            while next_date in total_holidays_date:
                next_date = next_date + datetime.timedelta(days=1)
            try:
                pre_attendance_log = attendance_log_models.AttendanceLogs.objects.get(employee__id = employee.id, date=pre_date,log_deleted = False)
                pre_status = per_day_present(pre_attendance_log, leaves_of_month_date_list, total_holidays_date)
            except:
                pre_status = 0
            try:
                if next_date.month > holiday_month:
                    break
                next_attendance_log = attendance_log_models.AttendanceLogs.objects.get(employee__id = employee.id, date=next_date,log_deleted = False)
                next_status = per_day_present(next_attendance_log, leaves_of_month_date_list, total_holidays_date)
                
            except:
                next_status = 0
            if pre_status == 0 and next_status == 0:
                count += 1
        return count
    except:
        return 0



                
def per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list ):    
    days = 0
    total_second = 0
    for log in attendance_logs:
        shift_name = log.employee.shift_name
        cin = log.in_time
        shift_start_time = datetime.datetime(cin.year, cin.month, cin.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
        cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
        try:
            if log.date in total_holidays_date:
                # return False
                # total_second += 0
                # days += 0
                continue
        except:
            pass
        try:
            if log.date in leaves_of_month_date_list:
                # return False
                continue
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
    
def total_absent(num_days_of_month,attendance_logs, total_holiday_of_month, leaves_of_month_date_list, total_holidays_date):
    total_present = 0
    temp_holiday_list = []

    for holiday in total_holidays_date:
            temp_holiday_list.append(holiday.date)
    for log in attendance_logs:
        status = day_of_status(log)
        if status != 'A' and str(log.date) not in leaves_of_month_date_list and log.date not in temp_holiday_list:
            total_present+=1
            
    temp_holiday_list = []
    if num_days_of_month - (total_present+len(leaves_of_month_date_list)+ len(total_holidays_date))<0:
        print(attendance_logs[0].employee)
        print("leaves_of_month_date_list",leaves_of_month_date_list)
    
     
    return num_days_of_month - (total_present+len(leaves_of_month_date_list)+ len(total_holidays_date)) 
    


def total_unpaid(year,month,employee):
    leaves = leave_models.LeaveAplications.objects.filter(employee__id=employee.id,from_date__month=month,status='UL').aggregate(Sum('allocated_day'))
    return len(leaves)



# def per_day_absent(attendance_log):
#     cin = attendance_log.in_time
#     cout = attendance_log.out_time
#     half_day_hour = attendance_log.employee.shift_name.half_day

#     cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
#     cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
    
#     try:
#         leaves = leave_models.LeaveAplications.objects.get(status='Approved', from_date__gt=attendance_log.date, to_date__lt=attendance_log.date)
#         if leaves:
#             return False
#     except:
#         pass
  
#     perday_working = cout - cin
#     half_day_hour = datetime.time(half_day_hour, 0, 0)
#     if perday_working >= half_day_hour:
#         return 0
#     else:
#         return 1




def new_total_present(employee,attendance_logs, leaves_of_month_date_list, total_holidays_date):
    total_present = 0
    temp_holiday_list = []

    for holiday in total_holidays_date:
            temp_holiday_list.append(holiday)


    total_present = 0
    for log in attendance_logs:
        status = day_of_status(log)
        
        if status != 'A' and str(log.date) not in leaves_of_month_date_list and log.date not in total_holidays_date:
            total_present+=1
        

    
    
    return total_present+len(leaves_of_month_date_list)+len(total_holidays_date)


def total_present(attendance_logs, leaves_of_month_date_list, total_holidays_date):
    total_present = 0

    total_present = 0
    for log in attendance_logs:
        status = day_of_status(log)
        
        if status != 'A' :
            total_present+=1
    # ##print("leaves_of_month_date_list",leaves_of_month_date_list,"total_holidays_date",total_holidays_date)
    ##print("Total Phy present ", total_present)

    # for attendance_log in attendance_logs:
    #     try:
    #         total_present += per_day_present(attendance_log, leaves_of_month_date_list, total_holidays_date)
    #     except:
    #         pass
    return total_present+len(leaves_of_month_date_list)+len(total_holidays_date)  


def per_day_present(attendance_log, leaves_of_month_date_list, total_holidays_date):
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    half_day_hour = attendance_log.employee.shift_name.half_day
    start_time = attendance_log.employee.shift_name.start_time
    end_time = attendance_log.employee.shift_name.end_time

    cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
    cout = datetime.datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)

    # try:
    # ##print(type(attendance_log.date), type(total_holidays_date[0]))
    if attendance_log.date in total_holidays_date:
      
        return 0
    # except:
    #     pass
    # try:
    # ##print(type(attendance_log.date), type(leaves_of_month_date_list[0]))
    if attendance_log.date.strftime("%Y-%m-%d") in leaves_of_month_date_list:
        return 0
    # except:
    #     pass
    
    half_day_hour = datetime.time(half_day_hour, 0, 0)
    
    if cin.time() <= start_time:
        cin_time = start_time
    else:
        cin_time = cin.time()
    if cout.time() >= end_time:
        cout_time = end_time
    else:
        cout_time = cout.time()
    perday_working = (cout_time.hour+cout_time.minute/100) - (cin_time.hour+cin_time.minute/100)
    if perday_working >= half_day_hour.hour:
        return 1
    else:
        return 0
    
    
    
def joining_date_before_absent(year,month, employee):
    year = int(year)
    month = int(month)
    total_days = monthrange(year, month)[1]
    join_date = employee.joining_date.day
    joining_before_days = int(join_date) - 1
    return joining_before_days
    
    
def leftee_employee_total_holiday_of_month_list(year, month, branch, employee,leftee):
    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, date__lt=leftee.leftee_date, branch__id = branch.id,date__gt = employee.joining_date)
    return holidays  

def leftee_employee_total_weekend_of_month(year, month, branch, employee,leftee,leaves_of_month_date_list):
    weekend_holidays = holiday_setup_models.Holidays.objects.filter(branch__id = branch.id, date__year=year, date__lt=leftee.leftee_date, date__month=month, description__icontains='weekly-holiday',date__gt = employee.joining_date)
    total_holidays_date = []
    for holiday in weekend_holidays:
        if str(holiday.date) not in leaves_of_month_date_list:
            total_holidays_date.append(holiday.date)
    return len(total_holidays_date)



def new_employee_total_holiday_of_month_list(year, month, branch, employee):
    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, date__gt=employee.joining_date, branch__id = branch.id)
    return holidays

def new_employee_total_weekend_of_month(year, month, branch, employee):
    weekend_holidays = holiday_setup_models.Holidays.objects.filter(branch__id = branch.id, date__year=year, date__gt=employee.joining_date, date__month=month, description__icontains='weekly-holiday')
    return weekend_holidays

def new_employee_total_general_holiday_of_month(year, month, employee):
    total_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, date__gt=employee.joining_date)
    weekend_holidays = total_weekend_of_month(year, month)
    
    total_general_holidays = len(total_holidays) - weekend_holidays
    return total_general_holidays

# def new_employee_total_working_days(year, month):
#     total_holidays = total_general_holiday_of_month(year, month) + total_weekend_of_month(year, month)
#     total_working_days = total_day_of_month(year, month) - total_holidays
#     return total_working_days
    

def total_working_days(num_days_of_month,len_of_holiday_month):
    return num_days_of_month - len_of_holiday_month


    
def absent_penalty_new_employee_calculation(year, month, absent_days, gross):
    year = int(year)
    month = int(month)
    total_days = monthrange(year, month)[1]
    if absent_days == total_days:
        deducted_amount = gross
    else:
        deducted_amount = (gross / total_days) * absent_days
    return deducted_amount



def new_employee_absent_penalty_calculation_basic(year, month, absent_days, basic):
    year = int(year)
    month = int(month)
    total_days = monthrange(year, month)[1]
    if absent_days == total_days:
        deducted_amount = basic
    else:
        deducted_amount = (basic / 30) * absent_days

    return deducted_amount




def new_employee_total_absent(employee,attendance_logs, leaves_of_month_date_list, total_holidays_date, num_days_of_month):
    # total_present = 0
    # for log in attendance_logs:
    #     status = day_of_status(log)
    #     if status != 'A':
    #         total_present+=1
    total_holidays = len(total_holidays_date)
    # ##print("total_present",total_present)

    present = new_total_present(employee,attendance_logs, leaves_of_month_date_list, total_holidays_date)
    # ##print("num_days_of_month - present", num_days_of_month - present)
    # if employee.employee_code == "401426":
    #     ##print("PResent",present,"num_days_of_month - present",num_days_of_month - present)
    return num_days_of_month - present


# def total_general_holiday_of_month(year, month):
#     total_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month)
#     weekend_holidays = total_weekend_of_month(year, month)



def new_employee_total_present(attendance_logs, leaves_of_month_date_list, total_holidays_date):
    total_present = 0
    for log in attendance_logs:
        status = day_of_status(log)
        if status != 'A':
            total_present+=1
    return total_present   





def leftee_date_after_absent(year,month, employee):
    year = int(year)
    month = int(month)
    total_days = monthrange(year, month)[1]
    leftee_date = employee.leftee_date.day
    if employee.employee.joining_date.month==month and employee.employee.joining_date.year==year:
        joining_days = employee.employee.joining_date.day
        leftee_after_days = (int(total_days) - int(leftee_date)-1)+int(joining_days)
    else:
        
        leftee_after_days = int(total_days) - int(leftee_date-1)

    
    
    return leftee_after_days
    
    
    
def absent_penalty_leftee_employee_calculation(year, month, absent_days, gross):
    year = int(year)
    month = int(month)
    total_days = monthrange(year, month)[1]
    if absent_days == total_days:
        deducted_amount = gross
    else:
        deducted_amount = (gross / total_days) * absent_days
    return deducted_amount



def leftee_employee_absent_penalty_calculation_basic(year, month, absent_days, basic):
    year = int(year)
    month = int(month)
    total_days = monthrange(year, month)[1]
    if absent_days == total_days:
        deducted_amount = basic
    else:
        deducted_amount = (basic / 30) * absent_days

    return deducted_amount





# def leftee_employee_total_absent(year,month,employee):
#     year = int(year)
#     month = int(month)
#     attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month)
#     holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, date__gt=employee.joining_date)
#     leaves = leave_models.LeaveAplications.objects.filter(employee__id=employee.id,from_date__month=month,status='Approved').exclude(leave_type = 'UL').aggregate(Sum('allocated_day'))
    
#     total_present = 0
#     for attendance_log in attendance_logs:
#         try:
#             total_present += per_day_present(attendance_log)
            
#         except:
#             pass
#     total_days = monthrange(year, month)[1]
#     total_holidays = len(holidays)
#     return total_days - total_present - total_holidays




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





def attendance_bonus(attendance_bonus, employee):
    if attendance_bonus.benefit_type.is_percent == True:
        if attendance_bonus.benefit_type.which_percent=='gross':
            attendance_bonus_amount=(employee.gross_salary*attendance_bonus.benefit_type.how_much)/100
            attendance_bonus_amount=round(attendance_bonus_amount)
            attendance_bonus_process = 'gross'
            return {'attendance_bonus_amount': attendance_bonus_amount, 'attendance_bonus_process': attendance_bonus_process}
        elif attendance_bonus.benefit_type.which_percent=='basic':
            basic=basic_calculation(employee)
            if basic == -1:
                basic=0
            attendance_bonus_amount=(basic*attendance_bonus.benefit_type.how_much)/100
            attendance_bonus_amount=round(attendance_bonus_amount)
            attendance_bonus_process = 'basic'
            return {'attendance_bonus_amount': attendance_bonus_amount, 'attendance_bonus_process': attendance_bonus_process}
        elif attendance_bonus.benefit_type.which_percent =='gorss_without_benefit':
            food=food_allowance(employee)
            medical=medical_allowance(employee)
            conveyance=conveyance_allowance(employee)
            gross_without_benefit=employee.gross_salary-food-medical-conveyance   
            attendance_bonus_amount=(gross_without_benefit*attendance_bonus.benefit_type.how_much)/100
            attendance_bonus_amount=round(attendance_bonus_amount) 
            attendance_bonus_process = 'gorss_without_benefit'
            return {'attendance_bonus_amount': attendance_bonus_amount, 'attendance_bonus_process': attendance_bonus_process}
    elif attendance_bonus.benefit_type.is_percent == False:
        attendance_bonus_amount=attendance_bonus.benefit_type.amount
        attendance_bonus_process = 'amount'
        return {'attendance_bonus_amount': attendance_bonus_amount, 'attendance_bonus_process': attendance_bonus_process}



def tow_hour_per_day_over_time(attendance_log, holiday):
    shift_name = attendance_log.shift
    cin = attendance_log.in_time
    cout = attendance_log.out_time
    over_second = 0
    date = attendance_log.date

    lunch_end = datetime.datetime(date.year, date.month, date.day, attendance_log.shift.lunch_end.hour, attendance_log.shift.lunch_end.minute,attendance_log.shift.lunch_end.second)
    
    lunch_start = datetime.datetime(date.year, date.month, date.day, attendance_log.shift.lunch_start.hour, attendance_log.shift.lunch_start.minute,attendance_log.shift.lunch_start.second)
    evening_break_end = datetime.datetime(date.year, date.month, date.day, attendance_log.shift.evening_break_end.hour, attendance_log.shift.evening_break_end.minute,attendance_log.shift.evening_break_end.second)

    evening_break_start = datetime.datetime(date.year, date.month, date.day, attendance_log.shift.evening_break_start.hour, attendance_log.shift.evening_break_start.minute,attendance_log.shift.evening_break_start.second)

    if shift_name.evening_break_day=='next_day':
        evening_break_end = evening_break_end+datetime.timedelta(days=1)
        evening_break_start = evening_break_start+datetime.timedelta(days=1)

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
        # print('perday ot',over_second)
        ot_hours = over_second // 3600
        ot_minutes = (over_second % 3600) // 60
        
        if ot_minutes > attendance_log.shift.overtime_counting_mintue:
            over_second = ((over_second // 3600)*3600)+3600
        else:
            over_second = ((over_second // 3600)*3600)

        if  cout > lunch_end and cin < lunch_start:
            over_second -=  (attendance_log.shift.lunch_time_minute*60)
        if  cout > evening_break_end and cin < evening_break_start:
            over_second -=  (attendance_log.shift.evening_break_time_minute*60)
        return over_second
        
    
    elif cout > shift_end_time and cout!=cin:
        
        over_time = cout - shift_end_time
  
        over_second = datetime.timedelta.total_seconds(over_time)  
    # print('perday ot',over_second)
    if over_second>7201:
        over_second=7200
    # print('perday ot2',over_second)
    if over_second:
        # if attendance_log.out_time.time() >= shift_name.evening_break_end:
        #     over_second = over_second-(shift_name.evening_break_time_minute*60)
        #print("Date", date,'cout',cout,'evening_break_end', evening_break_end, 'condition',cout > evening_break_end and cin < evening_break_start)

        if  cout > evening_break_end and cin < evening_break_start:
            over_second -=  (attendance_log.shift.evening_break_time_minute*60)
        

    return over_second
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
def tow_hour_single_employee_salary_parameters(employee, month, year):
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
        # print(employee.emplyment_status)

        if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
            left_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id)
            # print("Leftee Date", left_employee)
            holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month,date__gte = employee.joining_date, date__lte = left_employee.leftee_date,  branch__id = employee.branch.id)
        for holiday in holidays:
            holiday_date.append(holiday.date)
            # print(holiday.date)
        
        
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
        
        # leave_type_date = leave_date_type_wise(employee,int(month_number),int(year_leave))
            

        # cl_date_list=leave_type_date['CL']
        # ml_date_list=leave_type_date['ML']
        # sl_date_list=leave_type_date['SL']
        # el_date_list=leave_type_date['EL']
        # ol_date_list=leave_type_date['OL']
        # ul_date_list=leave_type_date['UL']

        # all_leave_list = cl_date_list+ml_date_list+sl_date_list+el_date_list+ol_date_list
        # temp_list = []
        # for item in all_leave_list:
                
        #         if int(datetime.datetime.strptime(item, '%Y-%m-%d').month) == int(month):
        #             temp_list.append(datetime.datetime.strptime(item, '%Y-%m-%d').date())
                
        # all_leave_list = temp_list
        
        
        # holiday_count =0
        # for item in holiday_date:
        #     if item in all_leave_list:
        #         continue
        #     else:
        #         holiday_count+=1
        


        for attendance in atttendances_list:
            user_dict = {}
            temp = {}

            
            
            if attendance.date in date_list :
                user_dict['date'] = f'{attendance.date}   {attendance.date.strftime("%A")}'
                status = day_of_status(attendance)
                # if attendance.
                
                if status !='A' and attendance.date not in holiday_date :
                    total_present+=1
                    physical_present+=1
                    
                
                user_dict['status'] = status
                user_dict['in_time'] = attendance.in_time.time
                
                user_dict['over_time'] = attendance.date
                user_dict['created_by'] = attendance.created_by
                user_dict['updated_by'] = attendance.updated_by
                user_dict['input_method'] = attendance.input_method
                
                if attendance.date not in holiday_date:
                    over_time = tow_hour_per_day_over_time(attendance, holiday=False)
                    total_over_time+=over_time
                    mm,ss=divmod(over_time, 60)
                    hh,mm = divmod(mm, 60)
                    # print("Date:",attendance.date,"Hour",hh, "Minute",mm)
                    
                    user_dict['over_time'] = f'{hh}h {mm}m'
                
                working_time = perday_working(attendance)
                
                mm,ss=divmod(working_time, 60)
                hh,mm = divmod(mm, 60)
                user_dict['Working_time'] = f'{hh}h {mm}m'
                total_seconds = total_seconds+ss
                
                
                if attendance.date in holiday_date:
                    
                    user_dict['status'] = "H"
                    
                    total_present+=1
                    # print("Total Present ", total_present)

                    over_time = tow_hour_per_day_over_time(attendance, holiday=True)
                    total_over_time+=over_time
                    mm,ss=divmod(over_time, 60)
                    hh,mm = divmod(mm, 60)
                    total_seconds = total_seconds+ss
                    
                    user_dict['over_time'] = f'{hh}h {mm}m'
                    user_dict['Working_time'] = f'{00}h {00}m'
                # print('over_time',over_time)
                # if over_time==7200:
                #     hour=attendance.shift.end_time.hour+int(2)
                #     # print('dcjdj',hour)
                #     minute_list=[1,2,3,4,5,0,6]
                #     minute=random.choice(minute_list)
                #     out_time=attendance.out_time.replace(hour=hour,minute=minute)
                #     user_dict['out_time'] = out_time
                # else:
                    user_dict['out_time'] = attendance.out_time.time
                date_list.remove(attendance.date)
                report_dict[attendance.date.day] = user_dict

        # print("total_seconds",total_seconds)
        total_over_time-=total_seconds
        mm,ss=divmod(total_over_time, 60)
        # print("Total Minute ",mm,ss)
        hh,mm = divmod(mm, 60)
        # total_OT= f'{hh}h {mm}m'
        total_OT = hh
        

        return total_OT