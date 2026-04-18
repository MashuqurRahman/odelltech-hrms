from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models
from payroll_app.models import payroll_models,benefites_models,bonus_models,el_payment_models
from hr_app.models import employee_models,leave_models,department_models
from payroll_app.forms import payroll_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
# from hr_app.forms import global_forms
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from ..forms import global_forms,atttendance_bonus_forms,eid_bonus_forms,night_bonus_forms,el_payment_forms
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from attendance_app.models import attendance_log_models
import datetime
from permission_app.views.permission_function import has_permissions
import pandas as pd
from report_app.forms import increment_report_forms

@login_required 
def el_paymant_old_data_view(request):
    user_permission_list = has_permissions(request)
    if 'Night_bonus' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            if request.method == 'POST':
                el_form=el_payment_forms.ELUploadForm(request.POST,request.FILES)
                print('el_form',el_form.errors)
                if el_form.is_valid():
                    mother_organization_id = request.user.mother_organization_id
                    sister_organization_id = request.user.sister_organization_id
                    branch_id = request.user.branch_id
                    month=el_form.cleaned_data['month']
                    year=el_form.cleaned_data['year']
                    dataframe=pd.read_excel(request.FILES['file'])
                    for i in range(len(dataframe)):
                        objects = dataframe.loc[i]
                        employee_code = int(objects['ID'])
                        Designation= str(objects['Designation'])
                        Basic= float(objects['Basic'])
                        HR= float(objects['HR'])
                        Others= float(objects['Others'])
                        Gorss_salary= float(objects['Total Salary'])
                        one_day_salary= float(objects['1-Day Salary'])
                        Attendence= int(objects['Attendence'])
                        use_of_el= int(objects['Use of EL'])
                        current_year_el= float(objects['TTL Cur Yr EL'])
                        current_year_amount= float(objects['TTL Cur Yr Amt'])
                        pre_year_el= float(objects['Pre Yr EL'])
                        pre_year_amount= float(objects['Pre Yr Amt'])
                        total_el_amount= float(objects['Total EL Amt'])
                        payable_amount= float(objects['Payable EL Amt'])
                        total_el= float(objects['TTL EL'])
                        balance_el= float(objects['Balance EL'])
                        # print('employee_code',employee_code)
                        try:
                            employee= employee_models.Employees.objects.get(employee_code=employee_code,branch=request.user.branch)
                        except:
                            continue
                        if employee and employee.emplyment_status == 'running':
                            try:
                                el_payment_models.ELPayment.objects.create(employee=employee,mother_organization=employee.mother_organization, sister_organization=employee.sister_organization,branch=employee.branch,year=year,month=month,created_user=request.user,designation=Designation,basic=Basic,hr=HR,other=Others,gross_salary=Gorss_salary,one_day_salary=one_day_salary,attendance_day=Attendence,use_of_el=use_of_el,current_year_el=current_year_el,current_year_amount=current_year_amount,pre_year_el=pre_year_el,pre_year_amount=pre_year_amount,total_el_amount=total_el_amount,payable_amount=payable_amount,total_el=total_el, balance_el=balance_el)
                            except:
                                pass

                    context = {
                        'el_form':el_form,
                        'notification':notification,
                    }
                    return render(request,'payroll/el_old_data/index.html',context)
            else:
                el_form=el_payment_forms.ELUploadForm()
                # time_form=night_bonus_forms.SuperUserNightBonusTimeForm()
                context={
                    'el_form':el_form,
                    'notification':notification,
                }
            return render(request,'payroll/el_old_data/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    



@login_required 
def el_paymant_calculations_view(request):
    user_permission_list = has_permissions(request)
    notification=global_function.notifications(request)
    if request.method == 'POST':
        el_form=el_payment_forms.ELCalculationForm(request.POST)
        print('el_form',el_form.errors)
        if el_form.is_valid():
            mother_organization_id = request.user.mother_organization_id
            sister_organization_id = request.user.sister_organization_id
            branch_id = request.user.branch_id
            month=el_form.cleaned_data['month']
            year=el_form.cleaned_data['year']
            employee_list=employee_models.Employees.objects.filter(joining_date__month=month,joining_date__year__lt=year,branch_id=branch_id,emplyment_status = 'running')

            for employee in employee_list:
                # print(employee, employee.joining_date)
                from_date=employee.joining_date.replace(year=int(year)-1) 
                to_date=employee.joining_date.replace(year=int(year)) 
                attendance=attendance_log_models.AttendanceLogs.objects.filter(employee=employee,date__range=(from_date,to_date),log_deleted = False)
                Attendence=len(attendance)
                food=global_function.food_allowance(employee)
                conveyance=global_function.conveyance_allowance(employee)
                medical=global_function.medical_allowance(employee)
                other=food+conveyance+medical
                basic=global_function.basic_calculation(employee)
                hr=global_function.house_rent(employee)
                Gorss_salary=employee.gross_salary
                one_day_salary= Gorss_salary/30
                one_day_salary=round(one_day_salary,2)
                leave_form_date=from_date
                use_of_el_query=leave_models.LeaveAplications.objects.filter(from_date__gt=leave_form_date,employee=employee,leave_type='EL',from_date__lt=to_date)
                use_of_el=0
                for item in use_of_el_query:
                    print('from_date',item.from_date,'to_date',item.to_date)
                    temp=item.date_range.split(',')
                    use_of_el+=len(temp)-1
                print(employee, use_of_el)
                current_year_el=(Attendence/18)
                current_year_el=round(current_year_el,2)
                current_year_amount=current_year_el*one_day_salary
                try:
                    old_el=el_payment_models.ELPayment.objects.get(employee=employee,month=month,year=int(year)-1)
                except:
                    old_el=None
                if old_el:
                    pre_year_el=old_el.balance_el
                    pre_year_amount=old_el.payable_amount
                else:
                    pre_year_el=0
                    pre_year_amount=0

                total_el=round(current_year_el+pre_year_el-use_of_el,2)
                balance_el=total_el/2
                total_el_amount=total_el*one_day_salary
                payable_amount=balance_el*one_day_salary
                employee.designation
                try:
                    el_payment_models.ELPayment.objects.create(employee=employee,mother_organization=employee.mother_organization, sister_organization=employee.sister_organization,branch=employee.branch,year=year,month=month,created_user=request.user,designation=employee.designation,basic=basic,hr=hr,other=other,gross_salary=Gorss_salary,one_day_salary=one_day_salary,attendance_day=Attendence,use_of_el=use_of_el,current_year_el=current_year_el,current_year_amount=current_year_amount,pre_year_el=pre_year_el,pre_year_amount=pre_year_amount,total_el_amount=total_el_amount,payable_amount=payable_amount,total_el=total_el, balance_el=balance_el)
                except:
                    pass
            
            context = {
                'el_form':el_form,
                'notification':notification,
            }
            return render(request,'payroll/el_old_data/create.html',context)
    else:
        el_form=el_payment_forms.ELCalculationForm()
        context={
            'el_form':el_form,
            'notification':notification,
        }
    return render(request,'payroll/el_old_data/create.html',context)

@login_required 
def el_paymant_index_view(request):
    user_permission_list = has_permissions(request)
    if 'Night_bonus' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            el_payment_list=el_payment_models.ELPayment.objects.filter(branch__id=request.user.branch.id).order_by('-id')
            context={
                'el_payment_list': el_payment_list,
                'notification':notification,
            }
            return render(request,'payroll/el/index.html',context)
        elif request.user.user_type=='Sister_Organization_admin':
            notification=global_function.notifications(request)
            el_payment_list=el_payment_models.ELPayment.objects.filter(sister_organization__id=request.user.sister_organization.id).order_by('-id')
            context={
                'el_payment_list': el_payment_list,
                'notification':notification,
            }
            return render(request,'payroll/el/index.html',context)
        elif request.user.is_superuser==True:
            notification=global_function.notifications(request)
            el_payment_list=el_payment_models.ELPayment.objects.all().order_by('-id')
            context={
                'el_payment_list': el_payment_list,
                'notification':notification,
            }
            return render(request,'payroll/el/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    



@login_required 
def el_paymant_salary_sheet_view(request):
    user_permission_list = has_permissions(request)
    if request.method == "POST":
        if request.user.is_superuser==True:
            form = increment_report_forms.SuperUserIncrementReportForm(request.POST)
            month_form=global_forms.YearMonthWiseForm(request.POST)
            if form.is_valid() and month_form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization']
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']
                month=month_form.cleaned_data['month']
                year=month_form.cleaned_data['year']
                department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                department_temp=[]
                grand_present_gross=0
                grand_increment_total=0
                grand_increment_gross_total=0
                grand_payable_total=0
                for department in department_list:
                    increment_list=[]
                    employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,salary_mode=False).order_by('employee__employee_code')
                    sub_curr_yr_amt=0
                    sub_pre_Yr_Amt=0
                    sub_total=0
                    sub_payable=0
                    if employee_list:
                        increment_list.append(department.name_en)
                        all_employee_list=[]
                        for employee in employee_list:
                            # print('employee',employee)
                            all_increment_list=[]
                            all_increment_list.append(employee.employee.name_en)
                            all_increment_list.append(employee.employee.employee_code)
                            all_increment_list.append(employee.employee.joining_date)
                            all_increment_list.append(employee.designation)
                            all_increment_list.append(employee.basic)
                            all_increment_list.append(employee.hr)
                            all_increment_list.append(employee.other)
                            all_increment_list.append(employee.gross_salary)
                            all_increment_list.append(employee.one_day_salary)
                            all_increment_list.append(employee.attendance_day)
                            all_increment_list.append(employee.use_of_el)
                            all_increment_list.append(employee.current_year_el)
                            all_increment_list.append(employee.current_year_amount)
                            all_increment_list.append(employee.pre_year_el)
                            all_increment_list.append(employee.pre_year_amount)

                            all_increment_list.append(employee.total_el_amount)
                            all_increment_list.append(employee.payable_amount)
                            all_increment_list.append(employee.total_el)
                            all_increment_list.append(employee.balance_el)
                            sub_curr_yr_amt+=employee.current_year_amount
                            sub_pre_Yr_Amt+=employee.pre_year_amount
                            sub_total+=employee.total_el_amount
                            sub_payable +=employee.payable_amount
                            increment_list.append(all_increment_list)
                        all_employee_list.append(increment_list)
                        all_employee_list.append(sub_curr_yr_amt)
                        all_employee_list.append(sub_pre_Yr_Amt)
                        all_employee_list.append(sub_total)
                        all_employee_list.append(sub_payable)
                        department_temp.append(all_employee_list)
                        grand_present_gross+=sub_curr_yr_amt
                        grand_increment_total+=sub_curr_yr_amt
                        grand_increment_gross_total+=sub_pre_Yr_Amt
                        grand_payable_total+=sub_payable
       
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                context = {'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'grand_payable_total':grand_payable_total}
                return render(request, 'report_app/el/salary_sheet_submit_index.html', context)  
        elif request.user.user_type=='Mother_Organization_admin':
            form = increment_report_forms.MotherUserIncrementReportForm(request.POST)
            month_form=global_forms.YearMonthWiseForm(request.POST)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
            if form.is_valid() and month_form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']
                month=month_form.cleaned_data['month']
                year=month_form.cleaned_data['year']
                department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                department_temp=[]
                grand_present_gross=0
                grand_increment_total=0
                grand_increment_gross_total=0
                grand_payable_total=0
                for department in department_list:
                    increment_list=[]
                    employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,salary_mode=False).order_by('employee__employee_code')
                    sub_curr_yr_amt=0
                    sub_pre_Yr_Amt=0
                    sub_total=0
                    sub_payable=0
                    if employee_list:
                        increment_list.append(department.name_en)
                        all_employee_list=[]
                        for employee in employee_list:
                            # print('employee',employee)
                            all_increment_list=[]
                            all_increment_list.append(employee.employee.name_en)
                            all_increment_list.append(employee.employee.employee_code)
                            all_increment_list.append(employee.employee.joining_date)
                            all_increment_list.append(employee.designation)
                            all_increment_list.append(employee.basic)
                            all_increment_list.append(employee.hr)
                            all_increment_list.append(employee.other)
                            all_increment_list.append(employee.gross_salary)
                            all_increment_list.append(employee.one_day_salary)
                            all_increment_list.append(employee.attendance_day)
                            all_increment_list.append(employee.use_of_el)
                            all_increment_list.append(employee.current_year_el)
                            all_increment_list.append(employee.current_year_amount)
                            all_increment_list.append(employee.pre_year_el)
                            all_increment_list.append(employee.pre_year_amount)

                            all_increment_list.append(employee.total_el_amount)
                            all_increment_list.append(employee.payable_amount)
                            all_increment_list.append(employee.total_el)
                            all_increment_list.append(employee.balance_el)
                            sub_curr_yr_amt+=employee.current_year_amount
                            sub_pre_Yr_Amt+=employee.pre_year_amount
                            sub_total+=employee.total_el_amount
                            sub_payable +=employee.payable_amount
                            increment_list.append(all_increment_list)
                        all_employee_list.append(increment_list)
                        all_employee_list.append(sub_curr_yr_amt)
                        all_employee_list.append(sub_pre_Yr_Amt)
                        all_employee_list.append(sub_total)
                        all_employee_list.append(sub_payable)
                        department_temp.append(all_employee_list)
                        grand_present_gross+=sub_curr_yr_amt
                        grand_increment_total+=sub_curr_yr_amt
                        grand_increment_gross_total+=sub_pre_Yr_Amt
                        grand_payable_total+=sub_payable
       
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                context = {'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'grand_payable_total':grand_payable_total}
                return render(request, 'report_app/el/salary_sheet_submit_index.html', context)  
        elif request.user.user_type=='Sister_Organization_admin':
            form = increment_report_forms.SisterUserIncrementReportForm(request.POST)
            month_form=global_forms.YearMonthWiseForm(request.POST)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
            if form.is_valid() and month_form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = request.user.sister_organization
                branch_id = form.cleaned_data['branch']
                month=month_form.cleaned_data['month']
                year=month_form.cleaned_data['year']
                department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                department_temp=[]
                grand_present_gross=0
                grand_increment_total=0
                grand_increment_gross_total=0
                grand_payable_total=0
                for department in department_list:
                    increment_list=[]
                    employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,salary_mode=False).order_by('employee__employee_code')
                    sub_curr_yr_amt=0
                    sub_pre_Yr_Amt=0
                    sub_total=0
                    sub_payable=0
                    if employee_list:
                        increment_list.append(department.name_en)
                        all_employee_list=[]
                        for employee in employee_list:
                            # print('employee',employee)
                            all_increment_list=[]
                            all_increment_list.append(employee.employee.name_en)
                            all_increment_list.append(employee.employee.employee_code)
                            all_increment_list.append(employee.employee.joining_date)
                            all_increment_list.append(employee.designation)
                            all_increment_list.append(employee.basic)
                            all_increment_list.append(employee.hr)
                            all_increment_list.append(employee.other)
                            all_increment_list.append(employee.gross_salary)
                            all_increment_list.append(employee.one_day_salary)
                            all_increment_list.append(employee.attendance_day)
                            all_increment_list.append(employee.use_of_el)
                            all_increment_list.append(employee.current_year_el)
                            all_increment_list.append(employee.current_year_amount)
                            all_increment_list.append(employee.pre_year_el)
                            all_increment_list.append(employee.pre_year_amount)

                            all_increment_list.append(employee.total_el_amount)
                            all_increment_list.append(employee.payable_amount)
                            all_increment_list.append(employee.total_el)
                            all_increment_list.append(employee.balance_el)
                            sub_curr_yr_amt+=employee.current_year_amount
                            sub_pre_Yr_Amt+=employee.pre_year_amount
                            sub_total+=employee.total_el_amount
                            sub_payable +=employee.payable_amount
                            increment_list.append(all_increment_list)
                        all_employee_list.append(increment_list)
                        all_employee_list.append(sub_curr_yr_amt)
                        all_employee_list.append(sub_pre_Yr_Amt)
                        all_employee_list.append(sub_total)
                        all_employee_list.append(sub_payable)
                        department_temp.append(all_employee_list)
                        grand_present_gross+=sub_curr_yr_amt
                        grand_increment_total+=sub_curr_yr_amt
                        grand_increment_gross_total+=sub_pre_Yr_Amt
                        grand_payable_total+=sub_payable
       
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                context = {'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'grand_payable_total':grand_payable_total}
                return render(request, 'report_app/el/salary_sheet_submit_index.html', context)     
        elif request.user.user_type == 'Branch':
            month_form=global_forms.YearMonthWiseForm(request.POST)
            el_status_form=global_forms.ELPaymentStatusForm(request.POST)
            if month_form.is_valid() and el_status_form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = request.user.sister_organization
                branch_id = request.user.branch
                month=month_form.cleaned_data['month']
                year=month_form.cleaned_data['year']
                status=el_status_form.cleaned_data['action']
                department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                department_temp=[]
                grand_present_gross=0
                grand_increment_total=0
                grand_increment_gross_total=0
                grand_payable_total=0
                for department in department_list:
                    increment_list=[]
                    employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,salary_mode=False,employee__over_time=status).order_by('employee__employee_code')
                    sub_curr_yr_amt=0
                    sub_pre_Yr_Amt=0
                    sub_total=0
                    sub_payable=0
                    if employee_list:
                        increment_list.append(department.name_en)
                        all_employee_list=[]
                        for employee in employee_list:
                            # print('employee',employee)
                            all_increment_list=[]
                            all_increment_list.append(employee.employee)
                            all_increment_list.append(employee.employee.employee_code)
                            all_increment_list.append(employee.employee.joining_date)
                            all_increment_list.append(employee.designation)
                            all_increment_list.append(employee.basic)
                            all_increment_list.append(employee.hr)
                            all_increment_list.append(employee.other)
                            all_increment_list.append(employee.gross_salary)
                            all_increment_list.append(employee.one_day_salary)
                            all_increment_list.append(employee.attendance_day)
                            all_increment_list.append(employee.use_of_el)
                            all_increment_list.append(employee.current_year_el)
                            all_increment_list.append(employee.current_year_amount)
                            all_increment_list.append(employee.pre_year_el)
                            all_increment_list.append(employee.pre_year_amount)

                            all_increment_list.append(employee.total_el_amount)
                            all_increment_list.append(employee.payable_amount)
                            all_increment_list.append(employee.total_el)
                            all_increment_list.append(employee.balance_el)
                            sub_curr_yr_amt+=employee.current_year_amount
                            sub_pre_Yr_Amt+=employee.pre_year_amount
                            sub_total+=employee.total_el_amount
                            sub_payable +=employee.payable_amount
                            increment_list.append(all_increment_list)
                        all_employee_list.append(increment_list)
                        all_employee_list.append(sub_curr_yr_amt)
                        all_employee_list.append(sub_pre_Yr_Amt)
                        all_employee_list.append(sub_total)
                        all_employee_list.append(sub_payable)
                        department_temp.append(all_employee_list)
                        grand_present_gross+=sub_curr_yr_amt
                        grand_increment_total+=sub_curr_yr_amt
                        grand_increment_gross_total+=sub_pre_Yr_Amt
                        grand_payable_total+=sub_payable
       
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                context = {'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'grand_payable_total':grand_payable_total,'el_status_form':el_status_form}
                return render(request, 'report_app/el/salary_sheet_submit_index.html', context)  
    else:
        if request.user.is_superuser==True:
            form = increment_report_forms.SuperUserIncrementReportForm()
            month_form=global_forms.YearMonthWiseForm()
            context = {'form': form,'month_form':month_form}
        elif request.user.user_type=='Mother_Organization_admin':
            form = increment_report_forms.MotherUserIncrementReportForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
            month_form=global_forms.YearMonthWiseForm()
            context = {'form': form,'month_form':month_form}
        elif request.user.user_type=='Sister_Organization_admin':
            form = increment_report_forms.SisterUserIncrementReportForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
            month_form=global_forms.YearMonthWiseForm()
            context = {'form': form,'month_form':month_form}
        elif request.user.user_type == 'Branch':
            month_form=global_forms.YearMonthWiseForm()
            el_status_form=global_forms.ELPaymentStatusForm()
            context = {'month_form':month_form,'el_status_form':el_status_form}
    if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        context = {'month_form':month_form,'user_permission_list':user_permission_list,'el_status_form':el_status_form}
    elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
        context = {'form': form,'month_form':month_form}
    return render(request, 'report_app/el/salary_sheet_submit_index.html', context)
    
    
def el_paymant_delete_view(request,pk):
    selected_el = get_object_or_404(el_payment_models.ELPayment, id = pk)
    selected_el.delete()
    messages.success(request, 'EL deleted !!')
    return HttpResponseRedirect(reverse('el-index'))



@login_required 
def el_paymant_manual_entry_view(request):
    user_permission_list = has_permissions(request)
    notification=global_function.notifications(request)
    if request.method == 'POST':
        el_form=el_payment_forms.ELManualCreateForm(request.POST)
        el_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch_id=request.user.branch.id)
        if el_form.is_valid():
            mother_organization_id = request.user.mother_organization_id
            sister_organization_id = request.user.sister_organization_id
            branch_id = request.user.branch_id
            month=el_form.cleaned_data['month']
            year=el_form.cleaned_data['year']
            employee=el_form.cleaned_data['employee']
            attendance=el_form.cleaned_data['attendance_day']
            gross_salary=el_form.cleaned_data['gross_salary']
            employee=employee_models.Employees.objects.get(id=employee.id)
            Attendence=int(attendance)
            other=1850
            basic=((gross_salary-1850)/1.5)
            hr=(basic/2)
            Gorss_salary= gross_salary
            one_day_salary= round(Gorss_salary/30)

            use_of_el=el_form.cleaned_data['use_of_el']

            current_year_el=(Attendence/18)
            current_year_amount=current_year_el*one_day_salary
            total_el=el_form.cleaned_data['total_el']
            pre_year_el=total_el-current_year_el
            pre_year_amount=pre_year_el*one_day_salary
            total_el_amount=pre_year_amount+current_year_amount
            payable_amount=total_el_amount/2
         
            balance_el=total_el/2
            designation=el_form.cleaned_data['designation']
            # employee.designation
            el_payment_models.ELPayment.objects.create(employee=employee,mother_organization=employee.mother_organization, sister_organization=employee.sister_organization,branch=employee.branch,year=year,month=month,created_user=request.user,designation=employee.designation,basic=basic,hr=hr,other=other,gross_salary=Gorss_salary,one_day_salary=one_day_salary,attendance_day=Attendence,use_of_el=use_of_el,current_year_el=current_year_el,current_year_amount=current_year_amount,pre_year_el=pre_year_el,pre_year_amount=pre_year_amount,total_el_amount=total_el_amount,payable_amount=payable_amount,total_el=total_el, balance_el=balance_el)
            
            messages.success(request, 'EL Manual Create !!')
            return HttpResponseRedirect(reverse('el-index'))
            # context = {
            #     'el_form':el_form,
            #     'notification':notification,
            # }
            # return render(request,'payroll/el/create.html',context)
    else:
        el_form=el_payment_forms.ELManualCreateForm()
        el_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch_id=request.user.branch.id)
        context={
            'el_form':el_form,
            'notification':notification,
        }
    return render(request,'payroll/el/create.html',context)



@login_required
def el_paymant_salary_submission_view(request):
    user_permission_list = has_permissions(request)
    try:
        el_sheets = request.POST.getlist('el_submit')
        for el_sheet in el_sheets:
            selected_el_sheet = el_payment_models.ELPayment.objects.filter(employee__id = int(el_sheet)).update(salary_mode=True)  
        messages.success(request, 'EL Sheet is Submission')
        return redirect('el-index-mode')
    except ValueError:
        messages.error(request, 'Submission is not possible')
        return HttpResponseRedirect(reverse('el-index-mode'))