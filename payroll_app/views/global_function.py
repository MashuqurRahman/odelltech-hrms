from numpy import sort
from attendance_app.models import attendance_log_models
from ..models import benefites_models
import datetime 
from datetime import datetime
from django.db.models import Sum
from calendar import monthrange
import datetime
import math
from django.db.models import F,Q
from hr_app.models import holiday_setup_models, leave_models,employee_models,movement_models
from datetime import datetime, date, time,timedelta

from report_app.views import global_function as report_global_function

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
    

def day_of_status_for_befor_late(attendance_log):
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


def partial_salary_leave_calculation(employee,year, from_date,to_date):
    try: 
        CL=leave_models.LeaveAplications.objects.filter(employee=employee, from_date__gte=from_date,to_date__lte=to_date,from_date__year=year, leave_type='CL',status='Approved').aggregate(Sum('allocated_day'))
        CL=CL['allocated_day__sum']
    except:
        CL = 0
    try: 
        SL=leave_models.LeaveAplications.objects.filter(employee=employee, from_date__gte=from_date,to_date__lte=to_date,from_date__year=year, leave_type='SL',status='Approved').aggregate(Sum('allocated_day'))
        SL=SL['allocated_day__sum']
    except:
        SL=0
    try: 
        ML=leave_models.LeaveAplications.objects.filter(employee=employee, from_date__gte=from_date,to_date__lte=to_date,from_date__year=year, leave_type='ML',status='Approved').aggregate(Sum('allocated_day'))
        ML=ML['allocated_day__sum']
    except:
        ML=0
    try: 
        EL=leave_models.LeaveAplications.objects.filter(employee=employee, from_date__gte=from_date,to_date__lte=to_date,from_date__year=year, leave_type='EL',status='Approved').aggregate(Sum('allocated_day'))
        EL=EL['allocated_day__sum']
    except:
        EL=0
    try: 
        OL=leave_models.LeaveAplications.objects.filter(employee=employee, from_date__gte=from_date,to_date__lte=to_date,from_date__year=year, leave_type='OL',status='Approved').aggregate(Sum('allocated_day'))
        OL=OL['allocated_day__sum']
    except:
        OL=0
    try: 
        UL=leave_models.LeaveAplications.objects.filter(employee=employee, from_date__gte=from_date,to_date__lte=to_date,from_date__year=year, leave_type='UL',status='Approved').aggregate(Sum('allocated_day'))
        UL=UL['allocated_day__sum']
    except:
        UL=0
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

def partial_total_holiday_of_month_list(year,from_date,to_date,branch):
    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__gte=from_date,date__lte=to_date, branch__id = branch.id)
    return holidays

def total_weekend_of_month(year, month, branch):
    weekend_holidays = holiday_setup_models.Holidays.objects.filter(branch__id = branch.id, date__year=year, date__month=month, description__icontains='weekly-holiday')
    return weekend_holidays

def partial_total_weekend_of_month(year,from_date,to_date,branch):
    weekend_holidays = holiday_setup_models.Holidays.objects.filter(branch__id = branch.id, date__year=year, date__gte=from_date, date__lte=to_date, description__icontains='weekly-holiday')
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

    
    

def over_time_calculation(hour, basic, gross, gross_without_benefit, over_time_calculation,employee):
    # over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True)
    if over_time_calculation.which_amount == 'basic':
        if employee.ot_mode == 'based_on_salary':
            over_time_rate = (basic / (over_time_calculation.working_days * over_time_calculation.working_hours)) * over_time_calculation.multification_time
        else:
            over_time_rate =employee.fixed_ot_rate
        overtime_payable = over_time_rate * hour
        
    elif over_time_calculation.which_amount == 'gross':
        if employee.ot_mode == 'based_on_salary':
            over_time_rate = (basic / (over_time_calculation.working_days * over_time_calculation.working_hours)) * over_time_calculation.multification_time
        else:
            over_time_rate =employee.fixed_ot_rate
        overtime_payable = over_time_rate * hour
        
    elif over_time_calculation.which_amount == 'gross_without_benefit':
        if employee.ot_mode == 'based_on_salary':
            over_time_rate = (basic / (over_time_calculation.working_days * over_time_calculation.working_hours)) * over_time_calculation.multification_time
        else:
            over_time_rate =employee.fixed_ot_rate
        overtime_payable = over_time_rate * hour
        
    else:
        overtime_payable = 1
        over_time_rate = 0

    over_time_rate_payable_dict = {
        'overtime_payable': overtime_payable,
        'over_time_rate': over_time_rate
    }
    return over_time_rate_payable_dict
    


    
def late_time_penalty_calculation(late_time, mercy_time, on_which_penalty, deduction_process, basic, gross, gross_without_benefit, shift_name, per_month_late_days, mercy_days,total_late_time):
    shift_working_hour = shift_name.full_day
    
    deducted_amount = 0
    if mercy_time >= total_late_time and deduction_process == 'hour_wise':
        return deducted_amount
    elif mercy_time < total_late_time and deduction_process == 'hour_wise':    
        if on_which_penalty == 'basic':
            per_min_deduction = (basic)/(8 * 30 * 60)
            deducted_amount = per_min_deduction * late_time
            return deducted_amount
        elif on_which_penalty == 'gross':
            per_min_deduction = (gross)/(8 * 30 * 60)
            deducted_amount = per_min_deduction * late_time
            return deducted_amount
        elif on_which_penalty == 'gross_without_benefit':
            per_min_deduction = (gross_without_benefit)/(8 * 30 * 60)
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
    # print('total_holidays_date',total_holidays_date)
    try:
        holidays_list=[]
        for total_holidays in total_holidays_date:
            holidays_list.append(str(total_holidays.date))
    except:
         holidays_list = None
    days = 0
    total_second = 0
    for log in attendance_logs:
        status = day_of_status_for_befor_late(log)
        if status !='A':
            shift_name = log.shift
            cout = log.out_time
            shift_end_time = datetime(cout.year, cout.month, cout.day, shift_name.end_time.hour, shift_name.end_time.minute,shift_name.end_time.second)
            cout = datetime(cout.year, cout.month, cout.day, cout.hour, cout.minute, cout.second)
            shift_start_time = datetime(cout.year, cout.month, cout.day, shift_name.start_time.hour, shift_name.start_time.minute,shift_name.start_time.second)
            # cin = datetime.datetime(cin.year, cin.month, cin.day, cin.hour, cin.minute, cin.second)
            try:
                if log.date in leaves_of_month_date_list:
                    # return False
                    total_second += before_second
                    days += 1
                    continue
            except:
                pass
            if cout <= shift_end_time and  shift_start_time <=cout:
                if holidays_list:
                    if str(log.date) in holidays_list:
                       
                        # return False
                        total_second += 0
                        days += 0
                        continue
                # print('log',log.date)
                before_time = shift_end_time - cout
                before_second = timedelta.total_seconds(before_time)
                total_second += before_second
                days += 1
                

    mm,ss=divmod(total_second, 60)
    hh,mm = divmod(mm, 60)
    # print('kk',hh,mm)
    hour = hh+mm/100
    before_dict = {
        'hour': hour,
        'days': days,
    }
    return before_dict

def before_out_time_penalty_calculation(before_time, mercy_time, on_which_penalty, deduction_process, basic, gross, gross_without_benefit, shift_name, per_month_before_days, mercy_days,total_late_time):
    shift_working_hour = shift_name.full_day
    
    deducted_amount = 0
    if mercy_time >= total_late_time and deduction_process == 'hour_wise':
        return deducted_amount
    elif mercy_time < total_late_time and deduction_process == 'hour_wise':    
        if on_which_penalty == 'basic':
            per_min_deduction = (basic)/(8 * 30 * 60)
            deducted_amount = per_min_deduction * before_time
            return deducted_amount
        elif on_which_penalty == 'gross':
            per_min_deduction = (gross)/(8 * 30 * 60)
            deducted_amount = per_min_deduction * before_time
            return deducted_amount
        elif on_which_penalty == 'gross_without_benefit':
            per_min_deduction = (gross_without_benefit)/(8 * 30 * 60)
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
            # deducted_amount = gross
            deducted_amount = (gross/30)*num_days_of_month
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
    try:
        holidays_list=[]
        for total_holidays in total_holidays_date:
            holidays_list.append(str(total_holidays.date))
    except:
         holidays_list = None
    days = 0
    total_second = 0

    employee=None
    late = report_global_function.day_wise_late_time(employee, attendance_logs, holidays_list, leaves_of_month_date_list)

    late_dict = {
        'hour': late['hour'],
        'days': late['days'],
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
def partial_new_employee_total_holiday_of_month_list(year,from_date,to_date, branch, employee):
    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__lte=to_date, date__gt=employee.joining_date, branch__id = branch.id)
    return holidays
def new_employee_total_weekend_of_month(year, month, branch, employee):
    weekend_holidays = holiday_setup_models.Holidays.objects.filter(branch__id = branch.id, date__year=year, date__gt=employee.joining_date, date__month=month, description__icontains='weekly-holiday')
    return weekend_holidays

def partial_new_employee_total_weekend_of_month(year,from_date,to_date, branch, employee):
    weekend_holidays = holiday_setup_models.Holidays.objects.filter(branch__id = branch.id, date__year=year, date__gt=employee.joining_date, date__lte=to_date, description__icontains='weekly-holiday')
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
    # if employee.employee.joining_date.month==month and employee.employee.joining_date.year==year:
    #     joining_days = employee.employee.joining_date.day
    #     leftee_after_days = (int(total_days) - int(leftee_date)-1)+int(joining_days)
    # else:
        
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
    


def night_and_tiffin_bill_calculations(from_date,to_date,employee,tiffin=False,night=False):
    if tiffin== True:
        # total_tiffin=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id,out_time__time__gt=F('shift__tiffin_bill_time')).count()      

        total_tiffin=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id).exclude(Q(out_time__time__lt=F('shift__tiffin_bill_time')) & Q(date=F('out_time__date')))
        total_tiffin=len(total_tiffin)

        tiffin_bill_amount=0
        try:
            tifin_bill=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='tiffin_bill')
            tiffin_bill_amount=tifin_bill.benefit_type.amount
        except:
            pass
        total_amount=total_tiffin*tiffin_bill_amount
    else:
        total_tiffin=0
        tiffin_bill_amount=0
        total_amount=0
    if night == True:
        total_night=0
        night_shift=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id)
        # print('night_shift',list(night_shift)) 
        for night in night_shift:
            date=night.date
            if night.shift.night_bill_time >= time(0,0) and night.shift.over_time_boundary > night.shift.night_bill_time:
                date=night.date+timedelta(days=1)
            check_time=datetime.combine(date, night.shift.night_bill_time)
            if check_time < night.out_time.replace(tzinfo=None):
                print('n',night.date)
                total_night+=1

        night_bonus_amount=0
        try:
            night_bonus=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='night_bonus')
            night_bonus_amount=night_bonus.benefit_type.amount
        except:
            pass
        total_amount_night=total_night*night_bonus_amount
    else:
        total_night=0,
        night_bonus_amount=0,
        total_amount_night=0
    context = {
        'employee':employee,
        'total_tiffin':total_tiffin,
        'tiffin_bill_amount':tiffin_bill_amount,
        'total_amount':total_amount,
        'total_night':total_night,
        'night_bonus_amount':night_bonus_amount,
        'total_amount_night':total_amount_night,

     }
    return context





def night_and_tiffin_bill_row_data_calculations(from_date,to_date,employee,tiffin=False,night=False):
    if tiffin== True:
        # total_tiffin=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id,out_time__time__gt=F('shift__tiffin_bill_time')).count()      

        total_tiffin_obj=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id).exclude(Q(final_out_time__time__lt=F('shift__tiffin_bill_time')) & Q(date=F('final_out_time__date')))
        total_tiffin=0
        for item in total_tiffin_obj:
            # print('date',item.date)
            
            if item.final_out_time is None:
                temp_time=item.out_time.replace(tzinfo=None)
            else:
                temp_time=item.final_out_time.replace(tzinfo=None)
            if datetime.combine(item.date, item.shift.tiffin_bill_time)<temp_time:
                total_tiffin+=1
                # print(item.date)
        # total_tiffin=4

        tiffin_bill_amount=0
        try:
            tifin_bill=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='tiffin_bill')
            tiffin_bill_amount=tifin_bill.benefit_type.amount
        except:
            pass
        total_amount=total_tiffin*tiffin_bill_amount
    else:
        total_tiffin=0
        tiffin_bill_amount=0
        total_amount=0
    if night == True:
        total_night=0
        night_shift=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id)
        # print('night_shift',list(night_shift)) 
        for night in night_shift:
            date=night.date
            if night.shift.night_bill_time > time(0,0) and night.shift.over_time_boundary > night.shift.night_bill_time:
                date=night.date+timedelta(days=1)
            check_time=datetime.combine(date, night.shift.night_bill_time)
            if night.final_out_time is not None:
                temp_time=night.final_out_time
            else:
                temp_time=night.out_time
            # print(night.date)
            if check_time < temp_time.replace(tzinfo=None):
                print('m',night.date)
                total_night+=1

        night_bonus_amount=0
        try:
            night_bonus=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='night_bonus')
            night_bonus_amount=night_bonus.benefit_type.amount
        except:
            pass
        total_amount_night=total_night*night_bonus_amount
    else:
        total_night=0,
        night_bonus_amount=0,
        total_amount_night=0
    context = {
        'employee':employee,
        'total_tiffin':total_tiffin,
        'tiffin_bill_amount':tiffin_bill_amount,
        'total_amount':total_amount,
        'total_night':total_night,
        'night_bonus_amount':night_bonus_amount,
        'total_amount_night':total_amount_night,

     }
    return context

#  # Q(out_time__time__gt=F('shift__night_bill_time')) & Q(date=F('out_time__date') )
#         # total_night=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id).exclude(Q(out_time__time__gt=F('shift__night_bill_time'),date=F('out_time__date'),shift__night_bill_time__gte=datetime.time(0,0))|Q(out_time__time__lt=F('shift__night_bill_time'),date=F('out_time__date'),shift__night_bill_time__lt=datetime.time(0,0)))
#         # total_night=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id).exclude(Q(shift__night_bill_time__lt=datetime.time(23,59),out_time__time__lt=F('shift__night_bill_time'),date=F('out_time__date'))|Q(shift__night_bill_time__gte=datetime.time(0,0),out_time__time__gt=F('shift__night_bill_time')))
#         total_night=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id).exclude(Q(out_time__date__gt=F('date'),shift__over_time_boundary__gt=F('out_time__time'),out_time__time__lt=F('shift__night_bill_time'))).exclude(out_time__date=F('date'),shift__night_bill_time__lte=datetime.time(23,59),out_time__time__lt=F('shift__night_bill_time')).exclude(shift__night_bill_time__range=(datetime.time(0,0),F('shift__over_time_boundary')),out_time__date=F('date')).exclude(out_time__date=F('date'),out_time__time__lt=F('shift__night_bill_time'),shift__night_bill_time__gte=datetime.time(0,0))


#         # .exclude(shift__night_bill_time__range=(datetime.time(0,0),F('shift__over_time_boundary')),out_time__date=F('date'))
#         night=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id,out_time__date__gt=F('date'),shift__over_time_boundary__gt=F('out_time__time'),out_time__time__lt=F('shift__night_bill_time'))
#         for item in total_night:
#             print(item.employee,item.out_time)
#         # total_night=attendance_log_models.AttendanceLogs.objects.filter(date__range=(from_date,to_date),log_deleted = False,employee__id=employee.id).exclude(Q(out_time__time__lt=F('shift__night_bill_time')) & Q(date=F('out_time__date')))
#         total_night=len(total_night)

#         night_bonus_amount=0
#         try:
#             night_bonus=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='night_bonus')
#             night_bonus_amount=night_bonus.benefit_type.amount
#         except:
#             pass
#         total_amount_night=total_night*night_bonus_amount
#     else:
#         total_night=0,
#         night_bonus_amount=0,
#         total_amount_night=0