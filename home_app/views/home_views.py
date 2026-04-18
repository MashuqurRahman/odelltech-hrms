from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from mother_organization_app.models import mother_organization_models,sister_organization_models,branch_models
from hr_app.models import employee_models,leave_models,holiday_setup_models,movement_models
from support.models import support_models
from attendance_app.models import attendance_log_models
from ..views import global_function
from datetime import date
from django.db.models import Sum,Count
import pandas
import pandas as pd
import datetime
import calendar
from payroll_app.models import payroll_models,increment_models,advance_salary_models,personal_loan_models
from django.core.exceptions import ObjectDoesNotExist
from permission_app.views.permission_function import has_permissions
from django.shortcuts import render,redirect, get_object_or_404
import math

from accounts_app.models import organization_models,f_nd_b_user_models
from merchant_app.models import style_models,merchant_team_user_models,quotations_models,purchase_order_models,advance_adjustment_models,sales_contract_models

from datetime import  timedelta
from commercial_app.views import user_global_function
from django.db.models import Q
# from payroll_app.views import global_function
# Create your views here.
from f_nd_b_app.models import back_to_back_models,files_models
from merchant_app.models import btb_opening_request_models,budget_models
from merchant_app.views import global_function as merchant_global_function
from f_nd_b_app.models import back_to_back_models,files_models,f_nd_b_export_request_models
from merchant_app.models import btb_opening_request_models,budget_models

@login_required
def HRHomeView(request):
    user_permission_list = has_permissions(request)
    if request.user.user_mode == 'regular_mode':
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
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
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
            #print('employee_list',employee_list)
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
                employee=employee_models.Employees.objects.get(mother_organization__id=mother_organization.id,user=user)
                print('employee',employee)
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
                #print('employee',employee)
                holiday=holiday_setup_models.Holidays.objects.filter(date__month=current_month,branch__id=request.user.branch.id, date__year = current_year).order_by('id')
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
                if current_month == 1:
                    salary_month=12
                    salary_year=current_year-1
                elif current_month == 2:
                    salary_month=1
                    salary_year=current_year
                else:
                    salary_month=current_month-1
                    salary_year=current_year
                employee_list=payroll_models.SalarySheets.objects.filter(employee__id=employee.id,month=salary_month,year=salary_year).order_by('employee__employee_code')
                department_temp=[]
                grant_total=0
                bank_salary_list=[]
                sub_total=0
                for employee in employee_list:
                    salary_report=[]
                    salary_report.append(employee.employee.department.name_en)
                    
                    payable_taka = employee.gross_salary - (employee.absent_penalty_amount)
                    over_time_payable_taka = 0.0
                
                    if employee.employee.over_time == 'Eligible':
                        over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                    # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                    tax=employee.tax
                    if employee.tax is None:
                        tax=0
                    lunch_bill_amount=employee.lunch_bill
                    if employee.lunch_bill is None:
                        lunch_bill_amount=0
                    late_amount=0
                    if employee.late_count == True:  
                        late_amount=employee.late_penalty_amount
                    advance_salary=0
                    try:
                        temp=advance_salary_models.AdvanceSalary.objects.get(employee__id=employee.employee.id,month=month,year=year)
                        advance_salary=temp.amount
                    except:
                        pass

                    loan=0
                    try:
                        temp_loan=personal_loan_models.PersonalLoanInstallment.objects.get(employee__employee__id=employee.employee.id,month=month,year=year)
                        loan=temp_loan.amount
                    except:
                        pass
                    if employee.employee.lunch_bill=='applicable':
                        total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-tax-lunch_bill_amount-employee.stamp-advance_salary-late_amount-loan
                    else:
                        total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-tax-employee.stamp-advance_salary-late_amount-loan
                    total_payable=math.floor(total_payable)
                    sub_total+=total_payable
                    salary_report.append(sub_total)
                    salary_report.append(total_payable)
                    salary_report.append(employee.employee.name_en)
                    salary_report.append(employee.employee.grade)
                    salary_report.append(employee.employee.employee_code)
                    salary_report.append(employee.employee.working_place)
                    salary_report.append(employee.department)
                    salary_report.append(employee.designation)
                    # salary_report.append(employee.employee.rocket_number)
                    salary_report.append(employee.employee.bank_ac)
                    total_present=employee.total_present_day
                    salary_report.append(total_present)
                    total_absent_day=employee.absent_day
                    salary_report.append(int(total_absent_day))
                    
                    salary_report.append(employee.basic)
                    salary_report.append(employee.house_rent)
                    salary_report.append(employee.medical)
                    salary_report.append(employee.conveyance)
                    salary_report.append(employee.food)
                    salary_report.append(employee.gross_salary)
                    salary_report.append(tax)
                    salary_report.append(employee.stamp)
                    salary_report.append(employee.absent_penalty_amount)
                    salary_report.append(late_amount)
                    salary_report.append(advance_salary)
                    salary_report.append(advance_salary+tax+employee.stamp+employee.absent_penalty_amount+late_amount)
                    salary_report.append(employee.gross_salary-(advance_salary+tax+employee.stamp+employee.absent_penalty_amount+late_amount))
                    salary_report.append(int(lunch_bill_amount))
                    salary_report.append(loan)
                    salary_report.append(int(lunch_bill_amount)+loan)
                    salary_report.append(total_payable)
                    
                    bank_salary_list.append(salary_report)
                if employee_list:
                    bank_salary_list.append(sub_total)
                    grant_total+=sub_total
                    department_temp.append(bank_salary_list)
                print(bank_salary_list)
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
                    'department_temp':department_temp,
                    'user_permission_list': user_permission_list,
                    'salary_month': datetime.datetime(1900, int(salary_month), 1).strftime('%B'),
                    'salary_year':salary_year

                }
                return render(request,'deshboard/deshboard.html',context)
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
            return render(request,'deshboard/deshboard.html',context)
    if request.user.user_mode == 'buyer_mode':
        return redirect('buyer-mode-dashbord')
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
        return render(request,'deshboard/deshboard.html',context)


@login_required
def merchant_home_view(request):
    # running_inquiry = style_models.Styles.objects.filter()
    
#     today = datetime.datetime.now().date()
    
    today=datetime.date.today()


    # Calculate the date 30 days ago
    thirty_days_ago = today - timedelta(days=30)
    if request.user.is_superuser == True:        

        try: 
           

            # Use the date range in your query
            working_styles = style_models.Styles.objects.filter(created_date__range=(thirty_days_ago, today), is_cost_submit_status= 'Not Submit')
            inquiry_approvals = style_models.Styles.objects.filter(created_date__range=(thirty_days_ago, today), is_cost_submit_status= 'Pending')
            adjustment_approval = quotations_models.QuotationStyles.objects.filter(quotation_adjustment_submit_status='Pending')
            po_numbers = purchase_order_models.PurchaseOrders.objects.filter(po_receive_date__range = (thirty_days_ago, today) )
            # budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id)

        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_mother_admin':        

        try: 

            working_styles = style_models.Styles.objects.filter(created_date__range=(thirty_days_ago, today), is_cost_submit_status= 'Not Submit',team__mother_organization__id = request.user.mother_organization.id)
            inquiry_approvals = style_models.Styles.objects.filter(created_date__range=(thirty_days_ago, today), is_cost_submit_status= 'Pending',team__mother_organization__id = request.user.mother_organization.id)
            adjustment_approval = quotations_models.QuotationStyles.objects.filter(quotation_adjustment_submit_status='Pending',style__team__mother_organization__id = request.user.mother_organization.id)
            po_numbers = purchase_order_models.PurchaseOrders.objects.filter(po_receive_date__range = (thirty_days_ago, today),style__team__mother_organization__id = request.user.mother_organization.id )




        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
              
    elif request.user.marchant_user_type == 'merchant_sister_admin':

        try: 
            # budget = budget_models.BudgetNames.objects.get(id = budget_id, team__sister_organization__id = request.user.sister_organization.id)
            # budget_style = budget_models.Budgets.objects.filter(budget_name__id = budget_id, sister_organization__id = request.user.sister_organization.id)
            working_styles = style_models.Styles.objects.filter(created_date__range=(thirty_days_ago, today), is_cost_submit_status= 'Not Submit',sister_organization__id = request.user.sister_organization.id)
            inquiry_approvals = style_models.Styles.objects.filter(created_date__range=(thirty_days_ago, today), is_cost_submit_status= 'Pending',team__sister_organization__id = request.user.sister_organization.id)
            adjustment_approval = quotations_models.QuotationStyles.objects.filter(quotation_adjustment_submit_status='Pending',style__team__sister_organization__id = request.user.sister_organization.id)
            po_numbers = purchase_order_models.PurchaseOrders.objects.filter(po_receive_date__range = (thirty_days_ago, today),style__team__sister_organization__id = request.user.sister_organization.id )



        except:
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    
    elif request.user.marchant_user_type == 'merchant_team_admin' or request.user.marchant_user_type == 'merchant_team_regular_user':
        teams =merchant_team_user_models.MerchantTeamsUsers.objects.filter(user = request.user).values_list('team', flat= True)
        
        try: 

            working_styles = style_models.Styles.objects.filter(created_date__range=(thirty_days_ago, today), is_cost_submit_status= 'Not Submit',team__id__in = list(teams))
            inquiry_approvals= style_models.Styles.objects.filter(created_date__range=(thirty_days_ago, today), is_cost_submit_status= 'Pending',team__id__in = list(teams))
            adjustment_approval = quotations_models.QuotationStyles.objects.filter(quotation_adjustment_submit_status='Pending',style__team__id__in = list(teams))
            po_numbers = purchase_order_models.PurchaseOrders.objects.filter(po_receive_date__range = (thirty_days_ago, today),style__team__id__in = list(teams) )




        except Exception as e:
            print("Exception ",e)
            return render(request, 'permission_app/permission_denied/merchant_index.html')
    else:
            return render(request, 'permission_app/permission_denied/merchant_index.html')


    context={
        'working_styles': len(working_styles),
        'inquiry_approvals':len(inquiry_approvals),
        'adjustment_approval':len(adjustment_approval),
        'po_numbers':len(po_numbers)
    }
    return render(request,'deshboard/merchant_dashboard.html',context)


@login_required
def SampleHomeView(request):
    return render(request,'deshboard/sample_deshboard.html')

@login_required
def IEHomeView(request):
    return render(request,'deshboard/ie_dashboard.html')



@login_required
def finance_and_banking_home_view(request):
    btb_opening_requests = btb_opening_request_models.BtbOpeningRequests.objects.filter(Lcs_opening_request__isnull=True)
    new_payment_requests =btb_opening_request_models.BtbPaymentRequests.objects.filter(Q(f_nd_b_submission='submitted_from_merchant') |Q(f_nd_b_submission='received_by_f_nd_b') | Q(f_nd_b_submission='back_to_f_nd_b'))
    pending_budget_filing= budget_models.BudgetNames.objects.filter(management_budget_submit_status='Approved',file_budget_merchant_app__isnull=True)
    total_files = files_models.Files.objects.all()
    total_budget_revision=budget_models.BudgetNames.objects.filter(management_budget_submit_status="Approved",unlock_status=True,file_budget_merchant_app__isnull=False)
    # total_submitted_pi = files_models.BacklogPI.objects.filter(f_nd_b_submission='submitted')
    # total_submitted_pi = files_models.BacklogPI.objects.filter(file__isnull=False, order_no__isnull=False,f_nd_b_submission='submitted')
    total_submitted_pi = files_models.BacklogPI.objects.filter(Q(f_nd_b_submission='submitted', manager_approval_status='Approved', f_nd_b_approval_status='not_submitted', btb_lc_file_old_pi__isnull=True),~Q(management_status='Approved')).order_by('-id','file')
    total_advance_adjustment=advance_adjustment_models.AdvanceAdjustmentRequests.objects.filter(fnb_status='submitted')
    total_bills_realisation=f_nd_b_export_request_models.FnbBExportRequests.objects.filter(submit_to_bill_realistion='submitted',bill_collcation_realisation__isnull=True,actual_due_date__isnull=False)
    total_bills_pending_actual_due_date=f_nd_b_export_request_models.FnbBExportRequests.objects.filter(submit_to_bill_realistion='submitted',bill_collcation_realisation__isnull=True,actual_due_date__isnull=True)

    # file_budget_obj=files_models.BacklogBudgets.objects.filter(budget__isnull=False)
    # print(len(file_budget_obj))
    # for obj in file_budget_obj:
    #     # print('A',obj.new_order_summary)
    #     # print('A',obj.new_order_summary)



    #     buyer_sales_contracts = sales_contract_models.SalesContractBudgets.objects.filter(budget__id=obj.budget.id).values_list('sales_contract',flat=True)
    #     if buyer_sales_contracts.exists():
    #         sc_value = sales_contract_models.BuyerSalesContracts.objects.get(id=buyer_sales_contracts[0]).total_value
    #     else:
    #         sc_value=0
    #     try:
    #         budget = budget_models.BudgetNames.objects.get(id=obj.budget.id)
    #     except:
    #         print('baclogbudget',obj.budget)
    #         continue
    #     #_________________________MATERIAL SECTION_________________________
    #     materials = merchant_global_function.consolidated_budgeted_materials(budget)
    #     consolidated_budgeted_general_accessories = materials['consolidated_budgeted_general_accessories']
    #     total_general_accessory_cost= materials['total_general_accessory_cost']
    #     consolidated_budgeted_thread_accessories = materials['consolidated_budgeted_thread_accessories']
    #     grand_total_accessory_cost=materials['grand_total_accessory_cost']
    #     total_thread_cost = materials['total_thread_cost']
                                
    #     total_budgeted_fabric_cost=materials['total_budgeted_fabric_cost']
    #     consolidated_budgeted_fabrics=materials['consolidated_budgeted_fabrics']

    #     total_wash_cost=materials['total_wash_cost']
    #     consolidated_wash_budgets=materials['consolidated_wash_budgets']
    #     consolidated_embroidery_budgets=materials['consolidated_embroidery_budgets']
    #     consolidated_print_budgets=materials['consolidated_print_budgets']
    #     consolidated_test_budgets=materials['consolidated_test_budgets']
    #     total_test_cost=materials['total_test_cost'] 
    #     total_print_cost=materials['total_print_cost']  
    #     total_embroidery_cost=materials['total_embroidery_cost'] 
    #     #______________________Style Wise Budget and Quoted Quotation Section___________________
    #     quotation_costing_summary = merchant_global_function.style_wise_quotation_costing_summary(obj.budget.id)
    #     style_wise_quotation_summary = quotation_costing_summary['style_wise_summary_list']
    #     grand_quotation_summary = quotation_costing_summary['grand_summary']


    #     #.........................Percentwise Cost Structure....................
    #     grand_total_material_cost = grand_total_accessory_cost+total_budgeted_fabric_cost+total_wash_cost+total_embroidery_cost+total_print_cost+total_test_cost
    #     cost_structure_and_fob_breakdown = merchant_global_function.percentwise_budget_aggregate_data(budget,sc_value, grand_quotation_summary['grand_total_cm'],grand_total_material_cost)
    #     # print('cost_structure_and_fob_breakdown',cost_structure_and_fob_breakdown['total_value_structure']['total_value'])
    #     tolerance = 1

    #     calculated_total = cost_structure_and_fob_breakdown['total_value_structure']['total_value']
    #     backlog_total = obj.new_order_summary['total_sc_value']

    #     if abs(calculated_total - backlog_total) > tolerance:
    #         print(
    #             'mismatch',
    #             # 'budget_name:', obj.budget,
    #             'order:', obj.file,obj.order_no,
    #             'budget_value:', calculated_total,
    #             'backlog_budget:', backlog_total,
                

    #         )
    context = {
        'btb_opening_requests':len(btb_opening_requests),
        'new_payment_requests':len(new_payment_requests),
        'pending_budget_filing':len(pending_budget_filing),
        'total_files':len(total_files),
        'total_budget_revision':len(total_budget_revision),
        'total_submitted_pi': len(total_submitted_pi),
        'total_advance_adjustment':len(total_advance_adjustment),
        'total_bills_realisation':len(total_bills_realisation),
        'total_bills_pending_actual_due_date':len(total_bills_pending_actual_due_date)
    }
    return render(request,'deshboard/finance_and_banking_dashboard.html',context)


@login_required
def payroll_home_view(request):
    return render(request,'deshboard/payroll_dashboard.html')

@login_required
def vat_and_tax_home_view(request):
    return render(request,'deshboard/vat_and_tax_dashboard.html')


@login_required
def petty_cash_home_view(request):
    return render(request,'deshboard/petty_cash_dashboard.html')


# @login_required
# def finance_and_banking_home_view(request):
#     print(request.user)
#     return render(request,'deshboard/account_dashboard.html')

@login_required
def account_user_management_home_view(request):
    return render(request,'deshboard/account_user_management_dashboard.html')

@login_required
def Acount_HomeView(request):
    user_permission=organization_models.AccountUsers.objects.filter(user=request.user).order_by('id')
    print('user_permission',user_permission)
    context={
        'user_permission':user_permission,
    }
    return render(request,'deshboard/acount_landing_page.html',context)

@login_required
def HomeView(request):
    
    user_permission_list = has_permissions(request)
    if request.user.is_superuser == True:
        return render(request,'deshboard/landing_page.html')
    elif request.user.user_type == 'Mother_Organization_admin':
        return render(request,'deshboard/landing_page.html')
    elif request.user.user_type == 'Sister_Organization_admin':
        return render(request,'deshboard/landing_page.html')
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        return render(request,'deshboard/landing_page.html')

@login_required
def demo_deshboard(request):
    print(request.user.user_type)
    if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin' or  request.user.user_type == 'Sister_Organization_admin':
        return render(request, 'deshboard/demo_deshboard.html')
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    



@login_required
def central_management_home_view(request):
    return render(request,'deshboard/central_management_deshboard.html',)

@login_required

def Commercial_HomeView(request):
    user_module_list=user_global_function.com_user_permission_check(request)
    # user_permission=organization_models.AccountUsers.objects.filter(user=request.user).order_by('id')
    # print('user_permission',user_permission)
    totat_order=files_models.BacklogBudgets.running_objects.filter(com_budget__isnull=True).count()
    context={
        'user_module_list':user_module_list,
        'totat_order':totat_order
    }
    return render(request,'deshboard/commercial_dashboard.html',context)
@login_required
def odelltech_dashboard_view(request):
    total_pending = support_models.Support.objects.filter(status='pending').count()
    total_acknowledged = support_models.Support.objects.filter(status='acknowledged').count()
    context = {
        'total_pending': total_pending,
        'total_acknowledged': total_acknowledged,
    }
    return render(request,'deshboard/odelltech_dashboard.html', context)


