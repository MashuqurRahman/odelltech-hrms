
from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models
from payroll_app.models import payroll_models,benefites_models,bonus_models,el_payment_models
from hr_app.models import employee_models,leave_models,department_models
from payroll_app.forms import payroll_forms,extra_ot_payment_froms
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
from report_app.views import global_function as report_global_function
import datetime
import calendar

@login_required 
def extra_ot_payment_create_view(request):
    if request.user.user_type == 'Branch':
        user_permission_list = has_permissions(request)
        notification=global_function.notifications(request)
        if request.method == 'POST':
            form=extra_ot_payment_froms.ExtraOTForm(request.POST)

            if form.is_valid():
                mother_organization_id = request.user.mother_organization_id
                sister_organization_id = request.user.sister_organization_id
                branch_id = request.user.branch_id
                print('branch_id',branch_id)
                month=form.cleaned_data['month']
                year=form.cleaned_data['year']
                today = datetime.date.today()
                from_date = today.replace(day=1,month=int(month),year=int(year))
                to_date = from_date.replace(day=calendar.monthrange(int(year), int(month))[1])
                # print("First day:", from_date)
                # print("Last day:", to_date)
                employee_obj=payroll_models.SalarySheets.objects.filter(month=month,year=year,branch=branch_id,extra_payment_status=False)
                # employee_obj=payroll_models.SalarySheets.objects.filter(month=month,year=year,branch=branch_id,employee__id=9601)
                for employee in employee_obj:
                    
                    employee_context = report_global_function.single_employee_attendance_parameters(employee.employee, month, year)
                    per_month_over_time = employee_context['total_OT']
                    employee_context_row_data = report_global_function.single_employee_attendance_with_row_data_parameters(employee.employee, month, year)
                    per_month_over_time_row_data = employee_context_row_data['total_OT']
                    extra_ot_hour=per_month_over_time_row_data-per_month_over_time
                    extra_ot_amount=extra_ot_hour*employee.over_time_rate
                    salary_data_bill=global_function.night_and_tiffin_bill_calculations(from_date,to_date,employee.employee,night=True,tiffin=True)
                    print('salary_data_bill',salary_data_bill)

                    row_data_bill=global_function.night_and_tiffin_bill_row_data_calculations(from_date,to_date,employee.employee,night=True,tiffin=True)
                    print('row_data_bill',row_data_bill)
                    night_bill=salary_data_bill['total_amount_night']
                    tiffin_bill=salary_data_bill['total_amount']
                    # print('tiffin_bill',tiffin_bill)
                    row_data_night_bill=row_data_bill['total_amount_night']
                    row_data_tiffin_bill=row_data_bill['total_amount']
                    extra_night_bill=row_data_night_bill-night_bill
                    if extra_night_bill < 0:
                        extra_night_bill = 0
                    extra_tiffin_bill=row_data_tiffin_bill-tiffin_bill
                    if extra_tiffin_bill < 0:
                        extra_tiffin_bill = 0
                    
                    employee.extra_over_time_hours=extra_ot_hour
                    employee.extra_over_time_payable_taka=extra_ot_amount
                    if employee.employee.over_time == "Ineligible":
                        employee.extra_night_bill=0
                        employee.extra_tiffin_bill=0
                    else:
                        employee.extra_night_bill=extra_night_bill
                        employee.extra_tiffin_bill=extra_tiffin_bill
                    # employee.total_over_time_hours=per_month_over_time_row_data
                    employee.extra_payment_status=True
                    employee.save()
                context = {
                    'form':form,
                    'notification':notification,
                }
                return render(request,'payroll/extra_ot/create.html',context)
        else:
            form=extra_ot_payment_froms.ExtraOTForm()
            context={
                'form':form,
                'notification':notification,
            }
        return render(request,'payroll/extra_ot/create.html',context)
    elif request.user.user_type == 'Sister_Organization_admin':
        if request.method == 'POST':
            form=extra_ot_payment_froms.SisterUserExtraOTForms(request.POST)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if form.is_valid():
                branch_id = form.cleaned_data['branch']
                print('branch_id',branch_id)
                month=form.cleaned_data['month']
                year=form.cleaned_data['year']
                today = datetime.date.today()
                from_date = today.replace(day=1,month=int(month),year=int(year))
                to_date = from_date.replace(day=calendar.monthrange(int(year), int(month))[1])
                # print("First day:", from_date)
                # print("Last day:", to_date)
                employee_obj=payroll_models.SalarySheets.objects.filter(month=month,year=year,branch=branch_id,extra_payment_status=False)
                for employee in employee_obj:
                    
                    employee_context = report_global_function.single_employee_attendance_parameters(employee.employee, month, year)
                    per_month_over_time = employee_context['total_OT']
                    employee_context_row_data = report_global_function.single_employee_attendance_with_row_data_parameters(employee.employee, month, year)
                    per_month_over_time_row_data = employee_context_row_data['total_OT']
                    extra_ot_hour=per_month_over_time_row_data-per_month_over_time
                    extra_ot_amount=extra_ot_hour*employee.over_time_rate
                    salary_data_bill=global_function.night_and_tiffin_bill_calculations(from_date,to_date,employee.employee,night=True,tiffin=True)
                    row_data_bill=global_function.night_and_tiffin_bill_row_data_calculations(from_date,to_date,employee.employee,night=True,tiffin=True)
                    night_bill=salary_data_bill['total_amount_night']
                    tiffin_bill=salary_data_bill['total_amount']
                    row_data_night_bill=row_data_bill['total_amount_night']
                    row_data_tiffin_bill=row_data_bill['total_amount']
                    extra_night_bill=row_data_night_bill-night_bill
                    if extra_night_bill < 0:
                        extra_night_bill = 0
                    extra_tiffin_bill=row_data_tiffin_bill-tiffin_bill
                    if extra_tiffin_bill < 0:
                        extra_tiffin_bill = 0
                    employee.extra_over_time_hours=extra_ot_hour
                    employee.extra_over_time_payable_taka=extra_ot_amount
                    if employee.employee.over_time == "Ineligible":
                        employee.extra_night_bill=0
                        employee.extra_tiffin_bill=0
                    else:
                        employee.extra_night_bill=extra_night_bill
                        employee.extra_tiffin_bill=extra_tiffin_bill
                    # employee.total_over_time_hours=per_month_over_time_row_data
                    employee.extra_payment_status=True
                    employee.save()
                context = {
                    'form':form,
                }
                return render(request,'payroll/extra_ot/create.html',context)
        else:
            form=extra_ot_payment_froms.SisterUserExtraOTForms()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            context={
                'form':form,
            }
        return render(request,'payroll/extra_ot/create.html',context)
    elif  request.user.user_type == 'Mother_Organization_admin':
        if request.method == 'POST':
            form=extra_ot_payment_froms.MotherUserExtraOTForms(request.POST)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if form.is_valid():
                branch_id = form.cleaned_data['branch']
                print('branch_id',branch_id)
                month=form.cleaned_data['month']
                year=form.cleaned_data['year']
                today = datetime.date.today()
                from_date = today.replace(day=1,month=int(month),year=int(year))
                to_date = from_date.replace(day=calendar.monthrange(int(year), int(month))[1])
                # print("First day:", from_date)
                # print("Last day:", to_date)
                employee_obj=payroll_models.SalarySheets.objects.filter(month=month,year=year,branch=branch_id,extra_payment_status=False)
                for employee in employee_obj:
                    
                    employee_context = report_global_function.single_employee_attendance_parameters(employee.employee, month, year)
                    per_month_over_time = employee_context['total_OT']
                    employee_context_row_data = report_global_function.single_employee_attendance_with_row_data_parameters(employee.employee, month, year)
                    per_month_over_time_row_data = employee_context_row_data['total_OT']
                    extra_ot_hour=per_month_over_time_row_data-per_month_over_time
                    extra_ot_amount=extra_ot_hour*employee.over_time_rate
                    salary_data_bill=global_function.night_and_tiffin_bill_calculations(from_date,to_date,employee.employee,night=True,tiffin=True)
                    row_data_bill=global_function.night_and_tiffin_bill_row_data_calculations(from_date,to_date,employee.employee,night=True,tiffin=True)
                    night_bill=salary_data_bill['total_amount_night']
                    tiffin_bill=salary_data_bill['total_amount']
                    row_data_night_bill=row_data_bill['total_amount_night']
                    row_data_tiffin_bill=row_data_bill['total_amount']
                    extra_night_bill=row_data_night_bill-night_bill
                    if extra_night_bill < 0:
                        extra_night_bill = 0
                    extra_tiffin_bill=row_data_tiffin_bill-tiffin_bill
                    if extra_tiffin_bill < 0:
                        extra_tiffin_bill = 0
                    employee.extra_over_time_hours=extra_ot_hour
                    employee.extra_over_time_payable_taka=extra_ot_amount
                    if employee.employee.over_time == "Ineligible":
                        employee.extra_night_bill=0
                        employee.extra_tiffin_bill=0
                    else:
                        employee.extra_night_bill=extra_night_bill
                        employee.extra_tiffin_bill=extra_tiffin_bill
                    # employee.total_over_time_hours=per_month_over_time_row_data
                    employee.extra_payment_status=True
                    employee.save()
                context = {
                    'form':form,
                }
                return render(request,'payroll/extra_ot/create.html',context)
        else:
            form=extra_ot_payment_froms.MotherUserExtraOTForms()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            context={
                'form':form,
            }
        return render(request,'payroll/extra_ot/create.html',context)
    elif  request.user.is_superuser == True :
        if request.method == 'POST':
            form=extra_ot_payment_froms.SuperUserExtraOTForms(request.POST)
            if form.is_valid():
                branch_id = form.cleaned_data['branch']
                print('branch_id',branch_id)
                month=form.cleaned_data['month']
                year=form.cleaned_data['year']
                today = datetime.date.today()
                from_date = today.replace(day=1,month=int(month),year=int(year))
                to_date = from_date.replace(day=calendar.monthrange(int(year), int(month))[1])
                # print("First day:", from_date)
                # print("Last day:", to_date)
                employee_obj=payroll_models.SalarySheets.objects.filter(month=month,year=year,branch=branch_id,extra_payment_status=False)
                for employee in employee_obj:
                    
                    employee_context = report_global_function.single_employee_attendance_parameters(employee.employee, month, year)
                    per_month_over_time = employee_context['total_OT']
                    employee_context_row_data = report_global_function.single_employee_attendance_with_row_data_parameters(employee.employee, month, year)
                    per_month_over_time_row_data = employee_context_row_data['total_OT']
                    extra_ot_hour=per_month_over_time_row_data-per_month_over_time
                    extra_ot_amount=extra_ot_hour*employee.over_time_rate
                    salary_data_bill=global_function.night_and_tiffin_bill_calculations(from_date,to_date,employee.employee,night=True,tiffin=True)
                    row_data_bill=global_function.night_and_tiffin_bill_row_data_calculations(from_date,to_date,employee.employee,night=True,tiffin=True)
                    night_bill=salary_data_bill['total_amount_night']
                    tiffin_bill=salary_data_bill['total_amount']
                    row_data_night_bill=row_data_bill['total_amount_night']
                    row_data_tiffin_bill=row_data_bill['total_amount']
                    extra_night_bill=row_data_night_bill-night_bill
                    if extra_night_bill < 0:
                        extra_night_bill = 0
                    extra_tiffin_bill=row_data_tiffin_bill-tiffin_bill
                    if extra_tiffin_bill < 0:
                        extra_tiffin_bill = 0
                    employee.extra_over_time_hours=extra_ot_hour
                    employee.extra_over_time_payable_taka=extra_ot_amount
                    if employee.employee.over_time == "Ineligible":
                        employee.extra_night_bill=0
                        employee.extra_tiffin_bill=0
                    else:
                        employee.extra_night_bill=extra_night_bill
                        employee.extra_tiffin_bill=extra_tiffin_bill
                    # employee.total_over_time_hours=per_month_over_time_row_data
                    employee.extra_payment_status=True
                    employee.save()
                messages.success(request, 'Success: Extra payment created!!')
                context = {
                    'form':form,
                }
                return render(request,'payroll/extra_ot/create.html',context)
        else:
            form=extra_ot_payment_froms.SuperUserExtraOTForms()
            context={
                'form':form,
            }
        return render(request,'payroll/extra_ot/create.html',context)