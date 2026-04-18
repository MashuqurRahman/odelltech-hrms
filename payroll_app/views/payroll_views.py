
from re import S
from django.core.exceptions import ObjectDoesNotExist
from django.shortcuts import render,redirect, get_object_or_404
from payroll_app.models import payroll_models,benefites_models,grace_time_models
from hr_app.models import employee_models, leave_models, department_models,working_place_models
from payroll_app.forms import payroll_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Sum
# from hr_app.forms import payroll_forms
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from ..forms import payroll_forms,global_forms
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
import datetime
import pandas
from calendar import monthrange
from attendance_app.models import attendance_log_models
from payroll_app.models import over_time_models,lunch_bill_models,salary_rules_models
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views.permission_function import has_permissions
import math
from report_app.views import global_function as report_global_function
from datetime import datetime as test_date, timedelta
import calendar
from datetime import date

@login_required    
def salary_sheet_create_view(request):
    user_permission_list = has_permissions(request)
    if 'salary_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            form = payroll_forms.MotherAdminSalarySheetForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)

        elif request.user.user_type == 'Sister_Organization_admin':
            form = payroll_forms.SisterAdminSalarySheetForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = payroll_forms.BranchAdminSalarySheetForm()
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            form = payroll_forms.SuperUserSalarySheetForm()
            context = {'form': form, 'notification':notification}
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = payroll_forms.MotherAdminSalarySheetForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = payroll_forms.SisterAdminSalarySheetForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = payroll_forms.BranchAdminSalarySheetForm(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
                
            elif request.user.is_superuser == True:
                form = payroll_forms.SuperUserSalarySheetForm(request.POST)
                
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                try:
                    salary_ruls_obj=salary_rules_models.SalaryRules.objects.get(branch=branch)
                except:
                    messages.warning(request, "Salary rules not found for this branch.")
                    context = {
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                department = form.cleaned_data['department']
                # mercy_time = form.cleaned_data['mercy_time']
                # mercy_days = form.cleaned_data['mercy_days']
                # stamp = form.cleaned_data['stamp']
                # on_which_penalty_permanent = form.cleaned_data['on_which_penalty_permanent']
                # on_which_penalty_provision = form.cleaned_data['on_which_penalty_provision']
                # deduction_process = form.cleaned_data['deduction_process']
                # late_count = form.cleaned_data['late_count']
                mercy_time = salary_ruls_obj.grace_period_time
                mercy_days = salary_ruls_obj.grace_period_day
                stamp = salary_ruls_obj.stamp
                on_which_penalty_permanent = salary_ruls_obj.on_which_penalty_permanent
                on_which_penalty_provision = salary_ruls_obj.on_which_penalty_provision
                deduction_process = salary_ruls_obj.deduction_process
                late_count = salary_ruls_obj.time_based_remuneration
                year = form.cleaned_data['year']
                month = form.cleaned_data['month']
           
                year = int(year)
                month = int(month)
                # today=datetime.date.today()
                # current_month=today.month
                last_day = calendar.monthrange(year, month)[1]  # returns (weekday, number_of_days)
                last_date_of_salary_month = date(year, month, last_day)

                if form.cleaned_data['employee'] is None:
                    
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch=branch,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        lunch_bill_amount=0
                    
                    num_days_of_month = global_function.total_day_of_month(year, month)
                    total_month_day=num_days_of_month
                    
                    try:
                        over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True, branch__id = branch.id)
                    except ObjectDoesNotExist:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Input Over Time setup{branch.name_en}')
                        return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    try:
                        total_holiday_of_month_list = global_function.total_holiday_of_month_list(year, month, branch)
                        ####print('total_holiday_of_month_list',total_holiday_of_month_list)
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Setup Holidays{branch.name_en}' )
                        return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    
                    # total_holiday_of_month = len(total_holiday_of_month_list)
                    total_holiday_of_month = 0

                    
                    total_holidays_date = []
                    for holiday in total_holiday_of_month_list:
                        total_holidays_date.append(holiday.date)
                    ###print('total_holiday_of_month_list',total_holidays_date)
                    total_str_holidays_date=[]
                    for item in total_holidays_date:
                        total_str_holidays_date.append(str(item))
                    ###print('total_str_holidays_date',total_str_holidays_date)
                    weekend_holidays_of_month = global_function.total_weekend_of_month(year, month, branch)
                    
                    general_holiday_of_month = len(total_holiday_of_month_list) - len(weekend_holidays_of_month)
                    
                    total_working_days = num_days_of_month - len(total_holiday_of_month_list)
                    try:          
                        employees=employee_models.Employees.objects.filter(department__id=department.id, emplyment_status = 'running').exclude(joining_date__month=month, joining_date__year=year).exclude(salary_mode='manual_salary').exclude(joining_date__gt=last_date_of_salary_month)
                       
                        
                        
                        
                    except ObjectDoesNotExist:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Setup Holidays{branch.name_en}' )
                        return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    salary_sheet_list = []
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    
                    for employee in employees:
                        total_present_day=0
                        total_weekend_of_month=0
                        total_general_holiday_of_month=0
                        basic=0
                        house_rent=0
                        food = 0
                        conveyance=0
                        medical=0 
                        total_absent=0
                        per_month_over_time = 0
                        over_time_payable = 0
                        over_time_rate = 0
                        attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,log_deleted = False)
                        
                        leaves_of_month_list = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__month=month, from_date__year=year).exclude(leave_type = 'UL')
                        
                        leaves_of_month_date_list = []
                        temp=[]
                        for leave in leaves_of_month_list:
                            from_date = leave.from_date
                            to_date = leave.to_date
                            
                            # leaves_of_month_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(from_date,to_date)]
                            temp += [d for d in pandas.date_range(from_date,to_date)]

                        temp_list = []
                        
                        for item in set(temp):
                            if item.month == month:
                                temp_list.append(item)
                            else:
                                continue
                        
                        for item in temp_list:
                            leaves_of_month_date_list.append(item.strftime("%Y-%m-%d"))


                        
                        del temp
                        del temp_list
                        # holiday_leave_day_list_in_month_list=[item for item in total_str_holidays_date if item not in leaves_of_month_date_list ]
                        # total_holiday_of_month = len(holiday_leave_day_list_in_month_list)

                        total_holidays_date = [] 
                        total_holiday_of_month_list = global_function.total_holiday_of_month_list(year, month, branch)     

                        # for item in total_holiday_of_month_list:
                        #     print(item.date)                 
                       
                        for holiday in total_holiday_of_month_list:
                            if str(holiday.date) not in leaves_of_month_date_list:
                                total_holidays_date.append(holiday)

                        total_holiday_of_month_list = total_holidays_date
                     
                        leave_dict=global_function.salary_leave_calculation(employee, month, year)


                        weekend_holidays_of_month = global_function.total_weekend_of_month(year, month, branch)
                        temp_weekend_holidays_of_month=[]
                        for holiday in weekend_holidays_of_month:
                            if str(holiday.date) not in leaves_of_month_date_list:
                                temp_weekend_holidays_of_month.append(holiday)

                        weekend_holidays_of_month =  temp_weekend_holidays_of_month
                        temp_weekend_holidays_of_month=[]
                        
                        general_holiday_of_month = len(total_holidays_date) - len(weekend_holidays_of_month)

                        
                        
                        ####print(' holiday_leave_day_list_in_month_list', holiday_leave_day_list_in_month_list)
                        # try:
                        leave_dict=global_function.salary_leave_calculation(employee, month, year)
                        
                        # try:
                        net_payable=0
                        deduction=0
                        try:
                            benefit_rules=benefites_models.Benefits.objects.filter(designation=employee.designation)
                        except ObjectDoesNotExist:
                            context = {
                                'form': form,
                                'notification':notification,
                                'user_permission_list': user_permission_list,
                            }
                            messages.error(request, 'Please Set Employee Designation Benefits', employee.designation)
                            return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                        for item in benefit_rules:
                            if item.benefit_type.benefit_types =='earning':
                                if item.benefit_type.name=='basic':
                                    basic=global_function.basic_calculation(employee)
                                    basic=round(basic)
                                    net_payable+=basic
                                elif item.benefit_type.name=='house_rent':
                                    house_rent=global_function.house_rent(employee)
                                    house_rent=round(house_rent)
                                    net_payable+=house_rent
                                elif item.benefit_type.name=='conveyance':
                                    conveyance=global_function.conveyance_allowance(employee)
                                    conveyance=round(conveyance)
                                    net_payable+=conveyance
                                elif item.benefit_type.name=='medical':
                                    medical=global_function.medical_allowance(employee)
                                    medical=round(medical)
                                    net_payable+=medical
                                elif item.benefit_type.name=='food':
                                    food=global_function.food_allowance(employee)
                                    food=round(food)
                                    net_payable+=food
                            elif item.benefit_type.benefit_types =='deductions':
                                if item.benefit_type.name=='basic':
                                    basic=global_function.basic_calculation(employee)
                                    basic=round(basic)
                                    net_payable-=basic
                                    deduction+=basic
                                elif item.benefit_type.name=='house_rent':
                                    house_rent=global_function.house_rent(employee)
                                    house_rent=round(house_rent)
                                    net_payable-=house_rent
                                    deduction+=house_rent
                                elif item.benefit_type.name=='conveyance':
                                    conveyance=global_function.conveyance_allowance(employee)
                                    conveyance=round(conveyance)
                                    net_payable-=conveyance
                                    deduction+=conveyance
                                elif item.benefit_type.name=='food':
                                    food=global_function.food_allowance(employee)
                                    food=round(food)
                                    net_payable+=food
                                    deduction+=food
                                elif item.benefit_type.name=='medical':
                                    medical=global_function.medical_allowance(employee)
                                    medical=round(medical)
                                    net_payable-=medical
                                    deduction+=medical

                        holidays_absent = global_function.holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch)
                        total_working_days = total_working_days
                        total_weekend_of_month = len(weekend_holidays_of_month)
                        total_general_holiday_of_month = general_holiday_of_month
                        # per_month_over_time = global_function.per_month_over_time(attendance_logs, total_holidays_date)
                        
                        # total_absent = global_function.total_absent(num_days_of_month,attendance_logs, total_holiday_of_month, leaves_of_month_date_list, total_holidays_date) # + holidays_absent
                        first_day=datetime.datetime(year, month, 1)
                        last_day=datetime.datetime(year, month, total_month_day)
                        salary_ml=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,leave_type='ML',status='Approved',from_date__lte=first_day.date(), to_date__gte=last_day.date())
                        if salary_ml:
                            continue
                        employee_context = report_global_function.single_employee_attendance_parameters(employee, month, year)
                        total_absent = employee_context['total_absent']
                        
                        per_month_over_time = employee_context['total_OT']
                        try:
                            gross_without_benefit = employee.gross_salary - food - medical - conveyance
                        except ValueError:
                            context = {
                                'form': form,
                                'notification':notification,
                                'user_permission_list': user_permission_list,
                            }
                            messages.error(request, f'Sorry Plese Set benefit {employee.designation.name_en}')
                            return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)

                        over_time_payable = 0.0
                        over_time_rate = 0.0
                        if employee.over_time == 'Eligible':
                            over_time_calculation_dict = global_function.over_time_calculation(per_month_over_time, basic, employee.gross_salary, gross_without_benefit, over_time_calculation,employee)
                            over_time_payable = over_time_calculation_dict['overtime_payable']
                            over_time_rate = over_time_calculation_dict['over_time_rate']
                        if employee.lunch_bill == 'applicable':
                            lunch_bill=lunch_bill_amount
                        else:
                            lunch_bill=0
                        per_month_before_time_dict = global_function.per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                        per_month_before_out_time = per_month_before_time_dict['hour']
                        per_month_before_out_days = per_month_before_time_dict['days']
                        
                        per_month_late_time_dict = global_function.per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                        per_month_late_time = per_month_late_time_dict['hour']
                        per_month_late_days = per_month_late_time_dict['days']
                        if employee.emplyment_status == 'running':
                            on_which_penalty = on_which_penalty_permanent
                        elif employee.emplyment_status == 'provision':
                            on_which_penalty = on_which_penalty_provision
                            
                        late_time = (int(per_month_late_time) * 60) + ((per_month_late_time - int(per_month_late_time)) * 100)
                        before_time = (round(per_month_before_out_time) * 60) + int((per_month_before_out_time - round(per_month_before_out_time)) * 100)
                        
                        
                        
                        absent_penalty_amount = global_function.absent_penalty_calculation(num_days_of_month, total_absent, on_which_penalty, employee.gross_salary, gross_without_benefit, basic)
                        
                        total_late_time=late_time+before_time
                        late_penalty_deduction = global_function.late_time_penalty_calculation(late_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_late_days,mercy_days,total_late_time)
                        
                        before_time_penalty_deduction = global_function.before_out_time_penalty_calculation(before_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_before_out_days,mercy_days,total_late_time)

                        # total_present_day = total_working_days - total_absent
                        total_present_day = employee_context['total_present']
                        salary_ml_total =employee_context['salary_ml_count']
                        ml_amount=0
                        total_ml=salary_ml_total
                        ml_amount=(employee.gross_salary/total_month_day)*int(total_ml)
                        late_amout=0
                        if late_count == True:
                            late_amout=math.floor(late_penalty_deduction)+math.floor(before_time_penalty_deduction)

                        payable_taka = (employee.gross_salary) - math.floor((absent_penalty_amount+late_amout))
                        over_time_payable_taka = over_time_payable

                        total_salary = payable_taka + over_time_payable_taka 
                        if employee.salary_mode == 'attendance_without':
                            total_salary = employee.gross_salary
                            absent_penalty_amount=0
                            payable_taka=employee.gross_salary
                        
                        if payroll_models.SalarySheets.objects.filter(year=year, month=month, employee__id = employee.id).exists():
                            messages.success(request, 'Success: Sorry This Month SalarySheets Alrady Exist!!')
                            continue
                        try:
                            benefit_rules=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='attendence_bouns')
                        except ValueError:
                            context = {
                                'form': form,
                                'notification':notification,
                                'user_permission_list': user_permission_list,
                            }
                            messages.error(request, f'Sorry Plese Set benefit {employee.designation.name_en}')
                            return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)    
                        if benefit_rules.benefit_type.mode == 'with_leave':
                            # if late_time == 0 and total_absent == 0:
                            grace_time=0
                            try:
                                grace_time_obj=grace_time_models.GraceTime.objects.get(branch__id=employee.branch.id)
                                grace_time=grace_time_obj.minute
                            except:
                                pass
                            if late_time <=grace_time:
                                
                                try:
                                    attendance_bonus=benefites_models.Benefits.objects.get(branch__id=employee.branch.id, designation__id=employee.designation.id, benefit_type__name='attendence_bouns')
                                except:
                                    messages.error(request, f'Please Setup Benefits Setup {employee.designation}')
                                    return HttpResponseRedirect(reverse('salary-sheet-create'))
                                    # return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html')
                                attendance_bonus = global_function.attendance_bonus(attendance_bonus, employee)
                                if total_absent == 0:
                                    attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']
                                elif total_absent == 1:
                                    if attendance_bonus['attendance_bonus_amount']>0:
                                        attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']-100
                                    else:
                                        attendance_bonus_amount=0
                                elif total_absent == 2:
                                    if attendance_bonus['attendance_bonus_amount']>0:
                                        attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']-200
                                    else:
                                        attendance_bonus_amount=0
                                else:
                                    attendance_bonus_amount=0
                                attendance_bonus_process = attendance_bonus['attendance_bonus_process']
                            
                            else:
                                attendance_bonus_amount=0
                                attendance_bonus_process = 'amount'
                        else:

                            if late_time == 0 and len(leaves_of_month_date_list) == 0 and total_absent == 0:
                                
                                try:
                                    attendance_bonus=benefites_models.Benefits.objects.get(branch__id=employee.branch.id, designation__id=employee.designation.id, benefit_type__name='attendence_bouns')
                                except:
                                    messages.error(request, f'Please Setup Benefits Setup {employee.designation}')
                                    return HttpResponseRedirect(reverse('salary-sheet-create'))
                                    # return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html')
                                attendance_bonus = global_function.attendance_bonus(attendance_bonus, employee)
                                attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']
                                attendance_bonus_process = attendance_bonus['attendance_bonus_process']
                                
                            else:
                                attendance_bonus_amount=0
                                attendance_bonus_process = 'amount'
                        temp_payable_taka = employee.gross_salary-absent_penalty_amount
                        total_salary=total_salary + attendance_bonus_amount
                        total_basic+=basic
                        total_hr+=house_rent
                        total_food+=food
                        total_medical+=medical
                        total_conveyance+=conveyance
                        total_gross+=employee.gross_salary
                        tax= 0
                        if employee.tax is not None:
                            tax=employee.tax
                        total_payable+= math.floor(total_salary)-tax

                        create_salary_sheet = payroll_models.SalarySheets.objects.create(
                            employee=employee, department=employee.department,
                            designation = employee.designation, mother_organization=employee.mother_organization, sister_organization = employee.sister_organization, branch=employee.branch,total_working_day= total_working_days,total_present_day = total_present_day, weekly_holiday = total_weekend_of_month, general_holiday = total_general_holiday_of_month, cl=leave_dict['CL'], ml=total_ml, ol=leave_dict['OL'], el=leave_dict['EL'],sl=leave_dict['SL'], ul=leave_dict['UL'], basic = basic, house_rent = house_rent, food = food,conveyance=conveyance, medical = medical , gross_salary = employee.gross_salary, absent_day = total_absent, over_time_hours = per_month_over_time, over_time_payable_taka = math.floor(over_time_payable), over_time_rate = over_time_rate,
                            year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = on_which_penalty_permanent, on_which_penalty_provision = on_which_penalty_provision, deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction, before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = 'running',holidays_absent = holidays_absent, attendance_bonus_amount = attendance_bonus_amount,attendance_bonus_process = attendance_bonus_process, late_count = late_count, work_place = employee.work_place,tax=tax,lunch_bill=lunch_bill,punch_status=employee.salary_mode,ml_amount=ml_amount
                        )
                        create_salary_sheet.save()
                        employee_salary_sheet_dict = {
                            'salary_sheet':create_salary_sheet,
                            'payable_taka': math.floor(payable_taka),
                            'deduct': math.floor(absent_penalty_amount+late_amout),
                            'total_salary': math.floor(total_salary)-tax
                        }
                        
                        salary_sheet_list.append(employee_salary_sheet_dict)
                        
                        # except:
                        #     pass
                                        
                    context = {
                        'form': form,
                        'salary_sheet_list':salary_sheet_list,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_payable':total_payable,
                        }
                    messages.success(request, 'Success: Salary Sheet created!!')
                    return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                        
                elif form.cleaned_data['employee'] is not None and form.cleaned_data['employee'].joining_date <= last_date_of_salary_month :        
                    employee=form.cleaned_data['employee']
                    lunch_bill_amount=0
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch__id=branch.id,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        pass
                    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,log_deleted = False)
                    year = int(year)
                    month = int(month)
                    num_days_of_month = global_function.total_day_of_month(year, month)
                    total_month_day=num_days_of_month

                    try:
                        over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True, branch__id = branch.id)
                    except ObjectDoesNotExist:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Input Over Time setup{employee.branch.name_en}')
                        return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    
                    try:
                        total_holiday_of_month_list = global_function.total_holiday_of_month_list(year, month, branch)
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Setup Holidays {employee.branch.name_en}' )
                        return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    
                    total_holiday_of_month = len(total_holiday_of_month_list)
                    
                    # total_holidays_date = []
                    # for holiday in total_holiday_of_month_list:
                    #     total_holidays_date.append(holiday.date)
                    
                    
                    
                    total_working_days = num_days_of_month - len(total_holiday_of_month_list)
                    
                    leaves_of_month_list = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__month=month, from_date__year=year).exclude(leave_type = 'UL')
                    
                    leaves_of_month_date_list = []
                    temp = []
                    for leave in leaves_of_month_list:
                        from_date = leave.from_date
                        to_date = leave.to_date
                        
                        # leaves_of_month_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(from_date,to_date)]
                        temp += [d for d in pandas.date_range(from_date,to_date)]
                    

                    temp_list = []
                        
                    for item in set(temp):
                        if item.month == month:
                            temp_list.append(item)
                        else:
                            continue
                    
                    for item in temp_list:
                        leaves_of_month_date_list.append(item.strftime("%Y-%m-%d"))
                    del temp
                    del temp_list

                    total_holidays_date = []
                    for holiday in total_holiday_of_month_list:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            total_holidays_date.append(holiday)

                    total_holiday_of_month_list = total_holidays_date
                    leave_dict=global_function.salary_leave_calculation(employee, month, year)


                    weekend_holidays_of_month = global_function.total_weekend_of_month(year, month, branch)
                    temp_weekend_holidays_of_month=[]
                    for holiday in weekend_holidays_of_month:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            temp_weekend_holidays_of_month.append(holiday)

                    weekend_holidays_of_month =  temp_weekend_holidays_of_month
                    temp_weekend_holidays_of_month=[]
                    
                    general_holiday_of_month = len(total_holidays_date) - len(weekend_holidays_of_month)



                    # print("len(total_holiday_of_month_list)",len(total_holidays_date),"len(weekend_holidays_of_month)",len(weekend_holidays_of_month))
                    
                    # try:
                    net_payable=0
                    deduction=0
                    benefit_rules=benefites_models.Benefits.objects.filter(designation=employee.designation)
                    for item in benefit_rules:
                        if item.benefit_type.benefit_types =='earning':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable+=conveyance
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable+=medical
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                        elif item.benefit_type.benefit_types =='deductions':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable-=basic
                                deduction+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable-=house_rent
                                deduction+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable-=conveyance
                                deduction+=conveyance
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                                deduction+=food
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable-=medical
                                deduction+=medical

                    holidays_absent = global_function.holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch)
                    total_working_days = total_working_days
                    total_weekend_of_month = len(weekend_holidays_of_month)
                    total_general_holiday_of_month = general_holiday_of_month
                    # per_month_over_time = global_function.per_month_over_time(attendance_logs, total_holidays_date)

                    
                    # total_absent = global_function.total_absent(num_days_of_month,attendance_logs, total_holiday_of_month, leaves_of_month_date_list, total_holiday_of_month_list) # + holidays_absent
                    employee_context = report_global_function.single_employee_attendance_parameters(employee, month, year)
                    total_absent = employee_context['total_absent']
                    per_month_over_time = round(employee_context['total_OT'], 2)
                    salary_ml_total =employee_context['salary_ml_count']
              
                    # print("per_month_over_time",type(per_month_over_time.split('h')[0]))
                    try:
                        gross_without_benefit = employee.gross_salary - food - medical - conveyance
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Sorry Plese Set benefit {employee.designation.name_en}')
                        return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    

                    over_time_payable = 0.0
                    over_time_rate = 0.0
                    if employee.over_time == 'Eligible':
                        over_time_calculation_dict = global_function.over_time_calculation(per_month_over_time, basic, employee.gross_salary, gross_without_benefit, over_time_calculation,employee)
                        over_time_payable = over_time_calculation_dict['overtime_payable']
                        over_time_rate = over_time_calculation_dict['over_time_rate']
                    if employee.lunch_bill =='applicable':
                        lunch_bill=lunch_bill_amount
                    else:
                        lunch_bill=0
                    per_month_before_time_dict = global_function.per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    per_month_before_out_time = per_month_before_time_dict['hour']
                    per_month_before_out_days = per_month_before_time_dict['days']
                    
                    per_month_late_time_dict = global_function.per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    per_month_late_time = per_month_late_time_dict['hour']
                    per_month_late_days = per_month_late_time_dict['days']
                    if employee.emplyment_status == 'running':
                        on_which_penalty = on_which_penalty_permanent
                    elif employee.emplyment_status == 'provision':
                        on_which_penalty = on_which_penalty_provision
                        
                    late_time = (int(per_month_late_time) * 60) + ((per_month_late_time - int(per_month_late_time)) * 100)
                    before_time = (round(per_month_before_out_time) * 60) + int((per_month_before_out_time - round(per_month_before_out_time)) * 100)
                    absent_penalty_amount = global_function.absent_penalty_calculation(num_days_of_month, total_absent, on_which_penalty, employee.gross_salary, gross_without_benefit, basic)
                    
                    total_late_time=late_time+before_time
                    late_penalty_deduction = global_function.late_time_penalty_calculation(late_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_late_days,mercy_days,total_late_time)
                    
                    before_time_penalty_deduction = global_function.before_out_time_penalty_calculation(before_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_before_out_days,mercy_days,total_late_time)
                    # total_present_day = total_working_days - total_absent
                    total_present_day = employee_context['total_present']
                    first_day=datetime.datetime(year, month, 1)
                    last_day=datetime.datetime(year, month, total_month_day)
                    salary_ml=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,leave_type='ML',status='Approved',from_date__lte=first_day.date(), to_date__gte=last_day.date())
                    if salary_ml:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'This Employee Full Month in Matanity')
                        return render(request, 'payroll/salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
                    total_ml=salary_ml_total
                    ml_amount=(employee.gross_salary/total_month_day)*int(total_ml)
                    late_amout=0
                    if late_count == True:
                        late_amout=math.floor(late_penalty_deduction)+math.floor(before_time_penalty_deduction)

                    payable_taka = (employee.gross_salary) - math.floor((absent_penalty_amount+late_amout))
                    # payable_taka = (employee.gross_salary) - (absent_penalty_amount)
                    over_time_payable_taka = over_time_payable
                    tax= 0
                    if employee.tax is not None:
                        tax=employee.tax
                    total_salary = payable_taka + over_time_payable_taka - tax
                    if employee.salary_mode == 'attendance_without':
                        total_salary = employee.gross_salary-tax
                        absent_penalty_amount=0
                        payable_taka=employee.gross_salary
                    
                    if payroll_models.SalarySheets.objects.filter(year=year, month=month,employee__id = employee.id).exists():
                        messages.success(request, 'Success: Sorry This Month SalarySheets Alrady Exist!!')
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request, 'payroll/salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
                    try:
                        benefit_rules=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='attendence_bouns')
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Sorry Plese Set benefit {employee.designation.name_en}')
                        return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)  
                    if benefit_rules.benefit_type.mode == 'with_leave':
                        # if late_time == 0 and total_absent == 0:
                        grace_time=0
                        try:
                            grace_time_obj=grace_time_models.GraceTime.objects.get(branch__id=employee.branch.id)
                            grace_time=grace_time_obj.minute
                        except:
                            pass
                        if late_time <=grace_time:
                            print('scscv')
                            try:
                                attendance_bonus=benefites_models.Benefits.objects.get(branch__id=employee.branch.id, designation__id=employee.designation.id, benefit_type__name='attendence_bouns')
                            except:
                                messages.error(request, f'Please Setup Benefits Setup {employee.designation}')
                                return HttpResponseRedirect(reverse('salary-sheet-create'))
                                # return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html')
                            attendance_bonus = global_function.attendance_bonus(attendance_bonus, employee)
                            if total_absent == 0:
                                print('1')
                                attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']
                            elif total_absent == 1:
                                if attendance_bonus['attendance_bonus_amount']>0:
                                    attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']-100
                                else:
                                    attendance_bonus_amount=0
                            elif total_absent == 2:
                                if attendance_bonus['attendance_bonus_amount']>0:
                                    attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']-200
                                else:
                                    attendance_bonus_amount=0
                            else:
                                attendance_bonus_amount=0
                            attendance_bonus_process = attendance_bonus['attendance_bonus_process']
                        
                        else:
                            attendance_bonus_amount=0
                            attendance_bonus_process = 'amount'
                    else:
                        # print('late_time',late_time)
                        if late_time == 0 and len(leaves_of_month_date_list) == 0 and total_absent == 0:
                            
                            try:
                                attendance_bonus=benefites_models.Benefits.objects.get(branch__id=employee.branch.id, designation__id=employee.designation.id, benefit_type__name='attendence_bouns')
                            except:
                                messages.error(request, f'Please Setup Benefits Setup {employee.designation}')
                                return HttpResponseRedirect(reverse('salary-sheet-create'))
                                # return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html')
                            attendance_bonus = global_function.attendance_bonus(attendance_bonus, employee)
                            attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']
                            attendance_bonus_process = attendance_bonus['attendance_bonus_process']
                            
                        else:
                            attendance_bonus_amount=0
                            attendance_bonus_process = 'amount'

                    create_salary_sheet = payroll_models.SalarySheets.objects.create(
                        employee=employee, department=employee.department, designation = employee.designation, mother_organization=employee.mother_organization, sister_organization = employee.sister_organization, branch=employee.branch,total_working_day= total_working_days,total_present_day = total_present_day, weekly_holiday = total_weekend_of_month, general_holiday = total_general_holiday_of_month, cl=leave_dict['CL'], ml=total_ml, ol=leave_dict['OL'], el=leave_dict['EL'],sl=leave_dict['SL'], ul=leave_dict['UL'], basic = basic, house_rent = house_rent, food = food,conveyance=conveyance, medical = medical , gross_salary = employee.gross_salary, absent_day = total_absent, over_time_hours = per_month_over_time, over_time_payable_taka = over_time_payable, over_time_rate = over_time_rate,
                        year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = on_which_penalty_permanent, on_which_penalty_provision = on_which_penalty_provision, deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction,before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = 'running',holidays_absent = holidays_absent,late_count = late_count, work_place = employee.work_place,tax=tax,lunch_bill=lunch_bill,punch_status=employee.salary_mode,ml_amount=ml_amount,attendance_bonus_amount = attendance_bonus_amount,attendance_bonus_process = attendance_bonus_process,
                    )
                    
                    create_salary_sheet.save()
                    
                    create_salary_sheet = payroll_models.SalarySheets.objects.get(id=create_salary_sheet.id)

                    messages.success(request, 'Salary Sheet Created')
                    context = {
                        'form': form,
                        'payable_taka': payable_taka,
                        'salary_sheet':create_salary_sheet,
                        'total_salary': math.floor(total_salary),
                        'deduct': math.floor(absent_penalty_amount+late_amout),
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        
                        }
                    return render(request, 'payroll/salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
        context = {
            'form': form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            } 
        return render(request, 'payroll/salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html')



@login_required    
def new_employees_salary_sheet_create_view(request):
    
    user_permission_list = has_permissions(request)
    if 'salary_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            form = payroll_forms.MotherAdminNewEmployeeSalarySheetForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
        elif request.user.user_type == 'Sister_Organization_admin':
            form = payroll_forms.SisterAdminNewEmployeeSalarySheetForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = payroll_forms.BranchAdminNewEmployeeSalarySheetForm()
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            form = payroll_forms.SuperUserSalarySheetForm()
            context = {'form': form,'notification':notification}
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = payroll_forms.MotherAdminNewEmployeeSalarySheetForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = payroll_forms.SisterAdminNewEmployeeSalarySheetForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = payroll_forms.BranchAdminNewEmployeeSalarySheetForm(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
                
            elif request.user.is_superuser == True:
                form = payroll_forms.SuperUserNewEmployeeSalarySheetForm(request.POST)
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = branch_models.Branches.objects.filter(sister_organization_id__id = request.user.branch.id)
                try:
                    salary_ruls_obj=salary_rules_models.SalaryRules.objects.get(branch=branch)
                except:
                    messages.warning(request, "Salary rules not found for this branch.")
                    context = {
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'payroll/salary_sheet/new_employee/multiple_salary_sheet_create.html', context)
                year = form.cleaned_data['year']
                month = form.cleaned_data['month']
                department = form.cleaned_data['department']
                # mercy_time = form.cleaned_data['mercy_time']
                # mercy_days = form.cleaned_data['mercy_days']
                # stamp = form.cleaned_data['stamp']
                # late_count = form.cleaned_data['late_count']
                # deduction_process = form.cleaned_data['deduction_process']
                mercy_time = salary_ruls_obj.grace_period_time
                mercy_days = salary_ruls_obj.grace_period_day
                stamp = salary_ruls_obj.stamp
                # on_which_penalty_permanent = salary_ruls_obj.on_which_penalty_permanent
                # on_which_penalty_provision = salary_ruls_obj.on_which_penalty_provision
                deduction_process = salary_ruls_obj.deduction_process
                late_count = salary_ruls_obj.time_based_remuneration

                    
                year = int(year)
                month = int(month)
                num_days_of_month = global_function.total_day_of_month(year, month)

                try:
                    over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True, branch__id = branch.id)
                except ObjectDoesNotExist:
                    context = {
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    messages.error(request, f'Please Input Over Time setup{employee.branch.name_en}')
                    return render(request, 'payroll/salary_sheet/new_employee/multiple_salary_sheet_create.html', context)

                
                employees=employee_models.Employees.objects.filter(department__id=department.id, joining_date__month=month, joining_date__year=year, emplyment_status = 'running').exclude(salary_mode='manual_salary')
                salary_sheet_list = []
                
                for employee in employees:
                    ###print('test salary',employee)
                    lunch_bill_amount=0
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch=branch,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        lunch_bill_amount=0
                    total_present_day=0
                    total_weekend_of_month=0
                    total_general_holiday_of_month=0
                    basic=0
                    house_rent=0
                    food = 0
                    conveyance=0
                    medical=0 
                    total_absent=0
                    per_month_over_time = 0
                    over_time_payable = 0
                    over_time_rate = 0
                    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,log_deleted = False)
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch=branch,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        lunch_bill_amount=0
                    try:
                        total_holiday_of_month_list = global_function.new_employee_total_holiday_of_month_list(year, month, branch, employee)
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Setup Holidays {employee.branch.name_en}')
                        return render(request, 'payroll/salary_sheet/new_employee/multiple_salary_sheet_create.html', context)
                    
                    total_holidays_date = []
                    for holiday in total_holiday_of_month_list:
                        total_holidays_date.append(holiday.date)
                        
                    len_of_holiday_month = len(total_holiday_of_month_list)
                    total_str_holidays_date=[]
                    for item in total_holiday_of_month_list:
                        total_str_holidays_date.append(str(item))
                    leaves_of_month_list = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__month=month, from_date__year=year).exclude(leave_type = 'UL')
                                    
                    leaves_of_month_date_list = []
                    temp =[]
                    for leave in leaves_of_month_list:
                        from_date = leave.from_date
                        to_date = leave.to_date
                        
                        # leaves_of_month_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(from_date,to_date)]
                        temp += [d for d in pandas.date_range(from_date,to_date)]


                    temp_list = []
                        
                    for item in set(temp):
                        if item.month == month:
                            temp_list.append(item)
                        else:
                            continue
                    
                    for item in temp_list:
                        leaves_of_month_date_list.append(item.strftime("%Y-%m-%d"))

                    del temp
                    del temp_list

                    total_holidays_date = [] 
                       

                    # for item in total_holiday_of_month_list:
                    #     print(item.date)                 
                    
                    for holiday in total_holiday_of_month_list:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            total_holidays_date.append(holiday)

                    total_holiday_of_month_list = total_holidays_date
                    
                    leave_dict=global_function.salary_leave_calculation(employee, month, year)


                    weekend_holidays_of_month = global_function.total_weekend_of_month(year, month, branch)
                    temp_weekend_holidays_of_month=[]
                    for holiday in weekend_holidays_of_month:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            temp_weekend_holidays_of_month.append(holiday)

                    weekend_holidays_of_month =  temp_weekend_holidays_of_month
                    temp_weekend_holidays_of_month=[]
                    
                    general_holiday_of_month = len(total_holidays_date) - len(weekend_holidays_of_month)
                    general_holiday_of_month = len(total_holidays_date) - len(weekend_holidays_of_month)
                    holiday_leave_day_list_in_month_list=[item for item in total_str_holidays_date if item not in leaves_of_month_date_list ]
                    total_holiday_of_month = len(holiday_leave_day_list_in_month_list)
                    try:
                        leave_dict=global_function.salary_leave_calculation(employee, month, year)
                    except ValueError:
                        context = {
                            'form': form,
                            'salary_sheet_list':salary_sheet_list,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                            }
                        messages.error(request, 'Success: Please Input benifits!!')
                        return render(request, 'payroll/salary_sheet/multiple_salary_sheet_create.html', context)
                    # try:
                    net_payable=0
                    deduction=0
                    benefit_rules=benefites_models.Benefits.objects.filter(designation=employee.designation)
                    for item in benefit_rules:
                        if item.benefit_type.benefit_types =='earning':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable+=conveyance
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable+=medical
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                        elif item.benefit_type.benefit_types =='deductions':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable-=basic
                                deduction+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable-=house_rent
                                deduction+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable-=conveyance
                                deduction+=conveyance
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                                deduction+=food
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable-=medical
                                deduction+=medical
                    try:
                        holidays_absent = global_function.holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch)
                        # ###print('holidays_absent',holidays_absent)
                    except:
                        pass
                    total_weekend_of_month = global_function.new_employee_total_weekend_of_month(year, month, branch, employee)
                    
                    # total_general_holiday_of_month = global_function.total_general_holiday_of_month(year,month)
                    
                    total_general_holiday_of_month = len_of_holiday_month - len(total_weekend_of_month)
                    
                    # per_month_over_time = global_function.per_month_over_time(attendance_logs, total_holidays_date)
                    
                    
                    total_working_days = global_function.total_working_days(num_days_of_month,len_of_holiday_month)
                    
                    
                    # total_absent = global_function.new_employee_total_absent(employee,attendance_logs, leaves_of_month_date_list, total_holidays_date, num_days_of_month)+holidays_absent
                    employee_context = report_global_function.single_employee_attendance_parameters(employee, month, year)
                    total_absent = employee_context['total_absent']
                    per_month_over_time = employee_context['total_OT']
                    joining_date_before_absent = global_function.joining_date_before_absent(year,month,employee)
                    ###print('joining_date_before_absent',joining_date_before_absent)
                    regular_absent = total_absent - joining_date_before_absent
                    # regular_absent = 0
                    ###print('regular_absent',regular_absent)
                    try:
                        gross_without_benefit = employee.gross_salary - food - medical - conveyance
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Sorry Plese Set benefit {employee.designation.name_en}')
                        return render(request, 'payroll/salary_sheet/new_employee/multiple_salary_sheet_create.html', context)
                    

                    over_time_payable = 0.0
                    over_time_rate = 0.0
                    
                    if employee.lunch_bill == 'applicable':
                        lunch_bill=lunch_bill_amount
                    else:
                        lunch_bill=0
                    
                    if employee.over_time == 'Eligible':
                        over_time_calculation_dict = global_function.over_time_calculation(per_month_over_time, basic, employee.gross_salary, gross_without_benefit, over_time_calculation,employee)
                        over_time_payable = over_time_calculation_dict['overtime_payable']
                        over_time_rate = over_time_calculation_dict['over_time_rate']
                    if employee.lunch_bill =='applicable':
                        lunch_bill=lunch_bill_amount
                    else:
                        lunch_bill=0
                    per_month_before_time_dict = global_function.per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    per_month_before_out_time = per_month_before_time_dict['hour']
                    per_month_before_out_days = per_month_before_time_dict['days']
                    
                    
                    
                    per_month_late_time_dict = global_function.per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    
                    per_month_late_time = per_month_late_time_dict['hour']
                    per_month_late_days = per_month_late_time_dict['days']

                        
                    late_time = (int(per_month_late_time) * 60) + ((per_month_late_time - int(per_month_late_time)) * 100)
                    before_time = (round(per_month_before_out_time) * 60) + int((per_month_before_out_time - round(per_month_before_out_time)) * 100)
                    
                    absent_penalty_amount_new_employee = global_function.absent_penalty_new_employee_calculation(year, month, joining_date_before_absent, employee.gross_salary)
                    regular_absent_penalty_amount = global_function.new_employee_absent_penalty_calculation_basic(year, month, regular_absent, basic)
                    absent_penalty_amount = regular_absent_penalty_amount+absent_penalty_amount_new_employee
                    total_late_time=late_time+before_time

                    late_penalty_deduction = global_function.late_time_penalty_calculation(late_time, mercy_time, 'basic', deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_late_days,mercy_days,total_late_time)

                    before_time_penalty_deduction = global_function.before_out_time_penalty_calculation(before_time, mercy_time, 'basic', deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_before_out_days,mercy_days,total_late_time)


                    # total_present_day = global_function.new_employee_total_present(attendance_logs,leaves_of_month_date_list,total_holidays_date)
                    total_present_day = employee_context['total_present']

                    
                    total_salary = (employee.gross_salary) - (absent_penalty_amount)
                    
                    previous_absent = joining_date_before_absent
                    joing_after_absent = total_absent - joining_date_before_absent
                    late_amout=0
                    if late_count == True:
                        late_amout=math.floor(late_penalty_deduction)+math.floor(before_time_penalty_deduction)
                    payable_taka = (employee.gross_salary) - math.floor((absent_penalty_amount+late_amout))
                    over_time_payable_taka = over_time_payable
                    tax= 0
                    if employee.tax is not None:
                        tax=employee.tax
                    total_salary = payable_taka + over_time_payable_taka - tax
                    if payroll_models.SalarySheets.objects.filter(year=year, month=month, employee__id = employee.id).exists():
                        messages.error(request, f'Error:{employee.name_en} Sorry This Month SalarySheets Alrady Exist!!')
                        continue
                    benefit_rules=benefites_models.Benefits.objects.get(designation=employee.designation,benefit_type__name='attendence_bouns')
                    if benefit_rules.benefit_type.mode == 'with_leave':
                        if previous_absent == 0:
                            grace_time=0
                            try:
                                grace_time_obj=grace_time_models.GraceTime.objects.get(branch__id=employee.branch.id)
                                grace_time=grace_time_obj.minute
                            except:
                                pass
                            if late_time <=grace_time:
                                try:
                                    attendance_bonus=benefites_models.Benefits.objects.get(branch__id=employee.branch.id, designation__id=employee.designation.id, benefit_type__name='attendence_bouns')
                                except:
                                    messages.error(request, f'Please Setup Benefits Setup {employee.designation}')
                                    return HttpResponseRedirect(reverse('salary-sheet-create'))
                                    # return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html')
                                attendance_bonus = global_function.attendance_bonus(attendance_bonus, employee)
                                if total_absent == 0:
                                    attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']
                                elif total_absent == 1:
                                    if attendance_bonus['attendance_bonus_amount']>0:
                                        attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']-100
                                    else:
                                        attendance_bonus_amount=0
                                elif total_absent == 2:
                                    if attendance_bonus['attendance_bonus_amount']>0:
                                        attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']-200
                                    else:
                                        attendance_bonus_amount=0
                                else:
                                    attendance_bonus_amount=0
                                attendance_bonus_process = attendance_bonus['attendance_bonus_process']
                            
                            else:
                                attendance_bonus_amount=0
                                attendance_bonus_process = 'amount'
                        else:
                            attendance_bonus_amount=0
                            attendance_bonus_process = 'amount'
                    else:
                        attendance_bonus_amount=0
                        attendance_bonus_process = 'amount'
                    create_salary_sheet = payroll_models.SalarySheets.objects.create(
                        employee=employee, department=employee.department, designation=employee.designation, mother_organization=employee.mother_organization, sister_organization = employee.sister_organization, branch=employee.branch,total_working_day= total_working_days,total_present_day = total_present_day, weekly_holiday = len(holiday_leave_day_list_in_month_list), general_holiday = total_general_holiday_of_month, cl=leave_dict['CL'], ml=leave_dict['ML'], ol=leave_dict['OL'], el=leave_dict['EL'],sl=leave_dict['SL'], ul=leave_dict['UL'], basic = basic, house_rent = house_rent, food = food,conveyance=conveyance, medical = medical , gross_salary = employee.gross_salary, absent_day = total_absent, over_time_hours = per_month_over_time, over_time_payable_taka = math.floor(over_time_payable), over_time_rate = over_time_rate,

                        year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = 'gross', on_which_penalty_provision = 'gross', deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction,before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = 'new employee',holidays_absent = holidays_absent, late_count = late_count, work_place = employee.work_place,tax=tax,lunch_bill=lunch_bill,punch_status=employee.salary_mode,attendance_bonus_amount = attendance_bonus_amount,attendance_bonus_process = attendance_bonus_process

                        #year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = 'gross', on_which_penalty_provision = 'gross', deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction,before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = 'new employee',holidays_absent = holidays_absent, late_count = late_count, work_place = employee.work_place,tax=employee.tax, lunch_bill = lunch_bill

                        
                    )

                    employee_salary_sheet_dict = {
                            'salary_sheet':create_salary_sheet,
                            'payable_taka':  math.floor(payable_taka),
                            'deduct':math.floor((absent_penalty_amount+late_amout)),
                            'total_salary': math.floor(total_salary),
                            'previous_absent': previous_absent,
                            'joing_after_absent': joing_after_absent
                        }
                        
                    salary_sheet_list.append(employee_salary_sheet_dict)

                
                create_salary_sheet = payroll_models.SalarySheets.objects.filter(month=month, year=year)
                context = {
                    'form': form,
                    'salary_sheet_list':salary_sheet_list,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    
                    }
                messages.success(request, 'Success: Salary Sheet created!!')
                return render(request, 'payroll/salary_sheet/new_employee/multiple_salary_sheet_create.html', context)

        context = {
            'form': form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            } 
        return render(request, 'payroll/salary_sheet/new_employee/multiple_salary_sheet_create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required    
def leftee_employees_salary_sheet_create_view(request):
    user_permission_list = has_permissions(request)
    if 'salary_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            form = payroll_forms.MotherAdminNewEmployeeSalarySheetForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
        elif request.user.user_type == 'Sister_Organization_admin':
            form = payroll_forms.SisterAdminNewEmployeeSalarySheetForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = payroll_forms.BranchAdminNewEmployeeSalarySheetForm()
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            form = payroll_forms.SuperUserSalarySheetForm()
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = payroll_forms.MotherAdminNewEmployeeSalarySheetForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = payroll_forms.SisterAdminNewEmployeeSalarySheetForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = payroll_forms.BranchAdminNewEmployeeSalarySheetForm(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
                
            elif request.user.is_superuser == True:
                form = payroll_forms.SuperUserNewEmployeeSalarySheetForm(request.POST)
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = branch_models.Branches.objects.filter(sister_organization_id__id = request.user.sister_organization.id)
                try:
                    salary_ruls_obj=salary_rules_models.SalaryRules.objects.get(branch=branch)
                except:
                    messages.warning(request, "Salary rules not found for this branch.")
                    context = {
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'payroll/salary_sheet/leftee_employee/multiple_salary_sheet_create.html', context)
                year = form.cleaned_data['year']
                month = form.cleaned_data['month']
                department = form.cleaned_data['department']
                mercy_time = salary_ruls_obj.grace_period_time
                mercy_days = salary_ruls_obj.grace_period_day
                stamp = salary_ruls_obj.stamp
                # on_which_penalty_permanent = salary_ruls_obj.on_which_penalty_permanent
                # on_which_penalty_provision = salary_ruls_obj.on_which_penalty_provision
                deduction_process = salary_ruls_obj.deduction_process
                late_count = salary_ruls_obj.time_based_remuneration
                # mercy_time = form.cleaned_data['mercy_time']
                # mercy_days = form.cleaned_data['mercy_days']
                # stamp = form.cleaned_data['stamp']
                # deduction_process = form.cleaned_data['deduction_process']
                # late_count = form.cleaned_data['late_count']
                
                    
                year = int(year)
                month = int(month)
                num_days_of_month = global_function.total_day_of_month(year, month)
                first_date=test_date(int(year),int(month),1)   
                last_day = calendar.monthrange(year, month)[1]  # returns (weekday, number_of_days)
                last_date_of_salary_month = date(year, month, last_day)   
                #print('inputa_date',input_date)             
                # try:
                over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True, branch__id = branch.id)
                # except:
                # context = {
                #     'form': form,
                #     'notification':notification
                # }
                # messages.error(request, f'Please Input Over Time setup{employee.branch.name_en}')
                # return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                
                leftees=employee_models.LefteeSheet.objects.filter(department__id=department.id, leftee_date__month=month, leftee_date__year=year).exclude(employee__salary_mode='manual_salary').exclude(employee__joining_date__gt=last_date_of_salary_month)
                
                salary_sheet_list = []
                for leftee in leftees:
                    employee = leftee.employee
                    branch = leftee.branch
                    total_present_day=0
                    total_weekend_of_month=0
                    total_general_holiday_of_month=0
                    basic=0
                    house_rent=0
                    food = 0
                    conveyance=0
                    medical=0 
                    total_absent=0
                    per_month_over_time = 0
                    over_time_payable = 0
                    over_time_rate = 0
                    
                    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,log_deleted = False,date__gt = employee.joining_date, date__lt = leftee.leftee_date)
                    total_holiday_of_month_list = global_function.leftee_employee_total_holiday_of_month_list(year, month, branch, employee,leftee)


                    leaves_of_month_list = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__lt=leftee.leftee_date, from_date__year=year,from_date__gt = employee.joining_date).exclude(leave_type = 'UL')
                    leaves_of_month_date_list = []
                    temp= []
                    for leave in leaves_of_month_list:
                        from_date = leave.from_date
                        to_date = leave.to_date
                        
                        # leaves_of_month_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(from_date,to_date)]
                        temp += [d for d in pandas.date_range(from_date,to_date)]

                    temp_list = []
                        
                    for item in set(temp):
                        if item.month == month:
                            temp_list.append(item)
                        else:
                            continue
                    
                    for item in temp_list:
                        leaves_of_month_date_list.append(item.strftime("%Y-%m-%d"))

                    del temp
                    del temp_list
                    
                    total_holidays_date = []
                    for holiday in total_holiday_of_month_list:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            total_holidays_date.append(holiday.date)
                    len_of_holiday_month = len(total_holidays_date)
                    leave_dict=global_function.salary_leave_calculation(employee, month, year)                   
                    net_payable=0
                    deduction=0
                    benefit_rules=benefites_models.Benefits.objects.filter(designation=leftee.employee.designation)
                    
                    for item in benefit_rules:
                        if item.benefit_type.benefit_types =='earning':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(leftee.employee)
                                basic=round(basic)
                                net_payable+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(leftee.employee)
                                house_rent=round(house_rent)
                                net_payable+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(leftee.employee)
                                conveyance=round(conveyance)
                                net_payable+=conveyance
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(leftee.employee)
                                medical=round(medical)
                                net_payable+=medical
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(leftee.employee)
                                food=round(food)
                                net_payable+=food
                        elif item.benefit_type.benefit_types =='deductions':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(leftee.employee)
                                basic=round(basic)
                                net_payable-=basic
                                deduction+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(leftee.employee)
                                house_rent=round(house_rent)
                                net_payable-=house_rent
                                deduction+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(leftee.employee)
                                conveyance=round(conveyance)
                                net_payable-=conveyance
                                deduction+=conveyance
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(leftee.employee)
                                food=round(food)
                                net_payable+=food
                                deduction+=food
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(leftee.employee)
                                medical=round(medical)
                                net_payable-=medical
                                deduction+=medical
                    
                    holidays_absent = global_function.holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch)
                 
                    total_weekend_of_month = global_function.leftee_employee_total_weekend_of_month(year, month, branch, employee,leftee,leaves_of_month_date_list)

                    total_general_holiday_of_month = len_of_holiday_month - (total_weekend_of_month)
                    
                    # per_month_over_time = global_function.per_month_over_time(attendance_logs, total_holidays_date)
                    
                    
                    total_working_days = global_function.total_working_days(num_days_of_month,len_of_holiday_month)
                    
                    
                    # total_absent = global_function.new_employee_total_absent(employee,attendance_logs, leaves_of_month_date_list, total_holidays_date, num_days_of_month) + holidays_absent
                    employee_context = report_global_function.single_employee_attendance_parameters(employee, month, year)
                    total_absent = employee_context['total_absent']
                    per_month_over_time = employee_context['total_OT']
                    

                    ###print("total_absent", total_absent)
                    joining_date_before_absent=0
                    if leftee.employee.joining_date.month==month and leftee.employee.joining_date.year==year:
                        joining_date_before_absent = global_function.joining_date_before_absent(year,month,employee)

                    leftee_date_after_absent = global_function.leftee_date_after_absent(year,month,leftee)
                    leftee_date_after_absent=leftee_date_after_absent+joining_date_before_absent
                    # ###print("leftee_date_after_absent",leftee_date_after_absent)
                    regular_absent = total_absent - leftee_date_after_absent
                    # regular_absent = 0
                    gross_without_benefit = leftee.employee.gross_salary - food - medical - conveyance
                    

                    over_time_payable = 0.0
                    over_time_rate = 0.0
                    
                    if leftee.employee.over_time == 'Eligible':
                        over_time_calculation_dict = global_function.over_time_calculation( per_month_over_time, basic, employee.gross_salary, gross_without_benefit, over_time_calculation,employee)
                        over_time_payable = over_time_calculation_dict['overtime_payable']
                        over_time_rate = over_time_calculation_dict['over_time_rate']
                    
                    
                    per_month_before_time_dict = global_function.per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    per_month_before_out_time = per_month_before_time_dict['hour']
                    per_month_before_out_days = per_month_before_time_dict['days']
                    # print('attendance_logs',attendance_logs)
                    per_month_late_time_dict = global_function.per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    per_month_late_time = per_month_late_time_dict['hour']
                    per_month_late_days = per_month_late_time_dict['days']

                        
                    late_time = (int(per_month_late_time) * 60) + ((per_month_late_time - int(per_month_late_time)) * 100)
                    before_time = (round(per_month_before_out_time) * 60) + int((per_month_before_out_time - round(per_month_before_out_time)) * 100)
                    
                    absent_penalty_amount_new_employee = global_function.absent_penalty_leftee_employee_calculation(year, month, leftee_date_after_absent, leftee.employee.gross_salary)
                    regular_absent_penalty_amount = global_function.leftee_employee_absent_penalty_calculation_basic(year, month, regular_absent, basic)
                    absent_penalty_amount = regular_absent_penalty_amount+absent_penalty_amount_new_employee
                    
                    total_late_time=late_time+before_time
                    late_penalty_deduction = global_function.late_time_penalty_calculation(late_time, mercy_time, 'basic', deduction_process, basic, leftee.employee.gross_salary, gross_without_benefit, leftee.employee.shift_name, per_month_late_days,mercy_days,total_late_time)

                    before_time_penalty_deduction = global_function.before_out_time_penalty_calculation(before_time, mercy_time, 'basic', deduction_process, basic, leftee.employee.gross_salary, gross_without_benefit, leftee.employee.shift_name, per_month_before_out_days,mercy_days,total_late_time)
                    
                    # total_present_day = global_function.total_present(attendance_logs, leaves_of_month_date_list, total_holidays_date)
                    total_present_day = employee_context['total_present']

                   
                    late_amout=0
                    if late_count == True:
                        late_amout=math.floor(late_penalty_deduction)+math.floor(before_time_penalty_deduction)

                    # payable_taka =
                    # total_salary = (leftee.employee.gross_salary) - (absent_penalty_amount)
                    
                    general_absent = leftee_date_after_absent
                    ####print("leftee_date_after_absent",leftee_date_after_absent)
                    left_after_absent = total_absent - leftee_date_after_absent
                    ###print("left_after_absent",left_after_absent)
                    
                    payable_taka = (leftee.employee.gross_salary) - math.floor((absent_penalty_amount+late_amout))
                    over_time_payable_taka = over_time_payable
                    tax= 0
                    if employee.tax is not None:
                        tax=employee.tax
                    total_salary = payable_taka + over_time_payable_taka - tax
                    
                    if payroll_models.SalarySheets.objects.filter(year=year, month=month, employee__id=leftee.employee.id).exists():
                        messages.error(request, 'Error: Sorry This Month SalarySheets Alrady Exist!!')
                        continue
                    if leftee.leftee_date.date() == first_date.date():
                        print('as')
                    else: 
                        create_salary_sheet = payroll_models.SalarySheets.objects.create(
                            employee=leftee.employee, department=leftee.department, designation=leftee.designation, mother_organization=leftee.mother_organization, sister_organization = leftee.sister_organization, branch=leftee.branch,total_working_day= total_working_days,total_present_day = total_present_day, weekly_holiday = (total_weekend_of_month), general_holiday = total_general_holiday_of_month, cl=leave_dict['CL'], ml=leave_dict['ML'], ol=leave_dict['OL'], el=leave_dict['EL'],sl=leave_dict['SL'], ul=leave_dict['UL'], basic = basic, house_rent = house_rent, food = food,conveyance=conveyance, medical = medical , gross_salary = leftee.employee.gross_salary, absent_day = total_absent, over_time_hours = per_month_over_time,over_time_payable_taka = math.floor(over_time_payable), over_time_rate = over_time_rate,
                            year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = 'gross', on_which_penalty_provision = 'gross', deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction,before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = leftee.employee.emplyment_status,holidays_absent = holidays_absent,late_count = late_count,work_place = employee.work_place,tax=tax,punch_status=employee.salary_mode
                        )
                    
                        # create_salary_sheet.save()
                        employee_salary_sheet_dict = {
                            'salary_sheet':create_salary_sheet,
                            'payable_taka': math.floor(payable_taka),
                            'deduct':math.floor((absent_penalty_amount+late_amout)),
                            'total_salary': math.floor(total_salary),
                            'left_after_absent': left_after_absent,
                            'general_absent': general_absent
                        }
                            
                        salary_sheet_list.append(employee_salary_sheet_dict)
                        
                    
                        # messages.success(request, 'Success: Mercy Time created!!')
                        # return HttpResponseRedirect(reverse('salary-sheet-create'))
                        
                    # except:
                    #     pass
                
                create_salary_sheet = payroll_models.SalarySheets.objects.filter(month=month, year=year)
                context = {
                    'form': form,
                    'notification':notification,
                    'salary_sheet_list':salary_sheet_list,
                    'user_permission_list': user_permission_list,
                    }
                messages.success(request, 'Success: Salary Sheet created!!')
                return render(request, 'payroll/salary_sheet/leftee_employee/multiple_salary_sheet_create.html', context)

                            
        context = {
            'form': form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            } 
        return render(request, 'payroll/salary_sheet/leftee_employee/multiple_salary_sheet_create.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required
def salary_sheet_index_view(request):
    print("This view is calling")
    user_permission_list = has_permissions(request)
    # 'salary_sheet_index' in user_permission_list
    if  request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True or request.user.user_type == 'Branch':
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSingleIndexForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSingleIndexForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.user_type == 'Branch':
            search_form = global_forms.BranchAdminSingleIndexForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchSingleIndexForms()
            month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':
            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSingleIndexForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleIndexForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.user_type == 'Branch':
                search_form = global_forms.BranchAdminSingleIndexForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchSingleIndexForms(request.POST)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if search_form.is_valid() and month_wise_form.is_valid():
                
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                employee = search_form.cleaned_data['employee']
                month = month_wise_form.cleaned_data['month']
                year = month_wise_form.cleaned_data['year']

                if branch is not None and department is not None and designation is not None and employee is not None:
                    if request.user.is_superuser == True:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, employee=employee.id, year=year, month=month).order_by('-id')
                    else:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, employee=employee.id, year=year, month=month,salary_submitted=False).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': payable_taka,
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary': (payable_taka + over_time_payable_taka) - salary_sheet.stamp 
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'branch': branch,
                        'notification':notification,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/salary_sheet/index/index.html', context)
                
                if branch is not None and department is not None and designation is not None and employee is None:
                    if request.user.is_superuser == True:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id = designation.id, year=year, month=month).order_by('-id')
                    else:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id = designation.id, year=year, month=month,salary_submitted=False).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary':math.floor( (payable_taka + over_time_payable_taka) - salary_sheet.stamp )
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'notification':notification,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/salary_sheet/index/index.html', context)
                
                if branch is not None and department is not None and designation is None and employee is None:
                    if request.user.is_superuser == True:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month).order_by('-id')
                    else:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month,salary_submitted=False).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka': math.floor(over_time_payable_taka),
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp )
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'branch': branch,
                        'notification':notification,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/salary_sheet/index/index.html', context)
        
                if branch is not None and department is None and designation is None and employee is None:
                    print("This view is calling")
                    if request.user.is_superuser == True:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month).order_by('-id')
                    else:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month,salary_submitted=False).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp )
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'branch': branch,
                        'notification':notification,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/salary_sheet/index/index.html', context)

            
        context = {
            'search_form': search_form,
            'month_wise_form':month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'payroll/salary_sheet/index/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def salary_sheet_submission_index_view(request):
    print("This view is calling")
    user_permission_list = has_permissions(request)
    # 'salary_sheet_index' in user_permission_list
    if  request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True or request.user.user_type == 'Branch':
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSingleIndexForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSingleIndexForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.user_type == 'Branch':
            search_form = global_forms.BranchAdminSingleIndexForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchSingleIndexForms()
            month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':
            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSingleIndexForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleIndexForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.user_type == 'Branch':
                search_form = global_forms.BranchAdminSingleIndexForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchSingleIndexForms(request.POST)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if search_form.is_valid() and month_wise_form.is_valid():
                
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                employee = search_form.cleaned_data['employee']
                month = month_wise_form.cleaned_data['month']
                year = month_wise_form.cleaned_data['year']

                if branch is not None and department is not None and designation is not None and employee is not None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, employee=employee.id, year=year, month=month,salary_submitted=False).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': payable_taka,
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary': (payable_taka + over_time_payable_taka) - salary_sheet.stamp 
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'branch': branch,
                        'notification':notification,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/salary_sheet/index/submission_index.html', context)
                
                if branch is not None and department is not None and designation is not None and employee is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id = designation.id, year=year, month=month,salary_submitted=False).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary':math.floor( (payable_taka + over_time_payable_taka) - salary_sheet.stamp )
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'notification':notification,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/salary_sheet/index/submission_index.html', context)
                
                if branch is not None and department is not None and designation is None and employee is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month,salary_submitted=False).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka': math.floor(over_time_payable_taka),
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp )
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'branch': branch,
                        'notification':notification,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/salary_sheet/index/submission_index.html', context)
        
                if branch is not None and department is None and designation is None and employee is None:
                
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month,salary_submitted=False).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp )
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'branch': branch,
                        'notification':notification,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/salary_sheet/index/submission_index.html', context)

            
        context = {
            'search_form': search_form,
            'month_wise_form':month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'payroll/salary_sheet/index/submission_index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
@login_required
def salary_sheet_delete_view(request):
    user_permission_list = has_permissions(request)
    if 'salary_sheet_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            salary_sheets = request.POST.getlist('delete_salary_sheet')
            for salary_sheet in salary_sheets:
                selected_salary_sheet = get_object_or_404(payroll_models.SalarySheets, id = int(salary_sheet))
                payroll_models.DeleteSalarySheets.objects.create(employee=selected_salary_sheet.employee, department=selected_salary_sheet.department,designation = selected_salary_sheet.designation, mother_organization=selected_salary_sheet.mother_organization, sister_organization = selected_salary_sheet.sister_organization, branch=selected_salary_sheet.branch,total_working_day= selected_salary_sheet.total_working_day,total_present_day = selected_salary_sheet.total_present_day, weekly_holiday = selected_salary_sheet.weekly_holiday, general_holiday = selected_salary_sheet.general_holiday, cl=selected_salary_sheet.cl, ml=selected_salary_sheet.ml, ol=selected_salary_sheet.ol, el=selected_salary_sheet.el,sl=selected_salary_sheet.sl, ul=selected_salary_sheet.ul, basic = selected_salary_sheet.basic, house_rent = selected_salary_sheet.house_rent, food = selected_salary_sheet.food,conveyance=selected_salary_sheet.conveyance, medical = selected_salary_sheet.medical , gross_salary = selected_salary_sheet.gross_salary, absent_day = selected_salary_sheet.absent_day, over_time_hours = selected_salary_sheet.over_time_hours, over_time_payable_taka = math.floor(selected_salary_sheet.over_time_payable_taka), over_time_rate = selected_salary_sheet.over_time_rate,year=selected_salary_sheet.year, month=selected_salary_sheet.month, mercy_time = selected_salary_sheet.mercy_time, mercy_days=selected_salary_sheet.mercy_days, stamp = selected_salary_sheet.stamp, on_which_penalty_permanent = selected_salary_sheet.on_which_penalty_permanent, on_which_penalty_provision = selected_salary_sheet.on_which_penalty_provision, deduction_process = selected_salary_sheet.deduction_process, late_penalty_amount = selected_salary_sheet.late_penalty_amount, before_penalty_amount = selected_salary_sheet.before_penalty_amount, absent_penalty_amount = selected_salary_sheet.absent_penalty_amount, late_time = selected_salary_sheet.late_time, employee_type = selected_salary_sheet.employee_type,holidays_absent = selected_salary_sheet.holidays_absent, attendance_bonus_amount = selected_salary_sheet.attendance_bonus_amount,attendance_bonus_process = selected_salary_sheet.attendance_bonus_process, late_count = selected_salary_sheet.late_count, work_place = selected_salary_sheet.work_place,tax=selected_salary_sheet.tax,lunch_bill=selected_salary_sheet.lunch_bill,punch_status=selected_salary_sheet.punch_status)   
                selected_salary_sheet.delete()
            messages.success(request, 'Salary Sheet is Deleted')
            return redirect('salary-sheet-index')
        except ValueError:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('salary-sheet-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html')
@login_required
def salary_sheet_submission_view(request):
    user_permission_list = has_permissions(request)
    try:
        salary_sheets = request.POST.getlist('delete_salary_sheet')
        for salary_sheet in salary_sheets:
            selected_salary_sheet = payroll_models.SalarySheets.objects.filter(id = int(salary_sheet)).update(salary_submitted=True)  
        messages.success(request, 'Salary Sheet is Submission')
        return redirect('submission_salary-sheet-index')
    except ValueError:
        messages.error(request, 'Submission is not possible')
        return HttpResponseRedirect(reverse('submission_salary-sheet-index'))
 

@login_required
def salary_sheet_load_employee(request):
    department_id = request.GET.get('departmentID')
    employee = employee_models.Employees.objects.filter(department__id=department_id, emplyment_status='running').order_by('name_en')
    return render(request, 'payroll/salary_sheet/load_employee.html', {'employee': employee})



def salary_sheet_load_leftee_employee(request, month, year):
    department_id = request.GET.get('departmentID')
    employee = employee_models.LefteeSheet.objects.filter(department__id=department_id.id, leftee_date__month=month, leftee_date__year=year)
    return render(request, 'payroll/salary_sheet/load_employee.html', {'employee': employee})




# new code for manual salary



@login_required    
def manual_salary_sheet_create_view(request):
    user_permission_list = has_permissions(request)
    if 'salary_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            form = payroll_forms.MotherAdminSalarySheetForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
        elif request.user.user_type == 'Sister_Organization_admin':
            form = payroll_forms.SisterAdminManualSalarySheetForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = payroll_forms.BranchAdminManualSalarySheetForm()
            form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
        elif request.user.is_superuser == True:
            form = payroll_forms.SuperUserSalarySheetForm()
            context = {'form': form, 'notification':notification}
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = payroll_forms.MotherAdminSalarySheetForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = payroll_forms.SisterAdminManualSalarySheetForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = payroll_forms.BranchAdminManualSalarySheetForm(request.POST)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
                
                
            elif request.user.is_superuser == True:
                form = payroll_forms.SuperUserSalarySheetForm(request.POST)
                
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                    
                mercy_time = 0
                mercy_days = 0
                stamp = form.cleaned_data['stamp']
                on_which_penalty_permanent = form.cleaned_data['on_which_penalty_permanent']
                on_which_penalty_provision = form.cleaned_data['on_which_penalty_provision']
                deduction_process = form.cleaned_data['deduction_process']
                year = form.cleaned_data['year']
                month = form.cleaned_data['month']
                late_count=False
                year = int(year)
                month = int(month)
                employeeId=form.cleaned_data['employee']
                # today=datetime.date.today()
                # current_month=today.month
                employee_salary_mode=employee_models.Employees.objects.filter(id=employeeId.id,salary_mode='manual_salary')
                if len(employee_salary_mode)==0:
                    context = {
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    messages.error(request, f'This Employee ineligible for manual salary')
                    return render(request, 'payroll/manual_salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
                else:        
                    employee=form.cleaned_data['employee']
                    
                    ###print('EMployee',employee)
                    # attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,log_deleted = False)
                    year = int(year)
                    month = int(month)
                    num_days_of_month = global_function.total_day_of_month(year, month)
                    

                    try:
                        over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True, branch__id = branch.id)
                    except ObjectDoesNotExist:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Input Over Time setup{employee.branch.name_en}')
                        return render(request, 'payroll/manual_salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
                    
                    try:
                        total_holiday_of_month_list = global_function.total_holiday_of_month_list(year, month, branch)
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Setup Holidays {employee.branch.name_en}' )
                        return render(request, 'payroll/manual_salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
                    
                    total_holiday_of_month = len(total_holiday_of_month_list)
                    
                    # total_holidays_date = []
                    # for holiday in total_holiday_of_month_list:
                    #     total_holidays_date.append(holiday.date)
                    
                    
                    
                    total_working_days = num_days_of_month - len(total_holiday_of_month_list)
                    
                    leaves_of_month_list = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__month=month, from_date__year=year).exclude(leave_type = 'UL')
                    
                    leaves_of_month_date_list = []
                    temp = []
                    for leave in leaves_of_month_list:
                        from_date = leave.from_date
                        to_date = leave.to_date
                        
                        # leaves_of_month_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(from_date,to_date)]
                        temp += [d for d in pandas.date_range(from_date,to_date)]
                    

                    temp_list = []
                        
                    for item in set(temp):
                        if item.month == month:
                            temp_list.append(item)
                        else:
                            continue
                    
                    for item in temp_list:
                        leaves_of_month_date_list.append(item.strftime("%Y-%m-%d"))
                    del temp
                    del temp_list

                    total_holidays_date = []
                    for holiday in total_holiday_of_month_list:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            total_holidays_date.append(holiday)

                    total_holiday_of_month_list = total_holidays_date
                    # print("total_holidays_date",total_holidays_date)
                    # leave_dict=global_function.salary_leave_calculation(employee, month, year)


                    weekend_holidays_of_month = global_function.total_weekend_of_month(year, month, branch)
                    temp_weekend_holidays_of_month=[]
                    for holiday in weekend_holidays_of_month:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            temp_weekend_holidays_of_month.append(holiday)

                    weekend_holidays_of_month =  temp_weekend_holidays_of_month
                    temp_weekend_holidays_of_month=[]
                    
                    general_holiday_of_month = len(total_holidays_date) - len(weekend_holidays_of_month)



                    # print("len(total_holiday_of_month_list)",len(total_holidays_date),"len(weekend_holidays_of_month)",len(weekend_holidays_of_month))
                    
                    # try:
                    net_payable=0
                    deduction=0
                    benefit_rules=benefites_models.Benefits.objects.filter(designation=employee.designation)
                    for item in benefit_rules:
                        if item.benefit_type.benefit_types =='earning':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable+=conveyance
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable+=medical
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                        elif item.benefit_type.benefit_types =='deductions':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable-=basic
                                deduction+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable-=house_rent
                                deduction+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable-=conveyance
                                deduction+=conveyance
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                                deduction+=food
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable-=medical
                                deduction+=medical

                    # holidays_absent = global_function.holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch)
                    holidays_absent=0
                    total_working_days = total_working_days
                    total_weekend_of_month = len(weekend_holidays_of_month)
                    total_general_holiday_of_month = general_holiday_of_month
                    # per_month_over_time = global_function.per_month_over_time(attendance_logs, total_holidays_date)

                    
                    # total_absent = global_function.total_absent(num_days_of_month,attendance_logs, total_holiday_of_month, leaves_of_month_date_list, total_holiday_of_month_list) # + holidays_absent
                    # employee_context = report_global_function.single_employee_attendance_parameters(employee, month, year)
                    total_absent = form.cleaned_data['absent_day']
                    per_month_over_time = form.cleaned_data['over_time_hours']
                    # print("per_month_over_time",type(per_month_over_time.split('h')[0]))
                    try:
                        gross_without_benefit = employee.gross_salary - food - medical - conveyance
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Sorry Plese Set benefit {employee.designation.name_en}')
                        return render(request, 'payroll/manual_salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
                    

                    over_time_payable = 0.0
                    over_time_rate = 0.0
                    if employee.over_time == 'Eligible':
                        over_time_calculation_dict = global_function.over_time_calculation(per_month_over_time, basic, employee.gross_salary, gross_without_benefit, over_time_calculation,employee)
                        over_time_payable = over_time_calculation_dict['overtime_payable']
                        over_time_rate = over_time_calculation_dict['over_time_rate']

                    # per_month_before_time_dict = global_function.per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    # per_month_before_out_time = per_month_before_time_dict['hour']
                    # per_month_before_out_days = per_month_before_time_dict['days']
                    
                    # per_month_late_time_dict = global_function.per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    # per_month_late_time = per_month_late_time_dict['hour']
                    per_month_late_time=0
                    # per_month_late_days = per_month_late_time_dict['days']
                    per_month_late_days=0
                    if employee.emplyment_status == 'running':
                        on_which_penalty = on_which_penalty_permanent
                    elif employee.emplyment_status == 'provision':
                        on_which_penalty = on_which_penalty_provision
                        
                    # late_time = (round(per_month_late_time) * 60) + int((per_month_late_time - round(per_month_late_time)) * 100)
                    # before_time = (round(per_month_before_out_time) * 60) + int((per_month_before_out_time - round(per_month_before_out_time)) * 100)
                    
                    
            
                    
                    absent_penalty_amount = global_function.absent_penalty_calculation(num_days_of_month, total_absent, on_which_penalty, employee.gross_salary, gross_without_benefit, basic)
                    
                    # late_penalty_deduction = global_function.late_time_penalty_calculation(late_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_late_days,mercy_days)
                    late_penalty_deduction=0
                    # before_time_penalty_deduction = global_function.before_out_time_penalty_calculation(before_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_before_out_days,mercy_days)
                    # total_present_day = total_working_days - total_absent
                    before_time_penalty_deduction=0
                    total_present_day = form.cleaned_data['total_present_day']

                    
                    payable_taka = (employee.gross_salary) - (absent_penalty_amount)
                    over_time_payable_taka = over_time_payable
                    total_salary = payable_taka + over_time_payable_taka - stamp
                    # if employee.salary_mode == 'attendance_without':
                    #     total_salary = employee.gross_salary-stamp
                    #     absent_penalty_amount=0
                    #     payable_taka=employee.gross_salary
                    
                    if payroll_models.SalarySheets.objects.filter(year=year, month=month,employee__id = employee.id).exists():
                        messages.success(request, 'Success: Sorry This Month SalarySheets Alrady Exist!!')
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request, 'payroll/manual_salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
                    

                    attendance_bonus_amount= form.cleaned_data['attendance_bonus_amount']
                    attendance_bonus_process = 'manual Salary'
                    total_salary=total_salary + attendance_bonus_amount
                    create_salary_sheet = payroll_models.SalarySheets.objects.create(
                        employee=employee, department=employee.department, designation = employee.designation, mother_organization=employee.mother_organization, sister_organization = employee.sister_organization, branch=employee.branch,total_working_day= total_working_days,total_present_day = total_present_day, weekly_holiday = total_weekend_of_month, general_holiday = total_general_holiday_of_month, cl=form.cleaned_data['cl'], ml=0, ol=0, el=0,sl=0, ul=0, basic = basic, house_rent = house_rent, food = food,conveyance=conveyance, medical = medical , gross_salary = employee.gross_salary, absent_day = total_absent, over_time_hours = math.floor(per_month_over_time), over_time_payable_taka = over_time_payable, over_time_rate = over_time_rate,
                        year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = on_which_penalty_permanent, on_which_penalty_provision = on_which_penalty_provision, deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction,before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = 'running',holidays_absent = holidays_absent,late_count = late_count, work_place = employee.work_place,attendance_bonus_amount = attendance_bonus_amount,attendance_bonus_process = attendance_bonus_process,tax=employee.tax,punch_status=employee.salary_mode
                    )
                    
                    create_salary_sheet.save()
                    
                    create_salary_sheet = payroll_models.SalarySheets.objects.get(id=create_salary_sheet.id)

                    messages.success(request, 'Salary Sheet Created')
                    context = {
                        'form': form,
                        'payable_taka': payable_taka,
                        'salary_sheet':create_salary_sheet,
                        'total_salary': total_salary,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        
                        }
                    return render(request, 'payroll/manual_salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
        context = {
            'form': form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            } 
        return render(request, 'payroll/manual_salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html')



@login_required    
def new_employee_manual_salary_sheet_create_view(request):
    user_permission_list = has_permissions(request)
    if 'salary_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            form = payroll_forms.MotherAdminSalarySheetForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
        elif request.user.user_type == 'Sister_Organization_admin':
            form = payroll_forms.SisterAdminManualSalarySheetForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = payroll_forms.BranchAdminManualSalarySheetForm()
            form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
        elif request.user.is_superuser == True:
            form = payroll_forms.SuperUserSalarySheetForm()
            context = {'form': form, 'notification':notification}
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = payroll_forms.MotherAdminSalarySheetForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = payroll_forms.SisterAdminManualSalarySheetForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = payroll_forms.BranchAdminManualSalarySheetForm(request.POST)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
                
                
            elif request.user.is_superuser == True:
                form = payroll_forms.SuperUserSalarySheetForm(request.POST)
                
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                    
                mercy_time = 0
                mercy_days = 0
                stamp = form.cleaned_data['stamp']
                on_which_penalty_permanent = form.cleaned_data['on_which_penalty_permanent']
                on_which_penalty_provision = form.cleaned_data['on_which_penalty_provision']
                deduction_process = form.cleaned_data['deduction_process']
                year = form.cleaned_data['year']
                month = form.cleaned_data['month']
                late_count=False
                year = int(year)
                month = int(month)
                employeeId=form.cleaned_data['employee']
                # today=datetime.date.today()
                # current_month=today.month
                employee_salary_mode=employee_models.Employees.objects.filter(id=employeeId.id,salary_mode='manual_salary')
                if len(employee_salary_mode)==0:
                    context = {
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    messages.error(request, f'This Employee ineligible for manual salary')
                    return render(request, 'payroll/manual_salary_sheet/single_runing_new_employee/single_salary_sheet_create.html', context)
                else:        
                    employee=form.cleaned_data['employee']
                    
                    ###print('EMployee',employee)
                    # attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,log_deleted = False)
                    year = int(year)
                    month = int(month)
                    num_days_of_month = global_function.total_day_of_month(year, month)
                    

                    try:
                        over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True, branch__id = branch.id)
                    except ObjectDoesNotExist:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Input Over Time setup{employee.branch.name_en}')
                        return render(request, 'payroll/manual_salary_sheet/single_runing_new_employee/single_salary_sheet_create.html', context)
                    
                    try:
                        total_holiday_of_month_list = global_function.total_holiday_of_month_list(year, month, branch)
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Setup Holidays {employee.branch.name_en}' )
                        return render(request, 'payroll/manual_salary_sheet/single_runing_new_employee/single_salary_sheet_create.html', context)
                    
                    total_holiday_of_month = len(total_holiday_of_month_list)
                    
                    # total_holidays_date = []
                    # for holiday in total_holiday_of_month_list:
                    #     total_holidays_date.append(holiday.date)
                    
                    
                    
                    total_working_days = num_days_of_month - len(total_holiday_of_month_list)
                    
                    leaves_of_month_list = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__month=month, from_date__year=year).exclude(leave_type = 'UL')
                    
                    leaves_of_month_date_list = []
                    temp = []
                    for leave in leaves_of_month_list:
                        from_date = leave.from_date
                        to_date = leave.to_date
                        
                        # leaves_of_month_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(from_date,to_date)]
                        temp += [d for d in pandas.date_range(from_date,to_date)]
                    

                    temp_list = []
                        
                    for item in set(temp):
                        if item.month == month:
                            temp_list.append(item)
                        else:
                            continue
                    
                    for item in temp_list:
                        leaves_of_month_date_list.append(item.strftime("%Y-%m-%d"))
                    del temp
                    del temp_list

                    total_holidays_date = []
                    for holiday in total_holiday_of_month_list:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            total_holidays_date.append(holiday)

                    total_holiday_of_month_list = total_holidays_date
                    # print("total_holidays_date",total_holidays_date)
                    # leave_dict=global_function.salary_leave_calculation(employee, month, year)


                    weekend_holidays_of_month = global_function.total_weekend_of_month(year, month, branch)
                    temp_weekend_holidays_of_month=[]
                    for holiday in weekend_holidays_of_month:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            temp_weekend_holidays_of_month.append(holiday)

                    weekend_holidays_of_month =  temp_weekend_holidays_of_month
                    temp_weekend_holidays_of_month=[]
                    
                    general_holiday_of_month = len(total_holidays_date) - len(weekend_holidays_of_month)



                    # print("len(total_holiday_of_month_list)",len(total_holidays_date),"len(weekend_holidays_of_month)",len(weekend_holidays_of_month))
                    
                    # try:
                    net_payable=0
                    deduction=0
                    benefit_rules=benefites_models.Benefits.objects.filter(designation=employee.designation)
                    for item in benefit_rules:
                        if item.benefit_type.benefit_types =='earning':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable+=conveyance
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable+=medical
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                        elif item.benefit_type.benefit_types =='deductions':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable-=basic
                                deduction+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable-=house_rent
                                deduction+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable-=conveyance
                                deduction+=conveyance
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                                deduction+=food
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable-=medical
                                deduction+=medical

                    # holidays_absent = global_function.holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch)
                    holidays_absent=0
                    total_working_days = total_working_days
                    total_weekend_of_month = len(weekend_holidays_of_month)
                    total_general_holiday_of_month = general_holiday_of_month
                    # per_month_over_time = global_function.per_month_over_time(attendance_logs, total_holidays_date)

                    
                    # total_absent = global_function.total_absent(num_days_of_month,attendance_logs, total_holiday_of_month, leaves_of_month_date_list, total_holiday_of_month_list) # + holidays_absent
                    # employee_context = report_global_function.single_employee_attendance_parameters(employee, month, year)
                    total_absent = form.cleaned_data['absent_day']
                    per_month_over_time = form.cleaned_data['over_time_hours']
                    # print("per_month_over_time",type(per_month_over_time.split('h')[0]))
                    try:
                        gross_without_benefit = employee.gross_salary - food - medical - conveyance
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Sorry Plese Set benefit {employee.designation.name_en}')
                        return render(request, 'payroll/manual_salary_sheet/single_runing_new_employee/single_salary_sheet_create.html', context)
                    

                    over_time_payable = 0.0
                    over_time_rate = 0.0
                    if employee.over_time == 'Eligible':
                        over_time_calculation_dict = global_function.over_time_calculation(per_month_over_time, basic, employee.gross_salary, gross_without_benefit, over_time_calculation,employee)
                        over_time_payable = over_time_calculation_dict['overtime_payable']
                        over_time_rate = over_time_calculation_dict['over_time_rate']

                    # per_month_before_time_dict = global_function.per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    # per_month_before_out_time = per_month_before_time_dict['hour']
                    # per_month_before_out_days = per_month_before_time_dict['days']
                    
                    # per_month_late_time_dict = global_function.per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    # per_month_late_time = per_month_late_time_dict['hour']
                    per_month_late_time=0
                    # per_month_late_days = per_month_late_time_dict['days']
                    per_month_late_days=0
                    if employee.emplyment_status == 'running':
                        on_which_penalty = on_which_penalty_permanent
                    elif employee.emplyment_status == 'provision':
                        on_which_penalty = on_which_penalty_provision
                        
                    # late_time = (round(per_month_late_time) * 60) + int((per_month_late_time - round(per_month_late_time)) * 100)
                    # before_time = (round(per_month_before_out_time) * 60) + int((per_month_before_out_time - round(per_month_before_out_time)) * 100)
                    
                    
            
                    
                    # absent_penalty_amount = global_function.absent_penalty_calculation(num_days_of_month, total_absent, on_which_penalty, employee.gross_salary, gross_without_benefit, basic)
                    absent_penalty_amount=((employee.gross_salary/num_days_of_month)*total_absent)
                    # late_penalty_deduction = global_function.late_time_penalty_calculation(late_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_late_days,mercy_days)
                    late_penalty_deduction=0
                    # before_time_penalty_deduction = global_function.before_out_time_penalty_calculation(before_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_before_out_days,mercy_days)
                    # total_present_day = total_working_days - total_absent
                    before_time_penalty_deduction=0
                    total_present_day = form.cleaned_data['total_present_day']

                    
                    payable_taka = (employee.gross_salary) - (absent_penalty_amount)
                    over_time_payable_taka = over_time_payable
                    total_salary = payable_taka + over_time_payable_taka - stamp
                    # if employee.salary_mode == 'attendance_without':
                    #     total_salary = employee.gross_salary-stamp
                    #     absent_penalty_amount=0
                    #     payable_taka=employee.gross_salary
                    
                    if payroll_models.SalarySheets.objects.filter(year=year, month=month,employee__id = employee.id).exists():
                        messages.success(request, 'Success: Sorry This Month SalarySheets Alrady Exist!!')
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request, 'payroll/manual_salary_sheet/single_runing_new_employee/single_salary_sheet_create.html', context)
                    
                    if int(total_absent) == 0 and total_present_day == total_working_days:

                        try:
                            attendance_bonus=benefites_models.Benefits.objects.get(branch__id=employee.branch.id, designation__id=employee.designation.id, benefit_type__name='attendence_bouns')
                        except ObjectDoesNotExist:
                            messages.error(request, f'Please Setup Benefits Setup {employee.designation.name_en}')
                            return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                        # attendance_bonus = global_function.attendance_bonus(attendance_bonus, employee)
                        attendance_bonus = global_function.attendance_bonus(attendance_bonus, employee)
                        attendance_bonus_amount=attendance_bonus['attendance_bonus_amount']
                        attendance_bonus_process = 'attendance_bonus_process'
                        
                    else:
                        attendance_bonus_amount=0
                        attendance_bonus_process = 'amount'
                    total_salary=total_salary + attendance_bonus_amount
                    create_salary_sheet = payroll_models.SalarySheets.objects.create(
                        employee=employee, department=employee.department, designation = employee.designation, mother_organization=employee.mother_organization, sister_organization = employee.sister_organization, branch=employee.branch,total_working_day= total_working_days,total_present_day = total_present_day, weekly_holiday = total_weekend_of_month, general_holiday = total_general_holiday_of_month, cl=form.cleaned_data['cl'], ml=0, ol=0, el=0,sl=0, ul=0, basic = basic, house_rent = house_rent, food = food,conveyance=conveyance, medical = medical , gross_salary = employee.gross_salary, absent_day = total_absent, over_time_hours = math.floor(per_month_over_time), over_time_payable_taka = over_time_payable, over_time_rate = over_time_rate,
                        year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = on_which_penalty_permanent, on_which_penalty_provision = on_which_penalty_provision, deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction,before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = 'running',holidays_absent = holidays_absent,late_count = late_count, work_place = employee.work_place,attendance_bonus_amount = attendance_bonus_amount,attendance_bonus_process = attendance_bonus_process,tax=employee.tax,punch_status=employee.salary_mode
                    )
                    
                    create_salary_sheet.save()
                    
                    create_salary_sheet = payroll_models.SalarySheets.objects.get(id=create_salary_sheet.id)

                    messages.success(request, 'Salary Sheet Created')
                    context = {
                        'form': form,
                        'payable_taka': payable_taka,
                        'salary_sheet':create_salary_sheet,
                        'total_salary': total_salary,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        
                        }
                    return render(request, 'payroll/manual_salary_sheet/single_runing_new_employee/single_salary_sheet_create.html', context)
        context = {
            'form': form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            } 
        return render(request, 'payroll/manual_salary_sheet/single_runing_new_employee/single_salary_sheet_create.html', context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html')


















@login_required    
def partial_salary_sheet_create_view(request):
    user_permission_list = has_permissions(request)
    if 'salary_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            form = payroll_forms.MotherAdminPartialSalarySheetForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
        elif request.user.user_type == 'Sister_Organization_admin':
            form = payroll_forms.SisterAdminPartialSalarySheetForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = payroll_forms.BranchAdminPartialSalarySheetForm()
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            form = payroll_forms.SuperUserPartialSalarySheetForm()
            context = {'form': form, 'notification':notification}
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = payroll_forms.MotherAdminPartialSalarySheetForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = payroll_forms.SisterAdminPartialSalarySheetForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = payroll_forms.BranchAdminPartialSalarySheetForm(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
                
            elif request.user.is_superuser == True:
                form = payroll_forms.SuperUserPartialSalarySheetForm(request.POST)
                
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                    
                department = form.cleaned_data['department']
                mercy_time = form.cleaned_data['mercy_time']
                mercy_days = form.cleaned_data['mercy_days']
                stamp = form.cleaned_data['stamp']
                on_which_penalty_permanent = form.cleaned_data['on_which_penalty_permanent']
                on_which_penalty_provision = form.cleaned_data['on_which_penalty_provision']
                deduction_process = form.cleaned_data['deduction_process']
                year = form.cleaned_data['year']
                att_from_date = form.cleaned_data['from_date']
                att_to_date = form.cleaned_data['to_date']
                late_count = form.cleaned_data['late_count']
                year = int(year)
                
                if form.cleaned_data['employee'] is None:
                    partial_num_day=(att_to_date-att_from_date)
                    num_days_of_month =partial_num_day.days+1
                    # print('num_days_of_month',num_days_of_month)
                    try:
                        over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True, branch__id = branch.id)
                    except ObjectDoesNotExist:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Input Over Time setup{branch.name_en}')
                        return render(request, 'payroll/partial_salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    try:
                        total_holiday_of_month_list = global_function.partial_total_holiday_of_month_list(year, att_from_date,att_to_date, branch)
                        # print('total_holiday_of_month_list',total_holiday_of_month_list)
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Setup Holidays{branch.name_en}' )
                        return render(request, 'payroll/partial_salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    total_holiday_of_month = 0
                    total_holidays_date = []
                    for holiday in total_holiday_of_month_list:
                        total_holidays_date.append(holiday.date)
                    total_str_holidays_date=[]
                    for item in total_holidays_date:
                        total_str_holidays_date.append(str(item))
                    weekend_holidays_of_month = global_function.partial_total_weekend_of_month(year, att_from_date,att_to_date, branch)
                    general_holiday_of_month = len(total_holiday_of_month_list) - len(weekend_holidays_of_month)
                    total_working_days = num_days_of_month - len(total_holiday_of_month_list)
                    # print('total_working_days',total_working_days)
                    month=att_from_date.month
                    try:          
                        employees=employee_models.Employees.objects.filter(department__id=department.id, emplyment_status = 'running').exclude(joining_date__month=month, joining_date__year=year).exclude(salary_mode='manual_salary')
                    except ObjectDoesNotExist:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Setup Holidays{branch.name_en}' )
                        return render(request, 'payroll/partial_salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    salary_sheet_list = []
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    for employee in employees:
                        total_present_day=0
                        total_weekend_of_month=0
                        total_general_holiday_of_month=0
                        basic=0
                        house_rent=0
                        food = 0
                        conveyance=0
                        medical=0 
                        total_absent=0
                        per_month_over_time = 0
                        over_time_payable = 0
                        over_time_rate = 0
                        attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__gte=att_from_date, date__lte=att_to_date,log_deleted = False)
                        leaves_of_month_list = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__gte=att_from_date,to_date__lte=att_to_date, from_date__year=year).exclude(leave_type = 'UL')
                        leaves_of_month_date_list = []
                        temp=[]
                        for leave in leaves_of_month_list:
                            from_date = leave.from_date
                            to_date = leave.to_date
                            temp += [d for d in pandas.date_range(from_date,to_date)]

                        temp_list = []
                        
                        for item in set(temp):
                            if item.month == month:
                                temp_list.append(item)
                            else:
                                continue
                        
                        for item in temp_list:
                            leaves_of_month_date_list.append(item.strftime("%Y-%m-%d"))


                        
                        del temp
                        del temp_list
                        total_holidays_date = [] 
                        total_holiday_of_month_list = global_function.partial_total_holiday_of_month_list(year, att_from_date,att_to_date, branch)  
                        for holiday in total_holiday_of_month_list:
                            if str(holiday.date) not in leaves_of_month_date_list:
                                total_holidays_date.append(holiday)

                        total_holiday_of_month_list = total_holidays_date
                     
                        leave_dict=global_function.partial_salary_leave_calculation( employee,year, att_from_date,att_to_date)


                        weekend_holidays_of_month = global_function.partial_total_weekend_of_month(year,att_from_date,att_to_date,branch)
                        temp_weekend_holidays_of_month=[]
                        for holiday in weekend_holidays_of_month:
                            if str(holiday.date) not in leaves_of_month_date_list:
                                temp_weekend_holidays_of_month.append(holiday)

                        weekend_holidays_of_month =  temp_weekend_holidays_of_month
                        temp_weekend_holidays_of_month=[]
                        
                        general_holiday_of_month = len(total_holidays_date) - len(weekend_holidays_of_month)

                        
                        
                        ####print(' holiday_leave_day_list_in_month_list', holiday_leave_day_list_in_month_list)
                        # try:
                        # leave_dict=global_function.partial_salary_leave_calculation(year, att_from_date,att_to_date, branch)
                        # print('ncj j n',leave_dict)
                        # try:
                        net_payable=0
                        deduction=0
                        try:
                            benefit_rules=benefites_models.Benefits.objects.filter(designation=employee.designation)
                        except ObjectDoesNotExist:
                            context = {
                                'form': form,
                                'notification':notification,
                                'user_permission_list': user_permission_list,
                            }
                            messages.error(request, 'Please Set Employee Designation Benefits', employee.designation)
                            return render(request, 'payroll/partial_salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                        for item in benefit_rules:
                            if item.benefit_type.benefit_types =='earning':
                                if item.benefit_type.name=='basic':
                                    basic=global_function.basic_calculation(employee)
                                    basic=round(basic)
                                    net_payable+=basic
                                elif item.benefit_type.name=='house_rent':
                                    house_rent=global_function.house_rent(employee)
                                    house_rent=round(house_rent)
                                    net_payable+=house_rent
                                elif item.benefit_type.name=='conveyance':
                                    conveyance=global_function.conveyance_allowance(employee)
                                    conveyance=round(conveyance)
                                    net_payable+=conveyance
                                elif item.benefit_type.name=='medical':
                                    medical=global_function.medical_allowance(employee)
                                    medical=round(medical)
                                    net_payable+=medical
                                elif item.benefit_type.name=='food':
                                    food=global_function.food_allowance(employee)
                                    food=round(food)
                                    net_payable+=food
                            elif item.benefit_type.benefit_types =='deductions':
                                if item.benefit_type.name=='basic':
                                    basic=global_function.basic_calculation(employee)
                                    basic=round(basic)
                                    net_payable-=basic
                                    deduction+=basic
                                elif item.benefit_type.name=='house_rent':
                                    house_rent=global_function.house_rent(employee)
                                    house_rent=round(house_rent)
                                    net_payable-=house_rent
                                    deduction+=house_rent
                                elif item.benefit_type.name=='conveyance':
                                    conveyance=global_function.conveyance_allowance(employee)
                                    conveyance=round(conveyance)
                                    net_payable-=conveyance
                                    deduction+=conveyance
                                elif item.benefit_type.name=='food':
                                    food=global_function.food_allowance(employee)
                                    food=round(food)
                                    net_payable+=food
                                    deduction+=food
                                elif item.benefit_type.name=='medical':
                                    medical=global_function.medical_allowance(employee)
                                    medical=round(medical)
                                    net_payable-=medical
                                    deduction+=medical

                        holidays_absent = global_function.holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch)
                        total_working_days = total_working_days
                        total_weekend_of_month = len(weekend_holidays_of_month)
                        total_general_holiday_of_month = general_holiday_of_month
                        # per_month_over_time = global_function.per_month_over_time(attendance_logs, total_holidays_date)
                        
                        # total_absent = global_function.total_absent(num_days_of_month,attendance_logs, total_holiday_of_month, leaves_of_month_date_list, total_holidays_date) # + holidays_absent
                        employee_context = report_global_function.partial_single_employee_attendance_parameters(employee, att_from_date,att_to_date, year)
                        total_absent = employee_context['total_absent']
                        # print('employee', employee,'total_absent',total_absent)
                        per_month_over_time = 0
                        
                        
                        try:
                            gross_without_benefit = employee.gross_salary - food - medical - conveyance
                        except ValueError:
                            context = {
                                'form': form,
                                'notification':notification,
                                'user_permission_list': user_permission_list,
                            }
                            messages.error(request, f'Sorry Plese Set benefit {employee.designation.name_en}')
                            return render(request, 'payroll/partial_salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)

                        over_time_payable = 0.0
                        over_time_rate = 0.0
                        if employee.over_time == 'Eligible':
                            over_time_calculation_dict = global_function.over_time_calculation(per_month_over_time, basic, employee.gross_salary, gross_without_benefit, over_time_calculation,employee)
                            over_time_payable = over_time_calculation_dict['overtime_payable']
                            over_time_rate = over_time_calculation_dict['over_time_rate']

                        per_month_before_time_dict = global_function.per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                        per_month_before_out_time = per_month_before_time_dict['hour']
                        per_month_before_out_days = per_month_before_time_dict['days']
                        
                        per_month_late_time_dict = global_function.per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                        per_month_late_time = per_month_late_time_dict['hour']
                        per_month_late_days = per_month_late_time_dict['days']
                        if employee.emplyment_status == 'running':
                            on_which_penalty = on_which_penalty_permanent
                        elif employee.emplyment_status == 'provision':
                            on_which_penalty = on_which_penalty_provision
                            
                        late_time = (round(per_month_late_time) * 60) + int((per_month_late_time - round(per_month_late_time)) * 100)
                        before_time = (round(per_month_before_out_time) * 60) + int((per_month_before_out_time - round(per_month_before_out_time)) * 100)
                        

                        
                        absent_penalty_amount = global_function.absent_penalty_calculation(num_days_of_month, total_absent, on_which_penalty, employee.gross_salary, gross_without_benefit, basic)
                        
                        total_late_time=late_time+before_time
                        late_penalty_deduction = global_function.late_time_penalty_calculation(late_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_late_days,mercy_days,total_late_time)
                        
                        before_time_penalty_deduction = global_function.before_out_time_penalty_calculation(before_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_before_out_days,mercy_days,total_late_time)

                        # total_present_day = total_working_days - total_absent
                        total_present_day = employee_context['total_present']
                        # print('employee', employee,'total_present_day',total_present_day)
                        temp_gross=(employee.gross_salary)/30
                        demo_gross=temp_gross*num_days_of_month

                        payable_taka = (demo_gross) - (absent_penalty_amount)
                        over_time_payable_taka = over_time_payable
                        total_salary = payable_taka + over_time_payable_taka - stamp
                        if employee.salary_mode == 'attendance_without':
                            total_salary = demo_gross - stamp
                            absent_penalty_amount=0
                            payable_taka=demo_gross
                        
                        if payroll_models.PartialSalarySheets.objects.filter(year=year, month=month, employee__id = employee.id).exists():
                            messages.success(request, 'Success: Sorry This Month SalarySheets Alrady Exist!!')
                            continue
                        if late_time == 0 and len(leaves_of_month_date_list) == 0 and total_absent == 0:
                            
                            try:
                                attendance_bonus=benefites_models.Benefits.objects.get(branch__id=employee.branch.id, designation__id=employee.designation.id, benefit_type__name='attendence_bouns')
                            except:
                                messages.error(request, f'Please Setup Benefits Setup {employee.designation}')
                                return HttpResponseRedirect(reverse('salary-sheet-create'))
                                # return render(request, 'payroll/salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html')
                            attendance_bonus = global_function.attendance_bonus(attendance_bonus, employee)
                            attendance_bonus_amount=0
                            attendance_bonus_process = attendance_bonus['attendance_bonus_process']
                            
                        else:
                            attendance_bonus_amount=0
                            attendance_bonus_process = 'amount'
                        temp_payable_taka = employee.gross_salary-absent_penalty_amount
                        total_salary=total_salary + attendance_bonus_amount
                        total_basic+=basic
                        total_hr+=house_rent
                        total_food+=food
                        total_medical+=medical
                        total_conveyance+=conveyance
                        total_gross+=employee.gross_salary
                        total_payable+=(temp_payable_taka + math.floor(over_time_payable_taka)) - stamp   
                        # print("total_present_day",total_present_day, "Employee", employee)
                        create_salary_sheet = payroll_models.PartialSalarySheets.objects.create(
                            employee=employee, department=employee.department,
                            designation = employee.designation, mother_organization=employee.mother_organization, sister_organization = employee.sister_organization, branch=employee.branch,total_working_day= total_working_days,total_present_day = total_present_day, weekly_holiday = total_weekend_of_month, general_holiday = total_general_holiday_of_month, cl=leave_dict['CL'], ml=leave_dict['ML'], ol=leave_dict['OL'], el=leave_dict['EL'],sl=leave_dict['SL'], ul=leave_dict['UL'], basic = basic, house_rent = house_rent, food = food,conveyance=conveyance, medical = medical , gross_salary = employee.gross_salary, absent_day = total_absent, over_time_hours = math.floor(per_month_over_time), over_time_payable_taka = math.floor(over_time_payable), over_time_rate = over_time_rate,
                            year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = on_which_penalty_permanent, on_which_penalty_provision = on_which_penalty_provision, deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction, before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = 'running',holidays_absent = holidays_absent, attendance_bonus_amount = attendance_bonus_amount,attendance_bonus_process = attendance_bonus_process, late_count = late_count, work_place = employee.work_place
                        )
                        create_salary_sheet.save()
                        employee_salary_sheet_dict = {
                            'salary_sheet':create_salary_sheet,
                            'payable_taka': payable_taka,
                            'total_salary': math.floor(total_salary)
                        }
                        
                        salary_sheet_list.append(employee_salary_sheet_dict)
                        
                        # except:
                        #     pass
                                        
                    context = {
                        'form': form,
                        'salary_sheet_list':salary_sheet_list,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_payable':total_payable,
                        }
                    messages.success(request, 'Success: Salary Sheet created!!')
                    return render(request, 'payroll/partial_salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                        
                elif form.cleaned_data['employee'] is not None:        
                    employee=form.cleaned_data['employee']
                    
                    ###print('EMployee',employee)
                    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year,date__gte=att_from_date, date__lte=att_to_date,log_deleted = False)
                    year = int(year)
                    month=att_from_date.month
                    partial_num_day=(att_to_date-att_from_date)
                    num_days_of_month =partial_num_day.days+1
                    

                    try:
                        over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True, branch__id = branch.id)
                    except ObjectDoesNotExist:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Input Over Time setup{employee.branch.name_en}')
                        return render(request, 'payroll/partial_salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    
                    try:
                       total_holiday_of_month_list = global_function.partial_total_holiday_of_month_list(year, att_from_date,att_to_date, branch)
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Setup Holidays {employee.branch.name_en}' )
                        return render(request, 'payroll/partial_salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    
                    total_holiday_of_month = len(total_holiday_of_month_list)
                    
                    # total_holidays_date = []
                    # for holiday in total_holiday_of_month_list:
                    #     total_holidays_date.append(holiday.date)
                    
                    
                    
                    total_working_days = num_days_of_month - len(total_holiday_of_month_list)
                    
                    leaves_of_month_list = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__gte=att_from_date,to_date__lte=att_to_date, from_date__year=year).exclude(leave_type = 'UL')
                    print('leaves_of_month_list ',leaves_of_month_list )
                    leaves_of_month_date_list = []
                    temp = []
                    for leave in leaves_of_month_list:
                        from_date = leave.from_date
                        to_date = leave.to_date
                        
                        # leaves_of_month_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(from_date,to_date)]
                        temp += [d for d in pandas.date_range(from_date,to_date)]
                    

                    temp_list = []
                        
                    for item in set(temp):
                        if item.month == month:
                            temp_list.append(item)
                        else:
                            continue
                    
                    for item in temp_list:
                        leaves_of_month_date_list.append(item.strftime("%Y-%m-%d"))
                    del temp
                    del temp_list

                    total_holidays_date = []
                    for holiday in total_holiday_of_month_list:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            total_holidays_date.append(holiday)

                    total_holiday_of_month_list = total_holidays_date
                    print("total_holidays_date",total_holidays_date)
                    leave_dict=global_function.partial_salary_leave_calculation(year, att_from_date,att_to_date, branch)
                    print('nfvjfnvjn',leave_dict)

                    weekend_holidays_of_month = global_function.partial_total_weekend_of_month(year,att_from_date,att_to_date,branch)
                    temp_weekend_holidays_of_month=[]
                    for holiday in weekend_holidays_of_month:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            temp_weekend_holidays_of_month.append(holiday)

                    weekend_holidays_of_month =  temp_weekend_holidays_of_month
                    temp_weekend_holidays_of_month=[]
                    
                    general_holiday_of_month = len(total_holidays_date) - len(weekend_holidays_of_month)



                    print("len(total_holiday_of_month_list)",len(total_holidays_date),"len(weekend_holidays_of_month)",len(weekend_holidays_of_month))
                    
                    # try:
                    net_payable=0
                    deduction=0
                    benefit_rules=benefites_models.Benefits.objects.filter(designation=employee.designation)
                    for item in benefit_rules:
                        if item.benefit_type.benefit_types =='earning':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable+=conveyance
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable+=medical
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                        elif item.benefit_type.benefit_types =='deductions':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable-=basic
                                deduction+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable-=house_rent
                                deduction+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable-=conveyance
                                deduction+=conveyance
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                                deduction+=food
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable-=medical
                                deduction+=medical

                    holidays_absent = global_function.holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch)
                    total_working_days = total_working_days
                    total_weekend_of_month = len(weekend_holidays_of_month)
                    total_general_holiday_of_month = general_holiday_of_month
                    # per_month_over_time = global_function.per_month_over_time(attendance_logs, total_holidays_date)

                    
                    # total_absent = global_function.total_absent(num_days_of_month,attendance_logs, total_holiday_of_month, leaves_of_month_date_list, total_holiday_of_month_list) # + holidays_absent
                    employee_context = report_global_function.partial_single_employee_attendance_parameters(employee, att_from_date,att_to_date, year)
                    total_absent = employee_context['total_absent']
                    print('employee', employee,'total_absent',total_absent)
                    per_month_over_time = 0
                    # print("per_month_over_time",type(per_month_over_time.split('h')[0]))
                    try:
                        gross_without_benefit = employee.gross_salary - food - medical - conveyance
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Sorry Plese Set benefit {employee.designation.name_en}')
                        return render(request, 'payroll/partial_salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                    

                    over_time_payable = 0.0
                    over_time_rate = 0.0
                    if employee.over_time == 'Eligible':
                        over_time_calculation_dict = global_function.over_time_calculation(per_month_over_time, basic, employee.gross_salary, gross_without_benefit, over_time_calculation,employee)
                        over_time_payable = over_time_calculation_dict['overtime_payable']
                        over_time_rate = over_time_calculation_dict['over_time_rate']

                    per_month_before_time_dict = global_function.per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    per_month_before_out_time = per_month_before_time_dict['hour']
                    per_month_before_out_days = per_month_before_time_dict['days']
                    
                    per_month_late_time_dict = global_function.per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    per_month_late_time = per_month_late_time_dict['hour']
                    per_month_late_days = per_month_late_time_dict['days']
                    if employee.emplyment_status == 'running':
                        on_which_penalty = on_which_penalty_permanent
                    elif employee.emplyment_status == 'provision':
                        on_which_penalty = on_which_penalty_provision
                        
                    late_time = (round(per_month_late_time) * 60) + int((per_month_late_time - round(per_month_late_time)) * 100)
                    before_time = (round(per_month_before_out_time) * 60) + int((per_month_before_out_time - round(per_month_before_out_time)) * 100)
                    
                    
            
                    
                    absent_penalty_amount = global_function.absent_penalty_calculation(num_days_of_month, total_absent, on_which_penalty, employee.gross_salary, gross_without_benefit, basic)
                    total_late_time=late_time+before_time
                    late_penalty_deduction = global_function.late_time_penalty_calculation(late_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_late_days,mercy_days,total_late_time)
                    
                    before_time_penalty_deduction = global_function.before_out_time_penalty_calculation(before_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_before_out_days,mercy_days,total_late_time)
                    # total_present_day = total_working_days - total_absent
                    total_present_day = employee_context['total_present']
                    temp_gross=(employee.gross_salary)/30
                    demo_gross=temp_gross*num_days_of_month
                    
                    payable_taka = (demo_gross) - (absent_penalty_amount)
                    over_time_payable_taka = over_time_payable
                    total_salary = payable_taka + over_time_payable_taka - stamp
                    if employee.salary_mode == 'attendance_without':
                        total_salary = demo_gross-stamp
                        absent_penalty_amount=0
                        payable_taka=demo_gross
                    month=att_from_date.month
                    if payroll_models.PartialSalarySheets.objects.filter(year=year, month=int(month),employee__id = employee.id).exists():
                        messages.success(request, 'Success: Sorry This Month SalarySheets Alrady Exist!!')
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request, 'payroll/partial_salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
                    
                    if late_time == 0 and len(leaves_of_month_date_list) == 0 and total_absent == 0:

                        try:
                            attendance_bonus=benefites_models.Benefits.objects.get(branch__id=employee.branch.id, designation__id=employee.designation.id, benefit_type__name='attendence_bouns')
                        except ObjectDoesNotExist:
                            messages.error(request, f'Please Setup Benefits Setup {employee.designation.name_en}')
                            return render(request, 'payroll/partial_salary_sheet/multiple_runing_employee/multiple_salary_sheet_create.html', context)
                        attendance_bonus = global_function.attendance_bonus(attendance_bonus, employee)
                        attendance_bonus_amount=0
                        attendance_bonus_process = attendance_bonus['attendance_bonus_process']
                        
                    else:
                        attendance_bonus_amount=0
                        attendance_bonus_process = 'amount'
                    
                    create_salary_sheet = payroll_models.PartialSalarySheets.objects.create(
                        employee=employee, department=employee.department, designation = employee.designation, mother_organization=employee.mother_organization, sister_organization = employee.sister_organization, branch=employee.branch,total_working_day= total_working_days,total_present_day = total_present_day, weekly_holiday = total_weekend_of_month, general_holiday = total_general_holiday_of_month, cl=leave_dict['CL'], ml=leave_dict['ML'], ol=leave_dict['OL'], el=leave_dict['EL'],sl=leave_dict['SL'], ul=leave_dict['UL'], basic = basic, house_rent = house_rent, food = food,conveyance=conveyance, medical = medical , gross_salary = employee.gross_salary, absent_day = total_absent, over_time_hours = per_month_over_time, over_time_payable_taka = over_time_payable, over_time_rate = over_time_rate,
                        year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = on_which_penalty_permanent, on_which_penalty_provision = on_which_penalty_provision, deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction,before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = 'running',holidays_absent = holidays_absent,late_count = late_count, work_place = employee.work_place
                    )
                    
                    create_salary_sheet.save()
                    
                    create_salary_sheet = payroll_models.PartialSalarySheets.objects.get(id=create_salary_sheet.id)

                    messages.success(request, 'Salary Sheet Created')
                    context = {
                        'form': form,
                        'payable_taka': payable_taka,
                        'salary_sheet':create_salary_sheet,
                        'total_salary': total_salary,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        
                        }
                    return render(request, 'payroll/partial_salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
        context = {
            'form': form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            } 
        return render(request, 'payroll/partial_salary_sheet/single_runing_employee/single_salary_sheet_create.html', context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html')



@login_required
def partial_salary_sheet_index_view(request):
    user_permission_list = has_permissions(request)
    # 'salary_sheet_index' in user_permission_list
    if  request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSingleIndexForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSingleIndexForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            search_form = global_forms.BranchAdminSingleIndexForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchSingleIndexForms()
            month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':
            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSingleIndexForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleIndexForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSingleIndexForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchSingleIndexForms(request.POST)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if search_form.is_valid() and month_wise_form.is_valid():
                
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                employee = search_form.cleaned_data['employee']
                month = month_wise_form.cleaned_data['month']
                print('month',month)
                year = month_wise_form.cleaned_data['year']

                if branch is not None and department is not None and designation is not None and employee is not None:
                    salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, employee=employee.id, year=year, month=month).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        temp_gross=(salary_sheet.gross_salary)/30
                        demo_gross=temp_gross*(salary_sheet.total_working_day+salary_sheet.weekly_holiday+salary_sheet.general_holiday)
                        payable_taka = demo_gross - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': payable_taka,
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary': (payable_taka + over_time_payable_taka) - salary_sheet.stamp 
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'branch': branch,
                        'notification':notification,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/partial_salary_sheet/index/index.html', context)
                
                if branch is not None and department is not None and designation is not None and employee is None:
                    salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id = designation.id, year=year, month=month).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        temp_gross=(salary_sheet.gross_salary)/30
                        demo_gross=temp_gross*(salary_sheet.total_working_day+salary_sheet.weekly_holiday+salary_sheet.general_holiday)
                        payable_taka = demo_gross - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary':math.floor( (payable_taka + over_time_payable_taka) - salary_sheet.stamp )
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'notification':notification,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/partial_salary_sheet/index/index.html', context)
                
                if branch is not None and department is not None and designation is None and employee is None:
                    salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        temp_gross=(salary_sheet.gross_salary)/30
                        demo_gross=temp_gross*(salary_sheet.total_working_day+salary_sheet.weekly_holiday+salary_sheet.general_holiday)
                        payable_taka = demo_gross - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka': math.floor(over_time_payable_taka),
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp )
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'branch': branch,
                        'notification':notification,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/partial_salary_sheet/index/index.html', context)
        
                if branch is not None and department is None and designation is None and employee is None:
                    salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch__id=branch.id, year=year, month=month).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        temp_gross=(salary_sheet.gross_salary)/30
                        demo_gross=temp_gross*(salary_sheet.total_working_day+salary_sheet.weekly_holiday+salary_sheet.general_holiday)
                        payable_taka = demo_gross - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = (salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp )
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'month_wise_form':month_wise_form,
                        'branch': branch,
                        'notification':notification,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'payroll/partial_salary_sheet/index/index.html', context)

            
        context = {
            'search_form': search_form,
            'month_wise_form':month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'payroll/partial_salary_sheet/index/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')



@login_required
def partial_salary_sheet_delete_view(request):
    user_permission_list = has_permissions(request)
    if 'salary_sheet_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            salary_sheets = request.POST.getlist('partial_delete_salary_sheet')
            for salary_sheet in salary_sheets:
                selected_salary_sheet = get_object_or_404(payroll_models.PartialSalarySheets, id = int(salary_sheet))   
                selected_salary_sheet.delete()
            messages.success(request, 'Salary Sheet is Deleted')
            return redirect('partial-salary-sheet-index')
        except ValueError:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('partial-salary-sheet-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required    
def new_employees_partial_salary_sheet_create_view(request):
    
    user_permission_list = has_permissions(request)
    if 'salary_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            form = payroll_forms.MotherAdminNewEmployeeSalarySheetForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
        elif request.user.user_type == 'Sister_Organization_admin':
            form = payroll_forms.SisterAdminNewEmployeeSalarySheetForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = payroll_forms.BranchAdminNewEmployeePartialSalarySheetForm()
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            form = payroll_forms.SuperUserSalarySheetForm()
            context = {'form': form,'notification':notification}
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = payroll_forms.MotherAdminNewEmployeeSalarySheetForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = payroll_forms.SisterAdminNewEmployeeSalarySheetForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = payroll_forms.BranchAdminNewEmployeePartialSalarySheetForm(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
                
            elif request.user.is_superuser == True:
                form = payroll_forms.SuperUserNewEmployeeSalarySheetForm(request.POST)
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = branch_models.Branches.objects.filter(sister_organization_id__id = request.user.branch.id)
                year = form.cleaned_data['year']
                # month = form.cleaned_data['month']
                att_from_date = form.cleaned_data['from_date']
                att_to_date = form.cleaned_data['to_date']
                department = form.cleaned_data['department']
                mercy_time = form.cleaned_data['mercy_time']
                mercy_days = form.cleaned_data['mercy_days']
                stamp = form.cleaned_data['stamp']
                late_count = form.cleaned_data['late_count']
                deduction_process = form.cleaned_data['deduction_process']
                
                    
                year = int(year)
                month = att_from_date.month
                partial_num_day=(att_to_date-att_from_date)
                num_days_of_month =partial_num_day.days+1
                

                try:
                    over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True, branch__id = branch.id)
                except ObjectDoesNotExist:
                    context = {
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    messages.error(request, f'Please Input Over Time setup{employee.branch.name_en}')
                    return render(request, 'payroll/partial_salary_sheet/new_employee/multiple_salary_sheet_create.html', context)

                
                employees=employee_models.Employees.objects.filter(department__id=department.id, joining_date__month=month, joining_date__year=year, emplyment_status = 'running').exclude(salary_mode='manual_salary')
                salary_sheet_list = []
                
                for employee in employees:
                    ###print('test salary',employee)
                    total_present_day=0
                    total_weekend_of_month=0
                    total_general_holiday_of_month=0
                    basic=0
                    house_rent=0
                    food = 0
                    conveyance=0
                    medical=0 
                    total_absent=0
                    per_month_over_time = 0
                    over_time_payable = 0
                    over_time_rate = 0
                    attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year,date__gte=att_from_date, date__lte=att_to_date,log_deleted = False)
                    try:
                        total_holiday_of_month_list = global_function.partial_new_employee_total_holiday_of_month_list(year,att_from_date,att_to_date, branch, employee)
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Please Setup Holidays {employee.branch.name_en}')
                        return render(request, 'payroll/partial_salary_sheet/new_employee/multiple_salary_sheet_create.html', context)
                    
                    total_holidays_date = []
                    for holiday in total_holiday_of_month_list:
                        total_holidays_date.append(holiday.date)
                        
                    len_of_holiday_month = len(total_holiday_of_month_list)
                    total_str_holidays_date=[]
                    for item in total_holiday_of_month_list:
                        total_str_holidays_date.append(str(item))
                    leaves_of_month_list = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__gte=att_from_date, to_date__lte=att_to_date,from_date__year=year).exclude(leave_type = 'UL')
                                    
                    leaves_of_month_date_list = []
                    temp =[]
                    for leave in leaves_of_month_list:
                        from_date = leave.from_date
                        to_date = leave.to_date
                        
                        # leaves_of_month_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(from_date,to_date)]
                        temp += [d for d in pandas.date_range(from_date,to_date)]


                    temp_list = []
                        
                    for item in set(temp):
                        if item.month == month:
                            temp_list.append(item)
                        else:
                            continue
                    
                    for item in temp_list:
                        leaves_of_month_date_list.append(item.strftime("%Y-%m-%d"))

                    del temp
                    del temp_list

                    total_holidays_date = [] 
                       

                    # for item in total_holiday_of_month_list:
                    #     print(item.date)                 
                    
                    for holiday in total_holiday_of_month_list:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            total_holidays_date.append(holiday)

                    total_holiday_of_month_list = total_holidays_date
                    
                    leave_dict=global_function.partial_salary_leave_calculation( employee,year, att_from_date,att_to_date)


                    weekend_holidays_of_month = global_function.partial_total_weekend_of_month(year,att_from_date,att_to_date,branch)
                    temp_weekend_holidays_of_month=[]
                    for holiday in weekend_holidays_of_month:
                        if str(holiday.date) not in leaves_of_month_date_list:
                            temp_weekend_holidays_of_month.append(holiday)

                    weekend_holidays_of_month =  temp_weekend_holidays_of_month
                    temp_weekend_holidays_of_month=[]
                    
                    general_holiday_of_month = len(total_holidays_date) - len(weekend_holidays_of_month)
                    general_holiday_of_month = len(total_holidays_date) - len(weekend_holidays_of_month)
                    holiday_leave_day_list_in_month_list=[item for item in total_str_holidays_date if item not in leaves_of_month_date_list ]
                    total_holiday_of_month = len(holiday_leave_day_list_in_month_list)
                    try:
                        leave_dict=global_function.partial_salary_leave_calculation( employee,year, att_from_date,att_to_date)
                    except ValueError:
                        context = {
                            'form': form,
                            'salary_sheet_list':salary_sheet_list,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                            }
                        messages.error(request, 'Success: Please Input benifits!!')
                        return render(request, 'payroll/salary_sheet/multiple_salary_sheet_create.html', context)
                    # try:
                    net_payable=0
                    deduction=0
                    benefit_rules=benefites_models.Benefits.objects.filter(designation=employee.designation)
                    for item in benefit_rules:
                        if item.benefit_type.benefit_types =='earning':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable+=conveyance
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable+=medical
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                        elif item.benefit_type.benefit_types =='deductions':
                            if item.benefit_type.name=='basic':
                                basic=global_function.basic_calculation(employee)
                                basic=round(basic)
                                net_payable-=basic
                                deduction+=basic
                            elif item.benefit_type.name=='house_rent':
                                house_rent=global_function.house_rent(employee)
                                house_rent=round(house_rent)
                                net_payable-=house_rent
                                deduction+=house_rent
                            elif item.benefit_type.name=='conveyance':
                                conveyance=global_function.conveyance_allowance(employee)
                                conveyance=round(conveyance)
                                net_payable-=conveyance
                                deduction+=conveyance
                            elif item.benefit_type.name=='food':
                                food=global_function.food_allowance(employee)
                                food=round(food)
                                net_payable+=food
                                deduction+=food
                            elif item.benefit_type.name=='medical':
                                medical=global_function.medical_allowance(employee)
                                medical=round(medical)
                                net_payable-=medical
                                deduction+=medical
                    try:
                        holidays_absent = global_function.holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch)
                        # ###print('holidays_absent',holidays_absent)
                    except:
                        pass
                    total_weekend_of_month = global_function.partial_new_employee_total_weekend_of_month(year,att_from_date,att_to_date, branch, employee)
                    print('total_weekend_of_month',total_weekend_of_month)
                    
                    # total_general_holiday_of_month = global_function.total_general_holiday_of_month(year,month)
                    
                    total_general_holiday_of_month = len_of_holiday_month - len(total_weekend_of_month)
                    
                    # per_month_over_time = global_function.per_month_over_time(attendance_logs, total_holidays_date)
                    
                    
                    total_working_days = global_function.total_working_days(num_days_of_month,len_of_holiday_month)
                    
                    
                    # total_absent = global_function.new_employee_total_absent(employee,attendance_logs, leaves_of_month_date_list, total_holidays_date, num_days_of_month)+holidays_absent
                    employee_context = report_global_function.partial_single_employee_attendance_parameters(employee, att_from_date,att_to_date, year)
                    total_absent = employee_context['total_absent']
                    per_month_over_time = 0
                    
                    

                    joining_date_before_absent = global_function.joining_date_before_absent(year,month,employee)
                    ###print('joining_date_before_absent',joining_date_before_absent)
                    regular_absent = total_absent - joining_date_before_absent
                    # regular_absent = 0
                    ###print('regular_absent',regular_absent)
                    try:
                        gross_without_benefit = employee.gross_salary - food - medical - conveyance
                    except ValueError:
                        context = {
                            'form': form,
                            'notification':notification,
                            'user_permission_list': user_permission_list,
                        }
                        messages.error(request, f'Sorry Plese Set benefit {employee.designation.name_en}')
                        return render(request, 'payroll/partial_salary_sheet/new_employee/multiple_salary_sheet_create.html', context)
                    

                    over_time_payable = 0.0
                    over_time_rate = 0.0
                    
                    if employee.over_time == 'Eligible':
                        over_time_calculation_dict = global_function.over_time_calculation(per_month_over_time, basic, employee.gross_salary, gross_without_benefit, over_time_calculation,employee)
                        over_time_payable = over_time_calculation_dict['overtime_payable']
                        over_time_rate = over_time_calculation_dict['over_time_rate']
                    
                    per_month_before_time_dict = global_function.per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    per_month_before_out_time = per_month_before_time_dict['hour']
                    per_month_before_out_days = per_month_before_time_dict['days']
                    
                    
                    
                    per_month_late_time_dict = global_function.per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                    
                    per_month_late_time = per_month_late_time_dict['hour']
                    per_month_late_days = per_month_late_time_dict['days']

                        
                    late_time = (round(per_month_late_time) * 60) + int((per_month_late_time - round(per_month_late_time)) * 100)
                    
                    before_time = (round(per_month_before_out_time) * 60) + int((per_month_before_out_time - round(per_month_before_out_time)) * 100)
                    
                    absent_penalty_amount_new_employee = global_function.absent_penalty_new_employee_calculation(year, month, joining_date_before_absent, employee.gross_salary)
                    regular_absent_penalty_amount = global_function.new_employee_absent_penalty_calculation_basic(year, month, regular_absent, basic)
                    absent_penalty_amount = regular_absent_penalty_amount+absent_penalty_amount_new_employee
                    
                    on_which_penalty='basic' 
                    total_late_time=late_time+before_time
                    late_penalty_deduction = global_function.late_time_penalty_calculation(late_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_late_days,mercy_days,total_late_time)

                    before_time_penalty_deduction = global_function.before_out_time_penalty_calculation(before_time, mercy_time, on_which_penalty, deduction_process, basic, employee.gross_salary, gross_without_benefit, employee.shift_name, per_month_before_out_days,mercy_days,total_late_time)


                    # total_present_day = global_function.new_employee_total_present(attendance_logs,leaves_of_month_date_list,total_holidays_date)
                    total_present_day = employee_context['total_present']

                    temp_gross=(employee.gross_salary)/30
                    demo_gross=temp_gross*num_days_of_month

                        # payable_taka = (demo_gross) - (absent_penalty_amount)
                    total_salary = (demo_gross) - (absent_penalty_amount)
                    
                    previous_absent = joining_date_before_absent
                    joing_after_absent = total_absent - joining_date_before_absent
                    
                    payable_taka = (demo_gross) - (absent_penalty_amount)
                    over_time_payable_taka = over_time_payable
                    total_salary = payable_taka + over_time_payable_taka - stamp
                    if payroll_models.PartialSalarySheets.objects.filter(year=year, month=month, employee__id = employee.id).exists():
                        messages.error(request, f'Error:{employee.name_en} Sorry This Month SalarySheets Alrady Exist!!')
                        continue
                    create_salary_sheet = payroll_models.PartialSalarySheets.objects.create(employee=employee, department=employee.department, designation = employee.designation, mother_organization=employee.mother_organization, sister_organization = employee.sister_organization, branch=employee.branch,total_working_day= total_working_days,total_present_day = total_present_day, weekly_holiday = len(total_weekend_of_month), general_holiday = total_general_holiday_of_month, cl=leave_dict['CL'], ml=leave_dict['ML'], ol=leave_dict['OL'], el=leave_dict['EL'],sl=leave_dict['SL'], ul=leave_dict['UL'], basic = basic, house_rent = house_rent, food = food,conveyance=conveyance, medical = medical , gross_salary = employee.gross_salary, absent_day = total_absent, over_time_hours = math.floor(per_month_over_time), over_time_payable_taka = over_time_payable, over_time_rate = over_time_rate,year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = 'gross', on_which_penalty_provision = 'gross', deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction,before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = 'new employee',holidays_absent = holidays_absent,late_count = late_count, work_place = employee.work_place) 
                    employee_salary_sheet_dict = {
                            'salary_sheet':create_salary_sheet,
                            'payable_taka': payable_taka,
                            'total_salary': math.floor(total_salary),
                            'previous_absent': previous_absent,
                            'joing_after_absent': joing_after_absent
                        }
                    salary_sheet_list.append(employee_salary_sheet_dict)
                create_salary_sheet = payroll_models.PartialSalarySheets.objects.filter(month=month, year=year)
                context = {
                    'form': form,
                    'salary_sheet_list':salary_sheet_list,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    
                    }
                messages.success(request, 'Success: Salary Sheet created!!')
                return render(request, 'payroll/partial_salary_sheet/new_employee/multiple_salary_sheet_create.html', context)

        context = {
            'form': form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            } 
        return render(request, 'payroll/partial_salary_sheet/new_employee/multiple_salary_sheet_create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')




@login_required    
def manual_leftee_employees_salary_sheet_create_view(request):
    print('safdf')
    user_permission_list = has_permissions(request)
    if 'salary_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            form = payroll_forms.MotherAdminLefteeManualSalarySheetForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
        elif request.user.user_type == 'Sister_Organization_admin':
            form = payroll_forms.SisterAdminLefteeManualSalarySheetForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            form.fields['employee'].queryset = employee_models.Employees.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = payroll_forms.BranchAdminManualLefteeSalarySheetForm()
            form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            form = payroll_forms.SupperAdminLefteeManualSalarySheetForm()
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
        
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = payroll_forms.MotherAdminLefteeManualSalarySheetForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = payroll_forms.SisterAdminLefteeManualSalarySheetForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = payroll_forms.BranchAdminManualLefteeSalarySheetForm(request.POST)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
                
                
            elif request.user.is_superuser == True:
                form = payroll_forms.SupperAdminLefteeManualSalarySheetForm(request.POST)
                
            if form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = branch_models.Branches.objects.filter(sister_organization_id__id = request.user.sister_organization.id)
                year = form.cleaned_data['year']
                month = form.cleaned_data['month']
                employee = form.cleaned_data['employee']
                mercy_time = form.cleaned_data['mercy_time']
                mercy_days = form.cleaned_data['mercy_days']
                stamp = form.cleaned_data['stamp']
                deduction_process = form.cleaned_data['deduction_process']
                # late_count = form.cleaned_data['late_count']
                late_count = False
                year = int(year)
                month = int(month)
                num_days_of_month = global_function.total_day_of_month(year, month)
                first_date=test_date(int(year),int(month),1)  
                last_day = calendar.monthrange(year, month)[1]
                last_date_of_salary_month = date(year, month, last_day)    
                #print('inputa_date',input_date)             
                # try:
                over_time_calculation = over_time_models.OverTimeSetup.objects.get(is_active=True, branch__id = branch.id)
                leftees=employee_models.LefteeSheet.objects.filter(employee__id=employee.id, leftee_date__month=month, leftee_date__year=year).exclude(employee__joining_date__gt=last_date_of_salary_month)
                if len(leftees) == 0:
                    context = {
                    'form': form,
                    'notification':notification
                    }
                    messages.error(request, f'This emloyee not leftee or resing {employee}')
                    return render(request, 'payroll/salary_sheet/manual_leftee_employee/multiple_salary_sheet_create.html', context)
                elif leftees != None:
                    salary_sheet_list = []
                    for leftee in leftees:
                        employee = leftee.employee
                        branch = leftee.branch
                        total_present_day=0
                        total_weekend_of_month=0
                        total_general_holiday_of_month=0
                        basic=0
                        house_rent=0
                        food = 0
                        conveyance=0
                        medical=0 
                        total_absent=0
                        per_month_over_time = 0
                        over_time_payable = 0
                        over_time_rate = 0
                        
                        attendance_logs = attendance_log_models.AttendanceLogs.objects.filter(employee__id = employee.id, date__year=year, date__month=month,log_deleted = False,date__gt = employee.joining_date, date__lt = leftee.leftee_date)
                        total_holiday_of_month_list = global_function.leftee_employee_total_holiday_of_month_list(year, month, branch, employee,leftee)


                        leaves_of_month_list = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__lt=leftee.leftee_date, from_date__year=year,from_date__gt = employee.joining_date).exclude(leave_type = 'UL')
                        leaves_of_month_date_list = []
                        temp= []
                        for leave in leaves_of_month_list:
                            from_date = leave.from_date
                            to_date = leave.to_date
                            
                            # leaves_of_month_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(from_date,to_date)]
                            temp += [d for d in pandas.date_range(from_date,to_date)]

                        temp_list = []
                            
                        for item in set(temp):
                            if item.month == month:
                                temp_list.append(item)
                            else:
                                continue
                        
                        for item in temp_list:
                            leaves_of_month_date_list.append(item.strftime("%Y-%m-%d"))

                        del temp
                        del temp_list
                        
                        total_holidays_date = []
                        for holiday in total_holiday_of_month_list:
                            if str(holiday.date) not in leaves_of_month_date_list:
                                total_holidays_date.append(holiday.date)
                            
                        # len_of_holiday_month = len(total_holiday_of_month_list)
                        len_of_holiday_month = len(total_holidays_date)
                            
                        
                    
                        
                        
                        
                        # try:
                        
                        leave_dict=global_function.salary_leave_calculation(employee, month, year)                   
                        # except:
                        #     continue
                        # try:
                        
                        net_payable=0
                        deduction=0
                        benefit_rules=benefites_models.Benefits.objects.filter(designation=leftee.employee.designation)
                        
                        for item in benefit_rules:
                            if item.benefit_type.benefit_types =='earning':
                                if item.benefit_type.name=='basic':
                                    basic=global_function.basic_calculation(leftee.employee)
                                    basic=round(basic)
                                    net_payable+=basic
                                elif item.benefit_type.name=='house_rent':
                                    house_rent=global_function.house_rent(leftee.employee)
                                    house_rent=round(house_rent)
                                    net_payable+=house_rent
                                elif item.benefit_type.name=='conveyance':
                                    conveyance=global_function.conveyance_allowance(leftee.employee)
                                    conveyance=round(conveyance)
                                    net_payable+=conveyance
                                elif item.benefit_type.name=='medical':
                                    medical=global_function.medical_allowance(leftee.employee)
                                    medical=round(medical)
                                    net_payable+=medical
                                elif item.benefit_type.name=='food':
                                    food=global_function.food_allowance(leftee.employee)
                                    food=round(food)
                                    net_payable+=food
                            elif item.benefit_type.benefit_types =='deductions':
                                if item.benefit_type.name=='basic':
                                    basic=global_function.basic_calculation(leftee.employee)
                                    basic=round(basic)
                                    net_payable-=basic
                                    deduction+=basic
                                elif item.benefit_type.name=='house_rent':
                                    house_rent=global_function.house_rent(leftee.employee)
                                    house_rent=round(house_rent)
                                    net_payable-=house_rent
                                    deduction+=house_rent
                                elif item.benefit_type.name=='conveyance':
                                    conveyance=global_function.conveyance_allowance(leftee.employee)
                                    conveyance=round(conveyance)
                                    net_payable-=conveyance
                                    deduction+=conveyance
                                elif item.benefit_type.name=='food':
                                    food=global_function.food_allowance(leftee.employee)
                                    food=round(food)
                                    net_payable+=food
                                    deduction+=food
                                elif item.benefit_type.name=='medical':
                                    medical=global_function.medical_allowance(leftee.employee)
                                    medical=round(medical)
                                    net_payable-=medical
                                    deduction+=medical
                        
                        holidays_absent = global_function.holiday_absent(employee, leaves_of_month_date_list, total_holidays_date, branch)
                    
                        total_weekend_of_month = global_function.leftee_employee_total_weekend_of_month(year, month, branch, employee,leftee,leaves_of_month_date_list)


                
                        


                        total_general_holiday_of_month = len_of_holiday_month - (total_weekend_of_month)
                        
                        # per_month_over_time = global_function.per_month_over_time(attendance_logs, total_holidays_date)
                        
                        
                        total_working_days = global_function.total_working_days(num_days_of_month,len_of_holiday_month)
                        
                        
                        # total_absent = global_function.new_employee_total_absent(employee,attendance_logs, leaves_of_month_date_list, total_holidays_date, num_days_of_month) + holidays_absent
                        employee_context = report_global_function.single_employee_attendance_parameters(employee, month, year)
                        total_absent = form.cleaned_data['absent_day']
                        per_month_over_time = form.cleaned_data['over_time_hours']


                        ###print("total_absent", total_absent)


                        leftee_date_after_absent = form.cleaned_data['After_Leftee']
                        ###print("leftee_date_after_absent",leftee_date_after_absent)
                        # ###print("leftee_date_after_absent",leftee_date_after_absent)
                        regular_absent = total_absent - leftee_date_after_absent
                        # regular_absent = 0

                        
                        gross_without_benefit = leftee.employee.gross_salary - food - medical - conveyance
                        

                        over_time_payable = 0.0
                        over_time_rate = 0.0
                        
                        if leftee.employee.over_time == 'Eligible':
                            over_time_calculation_dict = global_function.over_time_calculation(per_month_over_time, basic, employee.gross_salary, gross_without_benefit, over_time_calculation,employee)
                            over_time_payable = over_time_calculation_dict['overtime_payable']
                            over_time_rate = over_time_calculation_dict['over_time_rate']
                        
                        
                        per_month_before_time_dict = global_function.per_month_before_out_time_penalty(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                        per_month_before_out_time = per_month_before_time_dict['hour']
                        per_month_before_out_days = per_month_before_time_dict['days']
                        
                        per_month_late_time_dict = global_function.per_month_late_time(attendance_logs, total_holidays_date, leaves_of_month_date_list)
                        per_month_late_time = per_month_late_time_dict['hour']
                        per_month_late_days = per_month_late_time_dict['days']

                            
                        late_time = (int(per_month_late_time) * 60) + ((per_month_late_time - int(per_month_late_time)) * 100)
                        before_time = (round(per_month_before_out_time) * 60) + int((per_month_before_out_time - round(per_month_before_out_time)) * 100)
                        
                        absent_penalty_amount_new_employee = global_function.absent_penalty_leftee_employee_calculation(year, month, leftee_date_after_absent, leftee.employee.gross_salary)
                        
                        regular_absent_penalty_amount = global_function.leftee_employee_absent_penalty_calculation_basic(year, month, regular_absent, basic)
                        
                        absent_penalty_amount = regular_absent_penalty_amount+absent_penalty_amount_new_employee
                        
                        total_late_time=late_time+before_time
                        late_penalty_deduction = global_function.late_time_penalty_calculation(late_time, mercy_time, 'basic', deduction_process, basic, leftee.employee.gross_salary, gross_without_benefit, leftee.employee.shift_name, per_month_late_days,mercy_days,total_late_time)
                        
                        before_time_penalty_deduction = global_function.before_out_time_penalty_calculation(before_time, mercy_time, 'basic', deduction_process, basic, leftee.employee.gross_salary, gross_without_benefit, leftee.employee.shift_name, per_month_before_out_days,mercy_days,total_late_time)
                        
                        # total_present_day = global_function.total_present(attendance_logs, leaves_of_month_date_list, total_holidays_date)
                        total_present_day = form.cleaned_data['total_present_day']

                    
                        
                        total_salary = (leftee.employee.gross_salary) - (absent_penalty_amount)
                        
                        general_absent = leftee_date_after_absent
                        ####print("leftee_date_after_absent",leftee_date_after_absent)
                        left_after_absent = total_absent - leftee_date_after_absent
                        ###print("left_after_absent",left_after_absent)
                        
                        payable_taka = (leftee.employee.gross_salary) - (absent_penalty_amount)
                        over_time_payable_taka = over_time_payable
                        total_salary = payable_taka + over_time_payable_taka - stamp
                        
                        if payroll_models.SalarySheets.objects.filter(year=year, month=month, employee__id=leftee.employee.id).exists():
                            messages.error(request, 'Error: Sorry This Month SalarySheets Alrady Exist!!')
                            continue
                        if leftee.leftee_date.date() == first_date.date():
                            print('as')
                        else: 
                            create_salary_sheet = payroll_models.SalarySheets.objects.create(
                                employee=leftee.employee, department=leftee.department, designation=leftee.designation, mother_organization=leftee.mother_organization, sister_organization = leftee.sister_organization, branch=leftee.branch,total_working_day= total_working_days,total_present_day = total_present_day, weekly_holiday = (total_weekend_of_month), general_holiday = total_general_holiday_of_month, cl=leave_dict['CL'], ml=leave_dict['ML'], ol=leave_dict['OL'], el=leave_dict['EL'],sl=leave_dict['SL'], ul=leave_dict['UL'], basic = basic, house_rent = house_rent, food = food,conveyance=conveyance, medical = medical , gross_salary = leftee.employee.gross_salary, absent_day = total_absent, over_time_hours = math.floor(per_month_over_time),           over_time_payable_taka = math.floor(over_time_payable), over_time_rate = over_time_rate,
                                year=year, month=month, mercy_time = mercy_time, mercy_days=mercy_days, stamp = stamp, on_which_penalty_permanent = 'gross', on_which_penalty_provision = 'gross', deduction_process = deduction_process, late_penalty_amount = late_penalty_deduction,before_penalty_amount = before_time_penalty_deduction, absent_penalty_amount = absent_penalty_amount, late_time = per_month_late_time, employee_type = leftee.employee.emplyment_status,holidays_absent = holidays_absent,late_count = late_count,work_place = employee.work_place,tax=employee.tax,punch_status=employee.salary_mode
                            )
                        
                            # create_salary_sheet.save()
                            employee_salary_sheet_dict = {
                                'salary_sheet':create_salary_sheet,
                                'payable_taka': math.floor(payable_taka),
                                'total_salary': math.floor(total_salary),
                                'left_after_absent': left_after_absent,
                                'general_absent': general_absent
                            }
                                
                            salary_sheet_list.append(employee_salary_sheet_dict)
                            
                        
                            # messages.success(request, 'Success: Mercy Time created!!')
                            # return HttpResponseRedirect(reverse('salary-sheet-create'))
                            
                        # except:
                        #     pass
                    
                    create_salary_sheet = payroll_models.SalarySheets.objects.filter(month=month, year=year)
                    context = {
                        'form': form,
                        'notification':notification,
                        'salary_sheet_list':salary_sheet_list,
                        'user_permission_list': user_permission_list,
                        }
                    messages.success(request, 'Success: Salary Sheet created!!')
                    return render(request, 'payroll/salary_sheet/manual_leftee_employee/multiple_salary_sheet_create.html', context)

                            
        context = {
            'form': form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            } 
        return render(request, 'payroll/salary_sheet/manual_leftee_employee/multiple_salary_sheet_create.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def night_tiffin_create_salary_sheet_views(request):
    user_permission_list = has_permissions(request)
    if 'salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                #work_place_form = global_forms.SlarayWorkSpaceSeacrhForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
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
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                workplace = search_form.cleaned_data['work_place']
                # print('workplace',workplace)
                num_days = monthrange(int(year), int(month))[1]
                from_date=datetime.datetime(int(year), int(month), int(1))
                to_date=datetime.datetime(int(year), int(month), int(num_days))
                if branch is not None and department is not None and designation is not None and workplace is None:

                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month,salary_submitted=False).order_by('-id')
                    for salary_sheet in salary_sheets:
                        temp_bill=global_function.night_and_tiffin_bill_calculations(from_date,to_date,salary_sheet.employee,night=True,tiffin=True)
                        if salary_sheet.employee.over_time == "Ineligible":
                            salary_sheet.night_bill=0
                            salary_sheet.tiffin_bill=0
                        else:
                            salary_sheet.night_bill=temp_bill['total_amount_night']
                            salary_sheet.tiffin_bill=temp_bill['total_amount']
                        salary_sheet.save()
                    messages.success(request, 'Success: Night Tiffin Bill created!!')
                    context = {
                        'search_form': search_form,
                        'year_month_wise_form': year_month_wise_form,
                    }
                    return render(request,'payroll/night_tiffin/create.html', context)
                
                elif branch is not None and department is not None and designation == None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month,salary_submitted=False).order_by('-id')
                    for salary_sheet in salary_sheets:
                        temp_bill=global_function.night_and_tiffin_bill_calculations(from_date,to_date,salary_sheet.employee,night=True,tiffin=True)
                        if salary_sheet.employee.over_time == "Ineligible":
                            salary_sheet.night_bill=0
                            salary_sheet.tiffin_bill=0
                        else:
                            salary_sheet.night_bill=temp_bill['total_amount_night']
                            salary_sheet.tiffin_bill=temp_bill['total_amount']
                        salary_sheet.save()
                    messages.success(request, 'Success: Night Tiffin Bill created!!')
                    context = {
                        'search_form': search_form,
                        'year_month_wise_form': year_month_wise_form,
                    }
                    return render(request,'payroll/night_tiffin/create.html', context)
                
                elif branch is not None and department is None and designation is None and workplace is None:
                    
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month).order_by('-id')
                    salary_sheets_update = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month).update(night_bill=0,tiffin_bill=0)
                   
                    for salary_sheet in salary_sheets:
                        temp_bill=global_function.night_and_tiffin_bill_calculations(from_date,to_date,salary_sheet.employee,night=True,tiffin=True)
                        if salary_sheet.employee.over_time == "Ineligible":
                            salary_sheet.night_bill=0
                            salary_sheet.tiffin_bill=0
                        else:
                            salary_sheet.night_bill=temp_bill['total_amount_night']
                            salary_sheet.tiffin_bill=temp_bill['total_amount']
                        salary_sheet.save()
                    messages.success(request, 'Success: Night Tiffin Bill created!!')
                    context = {
                        'search_form': search_form,
                        'year_month_wise_form': year_month_wise_form,
                    }
                    return render(request,'payroll/night_tiffin/create.html', context)
                elif branch is not None and department is None and designation is None and workplace is not None:
                    workplace= working_place_models.WorkingPlace.objects.get(id=workplace.id)
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month,employee__working_place__id=workplace.id)
                   
                    for salary_sheet in salary_sheets:
                        temp_bill=global_function.night_and_tiffin_bill_calculations(from_date,to_date,salary_sheet.employee,night=True,tiffin=True)
                        if salary_sheet.employee.over_time == "Ineligible":
                            salary_sheet.night_bill=0
                            salary_sheet.tiffin_bill=0
                        else:
                            salary_sheet.night_bill=temp_bill['total_amount_night']
                            salary_sheet.tiffin_bill=temp_bill['total_amount']
                        salary_sheet.save()
                    messages.success(request, 'Success: Night Tiffin Bill created!!')
                    context = {
                        'search_form': search_form,
                        'year_month_wise_form': year_month_wise_form,
                    }
                    return render(request,'payroll/night_tiffin/create.html', context)
            
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'payroll/night_tiffin/create.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 



@login_required
def dibursement_bank_salary_crud(request):
    user_permission_list = has_permissions(request)
    if 'bank_salary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                
                form = global_forms.SuperUserFinalSaalrySearchForms(request.POST)
                date_form=global_forms.FianlsuuperuserSalaryYearMonthWiseForm(request.POST)
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    disbursement_status=date_form.cleaned_data['disbursement_status']
                 

                        
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)

                    grant_total=0
                    employee_list=payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,disbursement_status=disbursement_status).order_by('employee__employee_code')

                    bank_salary_list=[]
                    
                    sub_total=0
                    for employee in employee_list:
                        salary_report=[]
                        salary_report.append(employee.employee.department.name_en)
                        
                        total_payable=employee.payable_taka['total_payable_taka']
                        total_payable=math.floor(total_payable)
                        grant_total+=total_payable
                        salary_report.append(sub_total)
                        salary_report.append(total_payable)
                        salary_report.append(employee)
                        salary_report.append(employee.employee.employee_code)
                        salary_report.append(employee.department)
                        salary_report.append(employee.designation)
                        salary_report.append(employee.employee.rocket_number)
                        salary_report.append(employee.employee.bank_ac)
                        total_present=employee.total_present_day
                        salary_report.append(total_present)
                        salary_report.append(employee.gross_salary)
                        bank_salary_list.append(salary_report)

                    context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'grant_total':grant_total}

                    return render(request, 'report_app/bank_salary_report/retrieve_index.html', context)  
                else:
                    print("THIS IS GETTING ERROR")
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdmin_final_SearchForms(request.POST)
                date_form=global_forms.FianlSalaryYearMonthWiseForm(request.POST)
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    disbursement_status=form.cleaned_data['disbursement_status']
                  
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)

                    department_temp=[]
                    grant_total=0
                    employee_list=payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,disbursement_status=disbursement_status).order_by('employee__employee_code')
                
                    bank_salary_list=[]
                    sub_total=0
                    for employee in employee_list:
                        salary_report=[]
                        salary_report.append(employee.employee.department.name_en)
                        total_payable=employee.payable_taka['total_payable_taka']
                        total_payable=math.floor(total_payable)
                        grant_total+=total_payable
                        salary_report.append(sub_total)
                        salary_report.append(total_payable)
                        salary_report.append(employee)
                        salary_report.append(employee.employee.employee_code)
                        salary_report.append(employee.department)
                        salary_report.append(employee.designation)
                        salary_report.append(employee.employee.rocket_number)
                        salary_report.append(employee.employee.bank_ac)
                        total_present=employee.total_present_day
                        salary_report.append(total_present)
                        salary_report.append(employee.gross_salary)
                        bank_salary_list.append(salary_report)
                    context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'month':month,'year':year}

                    return render(request, 'report_app/bank_salary_report/retrieve_index.html', context)    
                else:
                    print(form.errors, date_form.errors)

        else:
            
            if request.user.is_superuser==True:
                form = global_forms.SuperUserFinalSaalrySearchForms()
                date_form=global_forms.FianlsuuperuserSalaryYearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
                return render(request, 'report_app/bank_salary_report/retrieve_index.html', context)
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdmin_final_SearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=global_forms.FianlSalaryYearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
                return render(request, 'report_app/bank_salary_report/retrieve_index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    



@login_required
def salary_sheet_retrieve_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'salary_sheet_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            selected_salary_sheet = payroll_models.SalarySheets.objects.filter(id=pk).update(disbursement_status='not_disbursed')
            messages.success(request, 'Salary Sheet is retrieve')
            return redirect('dibursement-crud')
        except ValueError:
            messages.error(request, 'retrieve is not possible')
            return HttpResponseRedirect(reverse('dibursement-crud'))
    else:
        return render(request, 'permission_app/permission_denied/index.html')