from calendar import monthrange
import pandas as pd
import datetime
from django.shortcuts import render
from ..forms import global_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import holiday_setup_models, department_models,employee_models,leave_models
from attendance_app.models import attendance_log_models
from . import global_function
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views import permission_function
from datetime import datetime,timedelta
from datetime import date as today
from django.db.models import Sum,Count
from payroll_app.models import el_payment_models
@login_required
def single_employee_leave_balance_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'single_employee_monthly_attendance_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSingleEmployeeWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_wise_form = global_forms.OnlyYearWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSingleEmployeeWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_wise_form = global_forms.OnlyYearWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSingleEmployeeWiseForms()
            search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_wise_form = global_forms.OnlyYearWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchSingleEmployeeWiseForms()
            year_wise_form = global_forms.OnlyYearWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_wise_form = global_forms.OnlyYearWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_wise_form = global_forms.OnlyYearWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_wise_form = global_forms.OnlyYearWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchSingleEmployeeWiseForms(request.POST)
                year_wise_form = global_forms.OnlyYearWiseForm(request.POST)
                
            if year_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                employee = search_form.cleaned_data['employee']
                year = year_wise_form.cleaned_data['year']
                year_leave = year_wise_form.cleaned_data['year']
                el_balance=None
                current_year_balanc=el_payment_models.ELPayment.objects.filter(employee__id=employee.id,year=year)

                previus_year_balnce=el_payment_models.ELPayment.objects.filter(employee__id=employee.id,year=int(year)-1)
                if previus_year_balnce:
                    el_balance=previus_year_balnce
                if current_year_balanc:
                    el_balance=current_year_balanc   
                if el_balance is None:
                    spent_leave=leave_models.LeaveAplications.objects.filter(status='Approved',leave_type='EL',to_date__year=year,employee=employee).aggregate(Sum('allocated_day'))
                    spent_leave=spent_leave['allocated_day__sum']
                    if spent_leave is None: 
                        spent_leave=0 
                balance_el=[]
                if el_balance:
                    
                    for item in el_balance:
                        temp_el=[]
                        temp_el.append('EL')
                        temp_el.append(item.balance_el)
                        temp_el.append(item.year)
                        spent_leave=leave_models.LeaveAplications.objects.filter(status='Approved',leave_type='EL',to_date__year=year,employee=employee).aggregate(Sum('allocated_day'))
                        spent_leave=spent_leave['allocated_day__sum']

                        if spent_leave is None: 
                            spent_leave=0  
                        temp_el.append(spent_leave)
                        balance=item.balance_el-spent_leave
                        temp_el.append(balance)
                        balance_el.append(temp_el)
                total_leave=leave_models.LeaveAllocations.objects.filter(designation=employee.designation,year=year)
                leave_balance=[]
                for item in total_leave:
                    temp=[]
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

                context = {
                    'employee': employee,
                    'leave_balance':leave_balance,
                    'balance_el':balance_el,
                    'year_wise_form': year_wise_form,
                    'search_form': search_form,
                    'year': year,
                    'branch': branch,
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'report_app/single_leave_balance_report/index.html', context)
                
        context = {
            'year_wise_form': year_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/single_leave_balance_report/index.html', context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 

def single_employee_leave_balance_reports_details_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'single_employee_monthly_attendance_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSingleEmployeeWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_wise_form = global_forms.OnlyYearWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSingleEmployeeWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_wise_form = global_forms.OnlyYearWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSingleEmployeeWiseForms()
            search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_wise_form = global_forms.OnlyYearWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchSingleEmployeeWiseForms()
            year_wise_form = global_forms.OnlyYearWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_wise_form = global_forms.OnlyYearWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_wise_form = global_forms.OnlyYearWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_wise_form = global_forms.OnlyYearWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchSingleEmployeeWiseForms(request.POST)
                year_wise_form = global_forms.OnlyYearWiseForm(request.POST)
                
            if year_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                employee = search_form.cleaned_data['employee']
                year = year_wise_form.cleaned_data['year']

                el_balance=None
                current_year_balanc=el_payment_models.ELPayment.objects.filter(employee__id=employee.id,year=year)

                previus_year_balnce=el_payment_models.ELPayment.objects.filter(employee__id=employee.id,year=int(year)-1)
                if previus_year_balnce:
                    el_balance=previus_year_balnce
                if current_year_balanc:
                    el_balance=current_year_balanc   
                if el_balance is None:
                    spent_leave=leave_models.LeaveAplications.objects.filter(status='Approved',leave_type='EL',to_date__year=year,employee=employee).aggregate(Sum('allocated_day'))
                    spent_leave=spent_leave['allocated_day__sum']
                    if spent_leave is None: 
                        spent_leave=0 
                balance_el=[]
                if el_balance:
                    
                    for item in el_balance:
                        temp_el=[]
                        temp_el.append('EL')
                        temp_el.append(item.balance_el)
                        temp_el.append(item.year)
                        spent_leave=leave_models.LeaveAplications.objects.filter(status='Approved',leave_type='EL',to_date__year=year,employee=employee).aggregate(Sum('allocated_day'))
                        spent_leave=spent_leave['allocated_day__sum']

                        if spent_leave is None: 
                            spent_leave=0  
                        temp_el.append(spent_leave)
                        balance=item.balance_el-spent_leave
                        temp_el.append(balance)
                        balance_el.append(temp_el)
                report_list = []
                total_leave=leave_models.LeaveAllocations.objects.filter(designation=employee.designation,year=year)
                leaves = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__year=year)
                for leave in leaves:
                    user_dict = {}
                    user_dict['code'] = employee.employee_code
                    user_dict['name'] = employee.name_en
                    user_dict['designation'] = employee.designation.name_en
                    user_dict['type'] = leave.leave_type
                    user_dict['to_date'] = leave.to_date
                    user_dict['from_date'] = leave.from_date
                    user_dict['leaves'] = leave.allocated_day
                    report_list.append(user_dict)
                leave_balance=[]
                for item in total_leave:
                    temp=[]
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
                context = {
                    'employee': employee,
                    'leave_balance':leave_balance,
                    'balance_el':balance_el,
                    'year_wise_form': year_wise_form,
                    'search_form': search_form,
                    'year': year,
                    'branch': branch,
                    'report_list':report_list,
                    'user_permission_list': user_permission_list,
                }
                return render(request, 'report_app/single_leave_balance_report/details_index.html', context)
                
        context = {
            'year_wise_form': year_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/single_leave_balance_report/details_index.html', context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 



def single_employee_attendance_parameters(employee, month, year):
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
                print(employee.emplyment_status)

                if employee.emplyment_status == 'resign' or employee.emplyment_status == 'left':
                    left_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id)
                    print("Leftee Date", left_employee)
                    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month,date__gte = employee.joining_date, date__lte = left_employee.leftee_date,  branch__id = employee.branch.id)
                for holiday in holidays:
                    holiday_date.append(holiday.date)
                    print(holiday.date)
                
               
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
                
                leave_type_date = global_function.leave_date_type_wise(employee,int(month_number),int(year_leave))
                   

                cl_date_list=leave_type_date['CL']
                ml_date_list=leave_type_date['ML']
                sl_date_list=leave_type_date['SL']
                el_date_list=leave_type_date['EL']
                ol_date_list=leave_type_date['OL']
                ul_date_list=leave_type_date['UL']

                all_leave_list = cl_date_list+ml_date_list+sl_date_list+el_date_list+ol_date_list
                temp_list = []
                for item in all_leave_list:
                        
                        if int(datetime.strptime(item, '%Y-%m-%d').month) == int(month):
                            temp_list.append(datetime.strptime(item, '%Y-%m-%d').date())
                        
                all_leave_list = temp_list
                
                
                holiday_count =0
                for item in holiday_date:
                    if item in all_leave_list:
                        continue
                    else:
                        holiday_count+=1
                


                for attendance in atttendances_list:
                    user_dict = {}
                    temp = {}

                   
                    
                    if attendance.date in date_list and attendance.date not in all_leave_list:
                        user_dict['date'] = f'{attendance.date}   {attendance.date.strftime("%A")}'
                        status = global_function.day_of_status(attendance)
                        # if attendance.
                        
                        if status !='A' and attendance.date not in holiday_date :
                            total_present+=1
                            physical_present+=1
                            
                       
                        user_dict['status'] = status
                        user_dict['in_time'] = attendance.in_time.time
                        user_dict['out_time'] = attendance.out_time.time
                        user_dict['over_time'] = attendance.date
                        user_dict['created_by'] = attendance.created_by
                        user_dict['updated_by'] = attendance.updated_by
                        user_dict['input_method'] = attendance.input_method
                        
                        over_time = global_function.per_day_over_time(attendance, holiday=False)
                        total_over_time+=over_time
                        mm,ss=divmod(over_time, 60)
                        hh,mm = divmod(mm, 60)
                        
                        user_dict['over_time'] = f'{hh}h {mm}m'
                        
                        working_time = global_function.perday_working(attendance)
                        
                        mm,ss=divmod(working_time, 60)
                        hh,mm = divmod(mm, 60)
                        user_dict['Working_time'] = f'{hh}h {mm}m'
                        total_seconds = total_seconds+ss
                        
                        
                        if attendance.date in holiday_date:
                            
                            user_dict['status'] = "H"
                            
                            total_present+=1
                            print("Total Present ", total_present)

                            over_time = global_function.per_day_over_time(attendance, holiday=True)
                            total_over_time+=over_time
                            mm,ss=divmod(over_time, 60)
                            hh,mm = divmod(mm, 60)
                            total_seconds = total_seconds+ss
                            
                            user_dict['over_time'] = f'{hh}h {mm}m'
                            user_dict['Working_time'] = f'{00}h {00}m'
                        date_list.remove(attendance.date)
                        report_dict[attendance.date.day] = user_dict

                print("total_seconds",total_seconds)
                total_over_time-=total_seconds
                mm,ss=divmod(total_over_time, 60)
                print("Total Minute ",mm,ss)
                hh,mm = divmod(mm, 60)
                total_OT= f'{hh}h {mm}m'
                
                
            
               
                
                total_leave_present=len(leave_type_date['CL'])+len(leave_type_date['ML'])+len(leave_type_date['SL'])+len(leave_type_date['EL'])+len(leave_type_date['OL'])
                try:
                    for i in leave_type_date['CL']:
                        for date in date_list:
                            
                            # print(date)
                            if str(date) in cl_date_list:
                                # print(date)
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'CL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                # print(date_list)
                except:
                    pass
                try:
                    for i in leave_type_date['ML']:
                        for date in date_list:
                                # print(date)
                            if str(date) in ml_date_list:
                                # print(date)
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'ML'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                # print(date_list)
                except:
                    pass
                try:
                    for i in leave_type_date['SL']:
                        # print('kdjvkdj')
                        for date in date_list:
                                # print(date)
                            if str(date) in sl_date_list:
                                # print(date)
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'SL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                # print(date_list)
                except:
                    pass
                try:
                    for i in leave_type_date['EL']:
                        for date in date_list:
                                # print(date)
                            if str(date) in el_date_list:
                                # print(date)
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'EL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                # print(date_list)
                except:
                    pass
                try:
                    for i in leave_type_date['OL']:
                        for date in date_list:
                                # print(date)
                            if str(date) in ol_date_list:
                                # print(date)
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'OL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                # print(date_list)
                except:
                    pass
                try:
                    for i in ul_date_list['UL']:
                        for date in date_list:
                                # print(date)
                            if str(date) in ul_date_list:
                                # print(date)
                                user_dict = {}
                                user_dict['date'] = f'{date}   {date.strftime("%A")}'
                                user_dict['status'] = 'UL'
                                report_dict[date.day] = user_dict
                                date_list.remove(date)
                                # print(date_list)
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
                    
            
                for date in date_list:
                    user_dict = {}
                    user_dict['date'] = f'{date}   {date.strftime("%A")}'
                    user_dict['status'] = 'A'
                    # user_dict['in_time'] = None
                    # user_dict['out_time'] = None
                    # user_dict['over_time'] = None
                    # user_dict['Working_time'] = None
                    report_dict[date.day] = user_dict

                dictionary_items = report_dict.items()
                report_dict = sorted(dictionary_items)
                leave_type_date = global_function.leave_date_type_wise(employee,int(month_number),int(year_leave))
                
                current_date = today.today()
                currentMonth = datetime.now().month
                if employee.emplyment_status=='resign' or employee.emplyment_status=='leftee':
                    current_date = left_employee.leftee_date
                
                first_day_of_the_month = today.today().replace(day=1)
                
                if int(month)==currentMonth:
                    if employee.joining_date.month == currentMonth:
                        current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__lte=current_date,date__gte = employee.joining_date)
                    else:
                        current_holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id,date__gte=first_day_of_the_month,date__lte=current_date)

                    holidays = holiday_setup_models.Holidays.objects.filter(date__year=year, date__month=month, branch__id = employee.branch.id)
                    after_holiday=len(holidays)-len(current_holidays)
                   
                    total_leave_holiday=total_present-after_holiday
                    
                    # total_present=total_leave_holiday+total_leave_present
                    # total_present=total_present+total_leave_present
                    total_present=total_present+len(set(all_leave_list))

                    
                    num_days = today.today().day
                    total_absent=num_days-total_present
                    # print(total_absent)
                    total_holiday=len(current_holidays)
                    present=total_present-len(current_holidays)
                   
                    
                    
                else:
                    
                    # total_present+=total_leave_present
                    total_present+=len(set(all_leave_list))
                    total_absent=num_days-total_present
                    total_holiday=len(holidays)
                    present=total_present-len(holidays)
                context = {
                    'employee': employee,
                    'report_dict': report_dict,
                    
                    
                    'month': datetime(1900, int(month), 1).strftime('%B'),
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