import datetime
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..forms import global_forms, salary_summary_forms
from payroll_app.models import payroll_models,el_payment_models,additional_salary_models,bonus_models,advance_salary_models,personal_loan_models
from mother_organization_app.models import branch_models, sister_organization_models
from hr_app.models import employee_models, movement_models, department_models,working_place_models
from . import global_function
from permission_app.views import permission_function
import math
from django.http import HttpResponse
from django.db.models import Avg, Count, Min, Sum
from ..forms import salary_summary_forms
from collections import defaultdict
def salary_summary_report(request):
    user_permission_list = permission_function.has_permissions(request)
    if request.user.user_type == 'Branch':
        year_month_form =   salary_summary_forms.YearMonthWiseForm()
        if request.method=='POST':
            year_month_form =   salary_summary_forms.YearMonthWiseForm(request.POST)
            if year_month_form.is_valid():
                month = int(year_month_form.cleaned_data['month'])
                year = int(year_month_form.cleaned_data['year'])
                status = year_month_form.cleaned_data['status']
                item_list = []
                grand_gross = 0
                grand_ot_hour = 0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_tax=0
                grand_lunch=0
                grand_attendance_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                grand_total_el=0
                grand_night=0
                grand_tiffin=0
                grand_deduct=0
                # running_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='running').aggregate(Count('id'))
                grand_total_running_employee=0
                grand_total_new_employee=0
                grand_total_resing_employee=0
                grand_total_leftee_employee=0
                grand_total_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year).aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year).aggregate(Count('id'))['id__count'] is not None else 0 
                if status == "all":
                    grand_total_running_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='running').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='running').aggregate(Count('id'))['id__count'] is not None else 0 
                    # print('grand_total_running_employee',grand_total_running_employee)
                    grand_total_new_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='new employee').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='new employee').aggregate(Count('id'))['id__count'] is not None else 0 
                    grand_total_resing_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='resign').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='resign').aggregate(Count('id'))['id__count'] is not None else 0 
                    grand_total_leftee_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='left').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='left').aggregate(Count('id'))['id__count'] is not None else 0 

                grand_late_amount=0
                department_list = department_models.Departments.objects.filter(branch = request.user.branch)
                for department in department_list:
                    row_context ={}
                    if status == "all":
                        manpower = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).aggregate(Sum('night_bill'))
                        tiffin_bill= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).aggregate(Sum('tax'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).aggregate(Sum('lunch_bill'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,late_count=True).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,late_count=True).aggregate(Sum('before_penalty_amount'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year)
                        el=el_payment_models.ELPayment.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,salary_mode=True)
                    elif status == "without_left":
                        manpower = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tax'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,late_count=True).exclude(employee_type='left').aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,late_count=True).exclude(employee_type='left').aggregate(Sum('before_penalty_amount'))

                        lunch= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year).exclude(employee_type='left')
                        el=el_payment_models.ELPayment.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,salary_mode=True).exclude(employee__emplyment_status='left')
                    else:
                        manpower = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status).aggregate(Count('id'))

                        dept_gross = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('employee__gross_salary'))

                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('tiffin_bill'))

                        tax= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('tax'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status,late_count=True).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status,late_count=True).aggregate(Sum('before_penalty_amount'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                        lunch= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('lunch_bill'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status)
                        el=el_payment_models.ELPayment.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,salary_mode=True,employee__emplyment_status=status)

                    ot_hour = 0
                    total_payable_taka = 0
                    total_payable_taka_attendance_bonus = 0
                    dept_deduct=0
                    el_amount=0
                    for item in salary_sheets:
                        employee_late_amount=0
                        if item.late_count==True:
                            employee_late_amount=item.late_penalty_amount+item.before_penalty_amount
                        dept_deduct+=item.absent_penalty_amount+item.ml_amount+employee_late_amount
                        if item.employee.over_time=='Eligible':
                            ot_hour += item.over_time_hours
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)
                        else:
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount)) - item.stamp + item.attendance_bonus_amount)
                        try:
                            el_obj=el_payment_models.ELPayment.objects.get(employee__id=item.employee.id,month=month,year=year,branch=request.user.branch,salary_mode=True)
                            el_amount += round(el_obj.payable_amount)
                        except:
                            pass
                    # el_amount=0
                    # for item in el :
                    #     el_amount += round(item.payable_amount)

                    
                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                    if manpower == 0:
                        el_amount=0
                    # print('manpower',manpower)
                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0
                    night_bonus=night_bonus['night_bill__sum'] if night_bonus['night_bill__sum'] is not None else 0
                    tiffin_bill=tiffin_bill['tiffin_bill__sum'] if tiffin_bill['tiffin_bill__sum'] is not None else 0
                    stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0
                    tax=tax['tax__sum'] if tax['tax__sum'] is not None else 0
                    late_amount=late_amount['late_penalty_amount__sum'] if late_amount['late_penalty_amount__sum'] is not None else 0
                    before_late_amount=before_late_amount['before_penalty_amount__sum'] if before_late_amount['before_penalty_amount__sum'] is not None else 0
                    lunch =lunch['lunch_bill__sum'] if  lunch['lunch_bill__sum'] is not None else 0
                    overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0

                    additional_salary=additional_salary_models.AdditionalSalary.objects.filter(month=month,year=year,branch=request.user.branch,)
                    grand_tax +=tax
                    grand_night+=night_bonus
                    grand_tiffin+=tiffin_bill
                    grand_gross += dept_gross
                    grand_deduct+=dept_deduct
                    grand_ot_hour += ot_hour
                    grand_lunch +=lunch
                    grand_ot_taka += overtime_payable_taka
                    grand_stamp += int(stamp)
                    grand_attendance_bonus += attendance_bonus
                    grand_total_el +=el_amount
                    grand_payable_taka += total_payable_taka
                    grand_late_amount+=late_amount+before_late_amount
                    grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus
                    row_context ={
                        'Department': department,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'dept_deduct':dept_deduct,
                        'Attendance_Bonus': attendance_bonus,
                        'night_bonus':night_bonus,
                        'tiffin_bill':tiffin_bill,
                        'lunch':lunch,
                        'tax':tax,
                        "Overtime_Payable_Taka":overtime_payable_taka ,
                        'OT_Hour':ot_hour,
                        'stamp':stamp,
                        'el_amount':el_amount,
                        "total_payable_taka":total_payable_taka + el_amount + night_bonus +  tiffin_bill - (tax+lunch+late_amount+before_late_amount),
                        "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                    }
                    item_list.append(row_context)
                    grand_manpower += manpower
                    manpower=0

                return render(request,'report_app/salary_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'item_list':item_list,
                        'year_month_wise_form':year_month_form,
                        'grand_gross' : grand_gross,
                        'grand_total_employee':grand_total_employee,
                        'grand_total_running_employee':grand_total_running_employee,
                        'grand_total_new_employee':grand_total_new_employee,
                        'grand_total_resing_employee':grand_total_resing_employee,
                        'grand_total_leftee_employee':grand_total_leftee_employee,
                        'grand_total_el':grand_total_el,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'grand_tax':grand_tax,
                        'grand_deduct':grand_deduct,
                        'grand_attendance_bonus' : grand_attendance_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_night':grand_night,
                        'grand_tiffin':grand_tiffin,
                        'grand_lunch':grand_lunch,
                        'grand_payable_taka' :grand_payable_taka + grand_total_el + grand_night+ grand_tiffin - (grand_tax+ grand_lunch+grand_late_amount ),
                        'user_permission_list':user_permission_list,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                        'additional_salary':additional_salary
                    })
            return HttpResponse("Form is not valid")
        return render(request,'report_app/salary_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'year_month_wise_form':year_month_form,
                        'user_permission_list':user_permission_list
                    })
    elif request.user.user_type == 'Mother_Organization_admin':  
        year_month_form =   salary_summary_forms.YearMonthWiseForm()
        search_form = global_forms.MotherAdminSalarySummaryForms()
        if request.method=='POST':
            year_month_form =   salary_summary_forms.YearMonthWiseForm(request.POST)
            search_form = global_forms.MotherAdminSalarySummaryForms(request.POST)
            if year_month_form.is_valid() and search_form.is_valid():
                sister_organization = search_form.cleaned_data['sister_organization']
                branch = search_form.cleaned_data['branch']
                month = int(year_month_form.cleaned_data['month'])
                year = int(year_month_form.cleaned_data['year'])
                status = year_month_form.cleaned_data['status']
                item_list = []
                grand_gross = 0
                grand_tax=0
                grand_deduct=0
                grand_late_amount=0
                grand_lunch=0
                grand_ot_hour = 0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_attendance_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                grand_total_el=0
                grand_night=0
                grand_tiffin=0
                grand_total_running_employee=0
                grand_total_new_employee=0
                grand_total_resing_employee=0
                grand_total_leftee_employee=0
                grand_total_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year).aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year).aggregate(Count('id'))['id__count'] is not None else 0 
                if status == "all":
                    grand_total_running_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='running').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='running').aggregate(Count('id'))['id__count'] is not None else 0 
                    # print('grand_total_running_employee',grand_total_running_employee)
                    grand_total_new_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='new employee').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='new employee').aggregate(Count('id'))['id__count'] is not None else 0 
                    grand_total_resing_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='resign').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='resign').aggregate(Count('id'))['id__count'] is not None else 0 
                    grand_total_leftee_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='left').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='left').aggregate(Count('id'))['id__count'] is not None else 0 
                department_list = department_models.Departments.objects.filter(branch = branch)
                for department in department_list:
                    row_context ={}
                    if status == "all":
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Sum('night_bill'))
                        tiffin_bill= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Sum('tiffin_bill'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True).aggregate(Sum('before_penalty_amount'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year).aggregate(Sum('tax'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year).aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year)
                        el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__department=department, month=month,year=year,salary_mode=True)
                    elif status == "without_left":
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tax'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True).exclude(employee_type='left').aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True).exclude(employee_type='left').aggregate(Sum('before_penalty_amount'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left')
                        el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__department=department, month=month,year=year,salary_mode=True).exclude(employee__emplyment_status='left')
                    else:
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Count('id'))

                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('employee__gross_salary'))

                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('tax'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True,employee_type=status).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True,employee_type=status).aggregate(Sum('before_penalty_amount'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status)
                        el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__department=department, month=month,year=year,salary_mode=True,employee__emplyment_status=status)

                    ot_hour = 0
                    total_payable_taka = 0
                    total_payable_taka_attendance_bonus = 0

                    dept_deduct=0
                    for item in salary_sheets:
                        employee_late_amount=0
                        if item.late_count==True:
                            employee_late_amount=item.late_penalty_amount+item.before_penalty_amount
                        dept_deduct+=item.absent_penalty_amount+item.ml_amount+employee_late_amount
                        if item.employee.over_time=='Eligible':
                            ot_hour += item.over_time_hours
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)
                        else:
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount)) - item.stamp + item.attendance_bonus_amount)
                    el_amount=0
                    for item in el :
                        el_amount += round(item.payable_amount)
                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                    if manpower == 0:
                        el_amount=0
                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0
                    night_bonus=night_bonus['night_bill__sum'] if night_bonus['night_bill__sum'] is not None else 0
                    tiffin_bill=tiffin_bill['tiffin_bill__sum'] if tiffin_bill['tiffin_bill__sum'] is not None else 0
                    tax=tax['tax__sum'] if tax['tax__sum'] is not None else 0
                    late_amount=late_amount['late_penalty_amount__sum'] if late_amount['late_penalty_amount__sum'] is not None else 0
                    before_late_amount=before_late_amount['before_penalty_amount__sum'] if before_late_amount['before_penalty_amount__sum'] is not None else 0
                    lunch =lunch['lunch_bill__sum'] if  lunch['lunch_bill__sum'] is not None else 0
                    stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0

                    overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0


                    additional_salary=additional_salary_models.AdditionalSalary.objects.filter(month=month,year=year,branch = branch,)
                    grand_tax +=tax
                    grand_night+=night_bonus
                    grand_tiffin+=tiffin_bill
                    grand_gross += dept_gross
                    grand_deduct+=dept_deduct
                    grand_late_amount+=late_amount+before_late_amount
                    grand_ot_hour += ot_hour
                    grand_lunch +=lunch
                    grand_ot_taka += overtime_payable_taka
                    grand_stamp += int(stamp)
                    grand_attendance_bonus += attendance_bonus
                    grand_total_el +=el_amount
                    grand_payable_taka += total_payable_taka
                    grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus
                    row_context ={
                        'Department': department,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'dept_deduct':dept_deduct,
                        'Attendance_Bonus': attendance_bonus,
                        'night_bonus':night_bonus,
                        'tiffin_bill':tiffin_bill,
                        'lunch':lunch,
                        'tax':tax,
                        "Overtime_Payable_Taka":overtime_payable_taka ,
                        'OT_Hour':ot_hour,
                        'stamp':stamp,
                        'el_amount':el_amount,
                        "total_payable_taka":total_payable_taka + el_amount + night_bonus +  tiffin_bill -(tax+lunch+late_amount+before_late_amount),
                        "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                    }
                    item_list.append(row_context)
                    grand_manpower += manpower
                    manpower=0

                return render(request,'report_app/salary_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'item_list':item_list,
                        'year_month_wise_form':year_month_form,
                        'search_form':search_form,
                        'grand_gross' : grand_gross,
                        'grand_total_employee':grand_total_employee,
                        'grand_total_running_employee':grand_total_running_employee,
                        'grand_total_new_employee':grand_total_new_employee,
                        'grand_total_resing_employee':grand_total_resing_employee,
                        'grand_total_leftee_employee':grand_total_leftee_employee,
                        'grand_deduct':grand_deduct,
                        'grand_total_el':grand_total_el,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'grand_attendance_bonus' : grand_attendance_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_night':grand_night,
                        'grand_tiffin':grand_tiffin,
                        'grand_tax':grand_tax,
                        'grand_lunch':grand_lunch,
                        'grand_payable_taka' :grand_payable_taka + grand_total_el + grand_night+ grand_tiffin - (grand_tax+ grand_lunch+grand_late_amount ),
                        'user_permission_list':user_permission_list,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                        'additional_salary':additional_salary
                    })
            return HttpResponse("Form is not valid")
        return render(request,'report_app/salary_summary_report/index.html',context={
                        # 'branch': branch,
                        'year_month_wise_form':year_month_form,
                        'search_form':search_form,
                        'user_permission_list':user_permission_list
                    })  
    elif request.user.user_type == 'Sister_Organization_admin':
        year_month_form =   salary_summary_forms.YearMonthWiseForm()
        search_form = global_forms.SisterAdminSearchSalarySummaryForms()
        search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
        if request.method=='POST':
            year_month_form =   salary_summary_forms.YearMonthWiseForm(request.POST)
            search_form = global_forms.SisterAdminSearchSalarySummaryForms(request.POST)
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if year_month_form.is_valid() and search_form.is_valid():
                branch = search_form.cleaned_data['branch']
                month = int(year_month_form.cleaned_data['month'])
                year = int(year_month_form.cleaned_data['year'])
                status = year_month_form.cleaned_data['status']
                item_list = []
                grand_gross = 0
                grand_tax=0
                grand_lunch=0
                grand_ot_hour = 0
                grand_deduct=0
                grand_late_amount=0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_attendance_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                grand_total_el=0
                grand_night=0
                grand_tiffin=0
                grand_total_running_employee=0
                grand_total_new_employee=0
                grand_total_resing_employee=0
                grand_total_leftee_employee=0
                grand_total_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year).aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year).aggregate(Count('id'))['id__count'] is not None else 0 
                if status == "all":
                    grand_total_running_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='running').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='running').aggregate(Count('id'))['id__count'] is not None else 0 
                    # print('grand_total_running_employee',grand_total_running_employee)
                    grand_total_new_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='new employee').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='new employee').aggregate(Count('id'))['id__count'] is not None else 0 
                    grand_total_resing_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='resign').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='resign').aggregate(Count('id'))['id__count'] is not None else 0 
                    grand_total_leftee_employee=payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='left').aggregate(Count('id'))['id__count'] if payroll_models.SalarySheets.objects.filter(branch=request.user.branch,month=month,year=year,employee_type='left').aggregate(Count('id'))['id__count'] is not None else 0 
                department_list = department_models.Departments.objects.filter(branch = branch)
                for department in department_list:
                    row_context ={}
                    if status == "all":
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Sum('night_bill'))
                        tiffin_bill= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Sum('tiffin_bill'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year).aggregate(Sum('lunch_bill'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True).aggregate(Sum('before_penalty_amount'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year).aggregate(Sum('tax'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year)
                        el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__department=department, month=month,year=year,salary_mode=True)
                    elif status == "without_left":
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tax'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True).exclude(employee_type='left').aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True).exclude(employee_type='left').aggregate(Sum('before_penalty_amount'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year).exclude(employee_type='left')
                        el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__department=department, month=month,year=year,salary_mode=True).exclude(employee__emplyment_status='left')
                    else:
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Count('id'))

                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('employee__gross_salary'))

                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('tax'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True,employee_type=status).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,late_count=True,employee_type=status).aggregate(Sum('before_penalty_amount'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,department=department, month=month,year=year,employee_type=status)
                        el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__department=department, month=month,year=year,salary_mode=True,employee__emplyment_status=status)

                    ot_hour = 0
                    total_payable_taka = 0
                    total_payable_taka_attendance_bonus = 0
                    dept_deduct=0
                    for item in salary_sheets:
                        employee_late_amount=0
                        if item.late_count==True:
                            employee_late_amount=item.late_penalty_amount+item.before_penalty_amount
                        dept_deduct+=item.absent_penalty_amount+item.ml_amount+employee_late_amount
                        if item.employee.over_time=='Eligible':
                            ot_hour += item.over_time_hours
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)
                        else:
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount)) - item.stamp + item.attendance_bonus_amount)
                    el_amount=0
                    for item in el :
                        el_amount += round(item.payable_amount)
                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                    if manpower == 0:
                        el_amount=0
                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0
                    night_bonus=night_bonus['night_bill__sum'] if night_bonus['night_bill__sum'] is not None else 0
                    late_amount=late_amount['late_penalty_amount__sum'] if late_amount['late_penalty_amount__sum'] is not None else 0
                    before_late_amount=before_late_amount['before_penalty_amount__sum'] if before_late_amount['before_penalty_amount__sum'] is not None else 0
                    tiffin_bill=tiffin_bill['tiffin_bill__sum'] if tiffin_bill['tiffin_bill__sum'] is not None else 0
                    tax=tax['tax__sum'] if tax['tax__sum'] is not None else 0
                    lunch =lunch['lunch_bill__sum'] if  lunch['lunch_bill__sum'] is not None else 0
                    stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0

                    overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0

                    additional_salary=additional_salary_models.AdditionalSalary.objects.filter(month=month,year=year,branch = branch,)
                    grand_tax +=tax
                    grand_night+=night_bonus
                    grand_tiffin+=tiffin_bill
                    grand_gross += dept_gross
                    grand_deduct+=dept_deduct
                    grand_late_amount+=late_amount+before_late_amount
                    grand_ot_hour += ot_hour
                    grand_lunch +=lunch
                    grand_ot_taka += overtime_payable_taka
                    grand_stamp += int(stamp)
                    grand_attendance_bonus += attendance_bonus
                    grand_total_el +=el_amount
                    grand_payable_taka += total_payable_taka
                    grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus
                    row_context ={
                        'Department': department,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'dept_deduct':dept_deduct,
                        'Attendance_Bonus': attendance_bonus,
                        'night_bonus':night_bonus,
                        'tiffin_bill':tiffin_bill,
                        'lunch':lunch,
                        'tax':tax,
                        "Overtime_Payable_Taka":overtime_payable_taka ,
                        'OT_Hour':ot_hour,
                        'stamp':stamp,
                        'el_amount':el_amount,
                        "total_payable_taka":total_payable_taka + el_amount + night_bonus +  tiffin_bill - (tax+lunch+late_amount+before_late_amount),
                        "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                    }
                    item_list.append(row_context)
                    grand_manpower += manpower
                    manpower=0

                return render(request,'report_app/salary_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'item_list':item_list,
                        'year_month_wise_form':year_month_form,
                        'search_form':search_form,
                        'grand_gross' : grand_gross,
                        'grand_total_employee':grand_total_employee,
                        'grand_total_running_employee':grand_total_running_employee,
                        'grand_total_new_employee':grand_total_new_employee,
                        'grand_total_resing_employee':grand_total_resing_employee,
                        'grand_total_leftee_employee':grand_total_leftee_employee,
                        'grand_deduct':grand_deduct,
                        'grand_total_el':grand_total_el,
                        'grand_tax':grand_tax,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'grand_attendance_bonus' : grand_attendance_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_night':grand_night,
                        'grand_tiffin':grand_tiffin,
                        'grand_lunch':grand_lunch,
                        'grand_payable_taka' :grand_payable_taka + grand_total_el + grand_night+ grand_tiffin  - (grand_tax+ grand_lunch+grand_late_amount),
                        'user_permission_list':user_permission_list,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                        'additional_salary':additional_salary
                    })
            return HttpResponse("Form is not valid")
        return render(request,'report_app/salary_summary_report/index.html',context={
                        # 'branch': branch,
                        'year_month_wise_form':year_month_form,
                        'search_form':search_form,
                        'user_permission_list':user_permission_list
                    }) 
    return HttpResponse("Only Branch admin and Mother Admin is at live")
    




def partial_salary_summary_report(request):
    user_permission_list = permission_function.has_permissions(request)
    if request.user.user_type == 'Branch':
        year_month_form =   salary_summary_forms.YearMonthWiseForm()
        if request.method=='POST':
            year_month_form =   salary_summary_forms.YearMonthWiseForm(request.POST)
            if year_month_form.is_valid():
                month = int(year_month_form.cleaned_data['month'])
                year = int(year_month_form.cleaned_data['year'])
                status = year_month_form.cleaned_data['status']
                item_list = []
                grand_gross = 0
                grand_ot_hour = 0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_attendance_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                department_list = department_models.Departments.objects.filter(branch = request.user.branch)
                for department in department_list:
                    row_context ={}
                    if status == "all":
                        manpower = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).aggregate(Count('id'))
                        dept_gross = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                        
                        overtime_payable_taka = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year)
                    elif status == "without_left":
                        manpower = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                        dept_gross = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                        
                        overtime_payable_taka = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).exclude(employee_type='left')
                        
                    else:
                        manpower = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,employee_type=status).aggregate(Count('id'))

                        dept_gross = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,employee_type__icontains=status).aggregate(Sum('employee__gross_salary'))

                        attendance_bonus = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                        
                        overtime_payable_taka = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                        stamp =  payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,employee_type__icontains=status).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,employee_type=status)

                    ot_hour = 0
                    total_payable_taka = 0
                    total_payable_taka_attendance_bonus = 0

                    for item in salary_sheets:
                        if item.employee.over_time=='Eligible':
                            ot_hour += int(item.over_time_hours)
                        temp_gross=(item.gross_salary)/30
                        # demo_gross=temp_gross*(item.total_present_day)
                        demo_gross=temp_gross*(item.total_working_day+item.weekly_holiday+item.general_holiday)
                        total_payable_taka_attendance_bonus += demo_gross+item.attendance_bonus_amount
                        total_payable_taka +=  math.floor(((demo_gross - (item.absent_penalty_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)

                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 

                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0

                    stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0

                    overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0

                   
                    grand_gross += dept_gross
                    grand_ot_hour += ot_hour
                    grand_ot_taka += overtime_payable_taka
                    grand_stamp += int(stamp)
                    grand_attendance_bonus += attendance_bonus
                    grand_manpower += manpower
                    grand_payable_taka += total_payable_taka
                    grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus

                    row_context ={
                        'Department': department,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'Attendance_Bonus': attendance_bonus,
                        "Overtime_Payable_Taka":overtime_payable_taka ,
                        'OT_Hour':ot_hour,
                        'stamp':stamp,
                        "total_payable_taka":total_payable_taka,
                        "total_payable_taka_attendance_bonus":math.floor(total_payable_taka_attendance_bonus)

                    }
                    item_list.append(row_context)


                return render(request,'report_app/partial_salary_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'item_list':item_list,
                        'year_month_wise_form':year_month_form,
                        'grand_gross' : grand_gross,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'grand_attendance_bonus' : grand_attendance_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_payable_taka' :grand_payable_taka,
                        'user_permission_list':user_permission_list,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus
                    })
            return HttpResponse("Form is not valid")
        return render(request,'report_app/partial_salary_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'year_month_wise_form':year_month_form,
                        'user_permission_list':user_permission_list
                    })
    elif request.user.user_type == 'Mother_Organization_admin':  
        year_month_form =   salary_summary_forms.YearMonthWiseForm()
        search_form = global_forms.MotherAdminSearchLineWiseForms()
        if request.method=='POST':
            year_month_form =   salary_summary_forms.YearMonthWiseForm(request.POST)
            search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
            if year_month_form.is_valid() and search_form.is_valid() :
                sister_organization = search_form.cleaned_data['sister_organization']
                branch = search_form.cleaned_data['branch']
                month = int(year_month_form.cleaned_data['month'])
                year = int(year_month_form.cleaned_data['year'])
                status = year_month_form.cleaned_data['status']
                item_list = []
                grand_gross = 0
                grand_ot_hour = 0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_attendance_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                department_list = department_models.Departments.objects.filter(branch = branch.id)
                for department in department_list:
                    row_context ={}
                    if status == "all":
                        manpower = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year).aggregate(Count('id'))
                        dept_gross = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year).aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                        
                        overtime_payable_taka = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year)
                    elif status == "without_left":
                        manpower = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                        dept_gross = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                        
                        overtime_payable_taka = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year).exclude(employee_type='left')
                    else:
                        manpower = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year,employee_type=status).aggregate(Count('id'))

                        dept_gross = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year,employee_type__icontains=status).aggregate(Sum('employee__gross_salary'))

                        attendance_bonus = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                        
                        overtime_payable_taka = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                        stamp =  payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year,employee_type__icontains=status).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch=branch.id,employee__department=department, month=month,year=year,employee_type=status)

                    ot_hour = 0
                    total_payable_taka = 0
                    total_payable_taka_attendance_bonus = 0

                    for item in salary_sheets:
                        if item.employee.over_time=='Eligible':
                            ot_hour += int(item.over_time_hours)
                        temp_gross=(item.gross_salary)/30
                        # demo_gross=temp_gross*(item.total_present_day)
                        demo_gross=temp_gross*(item.total_working_day+item.weekly_holiday+item.general_holiday)
                        total_payable_taka_attendance_bonus += demo_gross+item.attendance_bonus_amount
                        total_payable_taka +=  math.floor(((demo_gross - (item.absent_penalty_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)

                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 

                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0

                    stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0

                    overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0

                   
                    grand_gross += dept_gross
                    grand_ot_hour += ot_hour
                    grand_ot_taka += overtime_payable_taka
                    grand_stamp += int(stamp)
                    grand_attendance_bonus += attendance_bonus
                    grand_manpower += manpower
                    grand_payable_taka += total_payable_taka
                    grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus

                    row_context ={
                        'Department': department,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'Attendance_Bonus': attendance_bonus,
                        "Overtime_Payable_Taka":overtime_payable_taka ,
                        'OT_Hour':ot_hour,
                        'stamp':stamp,
                        "total_payable_taka":total_payable_taka,
                        "total_payable_taka_attendance_bonus":math.floor(total_payable_taka_attendance_bonus)

                    }
                    item_list.append(row_context)


                return render(request,'report_app/partial_salary_summary_report/index.html',context={
                        'branch': branch,
                        'item_list':item_list,
                        'year_month_wise_form':year_month_form,
                        'grand_gross' : grand_gross,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'search_form':search_form,
                        'grand_attendance_bonus' : grand_attendance_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_payable_taka' :grand_payable_taka,
                        'user_permission_list':user_permission_list,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus
                    })
            return HttpResponse("Form is not valid")
        return render(request,'report_app/partial_salary_summary_report/index.html',context={
                        # 'branch': branch,
                        'search_form':search_form,
                        'year_month_wise_form':year_month_form,
                        'user_permission_list':user_permission_list
                    })
    return HttpResponse("Only Branch admin Mother Admin is at live")


def salary_summary_line_wise_report(request):
    user_permission_list = permission_function.has_permissions(request)
    if request.user.user_type == 'Branch':
        year_month_form =   salary_summary_forms.YearMonthWiseForm()
        if request.method=='POST':
            year_month_form =   salary_summary_forms.YearMonthWiseForm(request.POST)
            if year_month_form.is_valid():
                month = int(year_month_form.cleaned_data['month'])
                year = int(year_month_form.cleaned_data['year'])
                status = year_month_form.cleaned_data['status']
                item_list = []
                grand_gross = 0
                grand_ot_hour = 0
                grand_deduct=0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_tax=0
                grand_lunch=0
                grand_attendance_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                grand_total_el=0
                grand_night=0
                grand_tiffin=0
                working_place_list = working_place_models.WorkingPlace.objects.filter(branch = request.user.branch).order_by('id')
                for working_place in working_place_list:
                    row_context ={}
                    if status == "all":
                        manpower = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).aggregate(Count('id'))
                        employee_id_list = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).values_list('employee')
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).aggregate(Sum('night_bill'))
                        tiffin_bill= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).aggregate(Sum('tax'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).aggregate(Sum('lunch_bill'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,late_count=True).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,late_count=True).aggregate(Sum('before_penalty_amount'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year)
                        employee_id_list = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).values_list('employee',flat=True)
                        el=el_payment_models.ELPayment.objects.filter(branch=request.user.branch, month=month,year=year,salary_mode=True,employee__id__in=list(employee_id_list))
                    elif status == "without_left":
                        manpower = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tax'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,late_count=True).exclude(employee_type='left').aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,late_count=True).exclude(employee_type='left').aggregate(Sum('before_penalty_amount'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).exclude(employee_type='left')

                        employee_id_list = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').values_list('employee',flat=True)
                        el=el_payment_models.ELPayment.objects.filter(branch=request.user.branch,month=month,year=year,salary_mode=True,employee__id__in=list(employee_id_list)).exclude(employee__emplyment_status='left')

                    else:
                        manpower = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Count('id'))

                        dept_gross = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('employee__gross_salary'))

                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('tiffin_bill'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,late_count=True,employee_type=status).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,late_count=True,employee_type=status).aggregate(Sum('before_penalty_amount'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('tax'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                        lunch= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('lunch_bill'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,employee_type=status)

                        employee_id_list = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,working_place=working_place, month=month,year=year,employee_type=status).values_list('employee',flat=True)
                        el=el_payment_models.ELPayment.objects.filter(branch=request.user.branch, month=month,year=year,salary_mode=True,employee__id__in=list(employee_id_list))

                    ot_hour = 0
                    total_payable_taka = 0
                    total_payable_taka_attendance_bonus = 0

                    dept_deduct=0
                    for item in salary_sheets:
                        employee_late_amount=0
                        if item.late_count==True:
                            employee_late_amount=item.late_penalty_amount+item.before_penalty_amount
                        dept_deduct+=item.absent_penalty_amount+item.ml_amount+employee_late_amount
                        if item.employee.over_time=='Eligible':
                            ot_hour += item.over_time_hours
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)
                        else:
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount)) - item.stamp + item.attendance_bonus_amount)
                    el_amount=0
                    for item in el :
                        el_amount += round(item.payable_amount)

                    
                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                    if manpower == 0:
                        el_amount=0
                    # print('manpower',manpower)
                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0
                    late_amount=late_amount['late_penalty_amount__sum'] if late_amount['late_penalty_amount__sum'] is not None else 0
                    before_late_amount=before_late_amount['before_penalty_amount__sum'] if before_late_amount['before_penalty_amount__sum'] is not None else 0
                    attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0
                    night_bonus=night_bonus['night_bill__sum'] if night_bonus['night_bill__sum'] is not None else 0
                    tiffin_bill=tiffin_bill['tiffin_bill__sum'] if tiffin_bill['tiffin_bill__sum'] is not None else 0
                    stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0
                    tax=tax['tax__sum'] if tax['tax__sum'] is not None else 0
                    lunch =lunch['lunch_bill__sum'] if  lunch['lunch_bill__sum'] is not None else 0
                    overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0

                    additional_salary=additional_salary_models.AdditionalSalary.objects.filter(month=month,year=year,branch=request.user.branch,)
                    grand_tax +=tax
                    grand_night+=night_bonus
                    grand_tiffin+=tiffin_bill
                    grand_gross += dept_gross
                    grand_deduct+=dept_deduct
                    grand_ot_hour += ot_hour
                    grand_lunch +=lunch
                    grand_ot_taka += overtime_payable_taka
                    grand_stamp += int(stamp)
                    grand_attendance_bonus += attendance_bonus
                    grand_total_el +=el_amount
                    grand_payable_taka += total_payable_taka
                    grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus
                    row_context ={
                        'Department': working_place,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'dept_deduct':dept_deduct,
                        'Attendance_Bonus': attendance_bonus,
                        'night_bonus':night_bonus,
                        'tiffin_bill':tiffin_bill,
                        'lunch':lunch,
                        'tax':tax,
                        "Overtime_Payable_Taka":overtime_payable_taka ,
                        'OT_Hour':ot_hour,
                        'stamp':stamp,
                        'el_amount':el_amount,
                        "total_payable_taka":total_payable_taka + el_amount + night_bonus +  tiffin_bill - (tax+lunch),
                        "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                    }
                    item_list.append(row_context)
                    grand_manpower += manpower
                    manpower=0

                return render(request,'report_app/salary_summary_report/line_wise_summary.html',context={
                        'branch': request.user.branch,
                        'item_list':item_list,
                        'year_month_wise_form':year_month_form,
                        'grand_gross' : grand_gross,
                        'grand_total_el':grand_total_el,
                        'grand_deduct':grand_deduct,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'grand_tax':grand_tax,
                        'grand_attendance_bonus' : grand_attendance_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_night':grand_night,
                        'grand_tiffin':grand_tiffin,
                        'grand_lunch':grand_lunch,
                        'grand_payable_taka' :grand_payable_taka + grand_total_el + grand_night+ grand_tiffin - (grand_tax+ grand_lunch),
                        'user_permission_list':user_permission_list,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                        'additional_salary':additional_salary
                    })
            return HttpResponse("Form is not valid")
        return render(request,'report_app/salary_summary_report/line_wise_summary.html',context={
                        'branch': request.user.branch,
                        'year_month_wise_form':year_month_form,
                        'user_permission_list':user_permission_list
                    })
    elif request.user.user_type == 'Mother_Organization_admin':  
        year_month_form =   salary_summary_forms.YearMonthWiseForm()
        search_form = global_forms.MotherAdminSalarySummaryForms()
        if request.method=='POST':
            year_month_form =   salary_summary_forms.YearMonthWiseForm(request.POST)
            search_form = global_forms.MotherAdminSalarySummaryForms(request.POST)
            if year_month_form.is_valid() and search_form.is_valid():
                sister_organization = search_form.cleaned_data['sister_organization']
                branch = search_form.cleaned_data['branch']
                month = int(year_month_form.cleaned_data['month'])
                year = int(year_month_form.cleaned_data['year'])
                status = year_month_form.cleaned_data['status']
                item_list = []
                grand_gross = 0
                grand_tax=0
                grand_lunch=0
                grand_deduct=0
                grand_ot_hour = 0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_attendance_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                grand_total_el=0
                grand_night=0
                grand_tiffin=0
                working_place_list = working_place_models.WorkingPlace.objects.filter(branch = branch).order_by('id')
                for working_place in working_place_list:
                    row_context ={}
                    if status == "all":
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Sum('night_bill'))
                        tiffin_bill= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year).aggregate(Sum('tax'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True).aggregate(Sum('before_penalty_amount'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year).aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year)
                        
                        employee_id_list = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).values_list('employee',flat=True)
                        el=el_payment_models.ELPayment.objects.filter(branch = branch, month=month,year=year,salary_mode=True,employee__id__in=list(employee_id_list))
                        # el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=working_place, month=month,year=year,salary_mode=True)
                    elif status == "without_left":
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tax'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('lunch_bill'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True).exclude(employee_type='left').aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True).exclude(employee_type='left').aggregate(Sum('before_penalty_amount'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left')
                        employee_id_list = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').values_list('employee',flat=True)
                        el=el_payment_models.ELPayment.objects.filter(branch = branch,month=month,year=year,salary_mode=True,employee__id__in=list(employee_id_list))
                        # el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=working_place, month=month,year=year,salary_mode=True).exclude(employee__emplyment_status='left')
                    else:
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Count('id'))

                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('employee__gross_salary'))

                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True,employee_type=status).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True,employee_type=status).aggregate(Sum('before_penalty_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('tax'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status)
                        employee_id_list = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).values_list('employee',flat=True)
                        el=el_payment_models.ELPayment.objects.filter(branch = branch, month=month,year=year,salary_mode=True,employee__id__in=list(employee_id_list))
                        # el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=working_place, month=month,year=year,salary_mode=True,employee__emplyment_status=status)

                    ot_hour = 0
                    total_payable_taka = 0
                    total_payable_taka_attendance_bonus = 0

                    dept_deduct=0
                    for item in salary_sheets:
                        employee_late_amount=0
                        if item.late_count==True:
                            employee_late_amount=item.late_penalty_amount+item.before_penalty_amount
                        dept_deduct+=item.absent_penalty_amount+item.ml_amount+employee_late_amount
                        if item.employee.over_time=='Eligible':
                            ot_hour += int(item.over_time_hours)
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)
                        else:
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount)) - item.stamp + item.attendance_bonus_amount)
                    el_amount=0
                    for item in el :
                        el_amount += round(item.payable_amount)
                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                    if manpower == 0:
                        el_amount=0
                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0
                    night_bonus=night_bonus['night_bill__sum'] if night_bonus['night_bill__sum'] is not None else 0
                    tiffin_bill=tiffin_bill['tiffin_bill__sum'] if tiffin_bill['tiffin_bill__sum'] is not None else 0
                    tax=tax['tax__sum'] if tax['tax__sum'] is not None else 0
                    lunch =lunch['lunch_bill__sum'] if  lunch['lunch_bill__sum'] is not None else 0
                    stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0
                    late_amount=late_amount['late_penalty_amount__sum'] if late_amount['late_penalty_amount__sum'] is not None else 0
                    before_late_amount=before_late_amount['before_penalty_amount__sum'] if before_late_amount['before_penalty_amount__sum'] is not None else 0
                    overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0


                    additional_salary=additional_salary_models.AdditionalSalary.objects.filter(month=month,year=year,branch = branch,)
                    grand_tax +=tax
                    grand_night+=night_bonus
                    grand_tiffin+=tiffin_bill
                    grand_gross += dept_gross
                    grand_deduct+=dept_deduct
                    grand_ot_hour += ot_hour
                    grand_lunch +=lunch
                    grand_ot_taka += overtime_payable_taka
                    grand_stamp += int(stamp)
                    grand_attendance_bonus += attendance_bonus
                    grand_total_el +=el_amount
                    grand_payable_taka += total_payable_taka
                    grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus
                    row_context ={
                        'Department': working_place,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'Attendance_Bonus': attendance_bonus,
                        'night_bonus':night_bonus,
                        'tiffin_bill':tiffin_bill,
                        'lunch':lunch,
                        'tax':tax,
                        "Overtime_Payable_Taka":overtime_payable_taka ,
                        'OT_Hour':ot_hour,
                        'stamp':stamp,
                        'dept_deduct':dept_deduct,
                        'el_amount':el_amount,
                        "total_payable_taka":total_payable_taka + el_amount + night_bonus +  tiffin_bill -(tax+lunch),
                        "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                    }
                    item_list.append(row_context)
                    grand_manpower += manpower
                    manpower=0

                return render(request,'report_app/salary_summary_report/line_wise_summary.html',context={
                        'branch': request.user.branch,
                        'item_list':item_list,
                        'year_month_wise_form':year_month_form,
                        'search_form':search_form,
                        'grand_gross' : grand_gross,
                        'grand_total_el':grand_total_el,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_deduct':grand_deduct,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'grand_attendance_bonus' : grand_attendance_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_night':grand_night,
                        'grand_tiffin':grand_tiffin,
                        'grand_tax':grand_tax,
                        'grand_lunch':grand_lunch,
                        'grand_payable_taka' :grand_payable_taka + grand_total_el + grand_night+ grand_tiffin - (grand_tax+ grand_lunch),
                        'user_permission_list':user_permission_list,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                        'additional_salary':additional_salary
                    })
            return HttpResponse("Form is not valid")
        return render(request,'report_app/salary_summary_report/line_wise_summary.html',context={
                        # 'branch': branch,
                        'year_month_wise_form':year_month_form,
                        'search_form':search_form,
                        'user_permission_list':user_permission_list
                    })  
    elif request.user.user_type == 'Sister_Organization_admin':
        year_month_form =   salary_summary_forms.YearMonthWiseForm()
        search_form = global_forms.SisterAdminSearchSalarySummaryForms()
        search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
        if request.method=='POST':
            year_month_form =   salary_summary_forms.YearMonthWiseForm(request.POST)
            search_form = global_forms.SisterAdminSearchSalarySummaryForms(request.POST)
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if year_month_form.is_valid() and search_form.is_valid():
                branch = search_form.cleaned_data['branch']
                month = int(year_month_form.cleaned_data['month'])
                year = int(year_month_form.cleaned_data['year'])
                status = year_month_form.cleaned_data['status']
                item_list = []
                grand_gross = 0
                grand_tax=0
                grand_lunch=0
                grand_ot_hour = 0
                grand_ot_taka = 0
                grand_stamp = 0
                grand_deduct=0
                grand_attendance_bonus = 0
                grand_manpower = 0
                grand_payable_taka = 0
                grand_total_payable_taka_attendance_bonus=0
                grand_total_el=0
                grand_night=0
                grand_tiffin=0
                working_place_list = working_place_models.WorkingPlace.objects.filter(branch = branch).order_by('id')
                for working_place in working_place_list:
                    row_context ={}
                    if status == "all":
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Sum('night_bill'))
                        tiffin_bill= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Sum('tiffin_bill'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year).aggregate(Sum('lunch_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year).aggregate(Sum('tax'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True).aggregate(Sum('before_penalty_amount'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year)
                        employee_id_list = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).values_list('employee',flat=True)
                        el=el_payment_models.ELPayment.objects.filter(branch = branch, month=month,year=year,salary_mode=True,employee__id__in=list(employee_id_list))
                        # el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=working_place, month=month,year=year,salary_mode=True)
                    elif status == "without_left":
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tax'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left')
                        # el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=working_place, month=month,year=year,salary_mode=True).exclude(employee__emplyment_status='left')
                        employee_id_list = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year).exclude(employee_type='left').values_list('employee',flat=True)
                        el=el_payment_models.ELPayment.objects.filter(branch = branch, month=month,year=year,salary_mode=True,employee__id__in=list(employee_id_list))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True,employee_type=status).exclude(employee_type='left').aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True,employee_type=status).exclude(employee_type='left').aggregate(Sum('before_penalty_amount'))
                    else:
                        manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Count('id'))

                        dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('employee__gross_salary'))

                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                        night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('night_bill'))
                        tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('tiffin_bill'))
                        tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('tax'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True,employee_type=status).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,late_count=True,employee_type=status).aggregate(Sum('before_penalty_amount'))
                        lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('lunch_bill'))
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                        stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status)
                        employee_id_list = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=working_place, month=month,year=year,employee_type=status).values_list('employee',flat=True)
                        print('employee_id_list',employee_id_list)
                        el=el_payment_models.ELPayment.objects.filter(branch = branch,month=month,year=year,salary_mode=True,employee__id__in=list(employee_id_list))
                        # el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=working_place, month=month,year=year,salary_mode=True,employee__emplyment_status=status)

                    ot_hour = 0
                    total_payable_taka = 0
                    total_payable_taka_attendance_bonus = 0

                    dept_deduct=0
                    for item in salary_sheets:
                        employee_late_amount=0
                        if item.late_count==True:
                            employee_late_amount=item.late_penalty_amount+item.before_penalty_amount
                        dept_deduct+=item.absent_penalty_amount+item.ml_amount+employee_late_amount
                        if item.employee.over_time=='Eligible':
                            ot_hour += int(item.over_time_hours)
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)
                        else:
                            total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount))))+item.attendance_bonus_amount
                            total_payable_taka +=  math.floor((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount+employee_late_amount)) - item.stamp + item.attendance_bonus_amount)
                    el_amount=0
                    for item in el :
                        el_amount += round(item.payable_amount)
                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                    if manpower == 0:
                        el_amount=0
                    print('el_amount',el_amount)
                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0
                    night_bonus=night_bonus['night_bill__sum'] if night_bonus['night_bill__sum'] is not None else 0
                    tiffin_bill=tiffin_bill['tiffin_bill__sum'] if tiffin_bill['tiffin_bill__sum'] is not None else 0
                    tax=tax['tax__sum'] if tax['tax__sum'] is not None else 0
                    lunch =lunch['lunch_bill__sum'] if  lunch['lunch_bill__sum'] is not None else 0
                    stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0
                    late_amount=late_amount['late_penalty_amount__sum'] if late_amount['late_penalty_amount__sum'] is not None else 0
                    before_late_amount=before_late_amount['before_penalty_amount__sum'] if before_late_amount['before_penalty_amount__sum'] is not None else 0
                    overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0

                    additional_salary=additional_salary_models.AdditionalSalary.objects.filter(month=month,year=year,branch = branch,)
                    grand_tax +=tax
                    grand_night+=night_bonus
                    grand_tiffin+=tiffin_bill
                    grand_gross += dept_gross
                    grand_ot_hour += ot_hour
                    grand_lunch +=lunch
                    grand_ot_taka += overtime_payable_taka
                    grand_stamp += int(stamp)
                    grand_attendance_bonus += attendance_bonus
                    grand_total_el +=el_amount
                    grand_payable_taka += total_payable_taka
                    grand_deduct+=dept_deduct
                    grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus
                    row_context ={
                        'Department': working_place,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'Attendance_Bonus': attendance_bonus,
                        'night_bonus':night_bonus,
                        'tiffin_bill':tiffin_bill,
                        'lunch':lunch,
                        'tax':tax,
                        "Overtime_Payable_Taka":overtime_payable_taka ,
                        'OT_Hour':ot_hour,
                        'stamp':stamp,
                        'el_amount':el_amount,
                        'dept_deduct':dept_deduct,
                        "total_payable_taka":total_payable_taka + el_amount + night_bonus +  tiffin_bill - (tax+lunch),
                        "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                    }
                    item_list.append(row_context)
                    grand_manpower += manpower
                    manpower=0

                return render(request,'report_app/salary_summary_report/line_wise_summary.html',context={
                        'branch': request.user.branch,
                        'item_list':item_list,
                        'year_month_wise_form':year_month_form,
                        'search_form':search_form,
                        'grand_gross' : grand_gross,
                        'grand_total_el':grand_total_el,
                        'grand_tax':grand_tax,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_stamp' : grand_stamp,
                        'grand_attendance_bonus' : grand_attendance_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_night':grand_night,
                        'grand_tiffin':grand_tiffin,
                        'grand_deduct':grand_deduct,
                        'grand_lunch':grand_lunch,
                        'grand_payable_taka' :grand_payable_taka + grand_total_el + grand_night+ grand_tiffin  - (grand_tax+ grand_lunch ),
                        'user_permission_list':user_permission_list,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                        'additional_salary':additional_salary
                    })
            # return HttpResponse("Form is not valid")
        return render(request,'report_app/salary_summary_report/line_wise_summary.html',context={
                        # 'branch': branch,
                        'year_month_wise_form':year_month_form,
                        'search_form':search_form,
                        'user_permission_list':user_permission_list
                    }) 
    return HttpResponse("Only Branch admin and Mother Admin is at live")





def salary_head_office_summary_report(request):
    if request.user.user_type == 'Mother_Organization_admin':
        user_permission_list = permission_function.has_permissions(request)
        search_form= global_forms.MotherAdminSalarySummaryHeadOfficeForms()
        form =   salary_summary_forms.YearMonthWiseForm()
        if request.method=='POST':
            search_form= global_forms.MotherAdminSalarySummaryHeadOfficeForms(request.POST)
            form =  salary_summary_forms.YearMonthWiseForm(request.POST)
            if search_form.is_valid() and form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = search_form.cleaned_data['sister_organization']
                branch_id = search_form.cleaned_data['branch']
                month = int(form.cleaned_data['month'])
                year = int(form.cleaned_data['year'])
                status = form.cleaned_data['status']
                if branch_id == None:
                    item_list = []
                    grand_gross = 0
                    grand_tax=0
                    grand_lunch=0
                    grand_ot_hour = 0
                    grand_ot_taka = 0
                    grand_stamp = 0
                    grand_attendance_bonus = 0
                    grand_total_absent_penalty_amount=0
                    grand_manpower = 0
                    grand_payable_taka = 0
                    grand_total_payable_taka_attendance_bonus=0
                    grand_total_el=0
                    grand_night=0
                    grand_tiffin=0
                    grand_late_amount=0
                    grand_total_advance_salary=0
                    grand_total_loan=0
                    grand_total_duduction=0
                    grand_total_payable=0
                    sister_organization_obj=sister_organization_models.SisterOrganizations.objects.get(id=sister_organization_id.id)
                    branch_list=branch_models.Branches.objects.filter(sister_organization_id=sister_organization_id)

                    for branch in branch_list:
                        print('branch',branch)
                        line_list=working_place_models.WorkingPlace.objects.filter(branch=branch)
                        for work_palce in line_list:

                            row_context ={}
                    
                            if status == "all":
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Count('id'))
                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('gross_salary'))
                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('night_bill'))
                                tiffin_bill= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year)
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True)
                            elif status == "without_left":
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('gross_salary'))
                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('night_bill'))
                                tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left')
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True).exclude(employee__emplyment_status='left')
                            else:
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Count('id'))

                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('gross_salary'))

                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('night_bill'))
                                tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status)
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True,employee__emplyment_status=status)

                            ot_hour = 0
                            total_payable_taka = 0
                            total_payable_taka_attendance_bonus = 0
                            total_absent_penalty_amount=0
                            late_amount=0
                            total_advance_salary=0
                            total_loan=0
                            total_duduction=0
                            total_payable=0
                            for item in salary_sheets:
                                advance_salary=0
                                try:
                                    temp=advance_salary_models.AdvanceSalary.objects.get(employee__id=item.employee.id,month=month,year=year)
                                    advance_salary=temp.amount
                                except:
                                    pass
                                total_advance_salary+=advance_salary
                                loan=0
                                try:
                                    temp_loan=personal_loan_models.PersonalLoanInstallment.objects.get(employee__employee__id=item.employee.id,month=month,year=year)
                                    loan=temp_loan.amount
                                except:
                                    pass
                                total_loan+=loan
                                if item.late_count == True:  
                                    late_amount+=item.late_penalty_amount+item.before_penalty_amount
                                total_absent_penalty_amount+=(item.absent_penalty_amount+item.ml_amount)
                                if item.employee_type == 'running':
                                    print(item.employee_type)
                                if item.employee.over_time=='Eligible':
                                    ot_hour += int(item.over_time_hours)
                                    total_payable_taka_attendance_bonus += math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount))))+item.attendance_bonus_amount
                                    total_payable_taka +=  math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)
                                else:
                                    total_payable_taka_attendance_bonus += math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount))))+item.attendance_bonus_amount
                                    total_payable_taka +=  math.floor((item.gross_salary - (item.absent_penalty_amount+item.ml_amount)) - item.stamp + item.attendance_bonus_amount)
                            el_amount=0
                            for item in el :
                                el_amount += round(item.payable_amount)
                            manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                            # print('manpower',manpower)
                            dept_gross = dept_gross['gross_salary__sum'] if dept_gross['gross_salary__sum'] is not None else 0

                            attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0
                            night_bonus=night_bonus['night_bill__sum'] if night_bonus['night_bill__sum'] is not None else 0
                            tiffin_bill=tiffin_bill['tiffin_bill__sum'] if tiffin_bill['tiffin_bill__sum'] is not None else 0
                            tax=tax['tax__sum'] if tax['tax__sum'] is not None else 0
                            lunch =lunch['lunch_bill__sum'] if  lunch['lunch_bill__sum'] is not None else 0
                            stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0
                            
                            overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0


                            additional_salary=additional_salary_models.AdditionalSalary.objects.filter(month=month,year=year,branch = branch,)
                            grand_tax +=tax
                            grand_night+=night_bonus
                            grand_tiffin+=tiffin_bill
                            grand_gross += dept_gross
                            grand_ot_hour += ot_hour
                            grand_lunch +=lunch
                            grand_late_amount +=late_amount
                            grand_ot_taka += overtime_payable_taka
                            grand_stamp += int(stamp)
                            grand_attendance_bonus += attendance_bonus
                            grand_total_el +=el_amount
                            grand_total_advance_salary+=total_advance_salary
                            grand_total_loan+=total_loan
                            grand_total_absent_penalty_amount +=total_absent_penalty_amount
                            grand_payable_taka += total_payable_taka
                            grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus
                            total_deduction=total_advance_salary+total_loan+total_absent_penalty_amount+lunch+late_amount+tax
                            total_payable=dept_gross-total_deduction
                            grand_total_duduction+=total_deduction
                            grand_total_payable+=total_payable
                            row_context ={
                                'branch':branch,
                                'Department': work_palce,
                                'manpower':manpower,
                                'dept_gross':dept_gross,
                                'total_advance_salary':total_advance_salary,
                                'total_loan':total_loan,
                                'Attendance_Bonus': attendance_bonus,
                                'night_bonus':night_bonus,
                                'total_absent_penalty_amount':total_absent_penalty_amount,
                                'tiffin_bill':tiffin_bill,
                                'lunch':lunch,
                                'late_amount':late_amount,
                                'tax':tax,
                                "Overtime_Payable_Taka":overtime_payable_taka ,
                                'OT_Hour':ot_hour,
                                'stamp':stamp,
                                'el_amount':el_amount,
                                'total_deduction':total_advance_salary+total_loan+total_absent_penalty_amount+lunch+late_amount+tax,
                                'total_payable':total_payable,
                                "total_payable_taka":total_payable_taka + el_amount + night_bonus +  tiffin_bill -(tax+lunch),
                                "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                            }
                            item_list.append(row_context)
                            grand_manpower += manpower
                            manpower=0
                        grouped_data = process_data(item_list)

                    return render(request,'report_app/salary_summary_report/head_office_index.html',context={
                            # 'branch': branch_obj,
                            'month':datetime.datetime(1900, int(month), 1).strftime('%B'),
                            'year':year,
                            'sister_organization_obj':sister_organization_obj,
                            'grouped_data': dict(grouped_data),
                            'item_list':item_list,
                            'form':form,
                            'search_form':search_form,
                            'grand_gross' : grand_gross,
                            'grand_total_el':grand_total_el,
                            'grand_total_deduction': grand_total_duduction,
                            'grand_total_payable':grand_total_payable,
                            'grand_late_amount':grand_late_amount,
                            'grand_ot_hour' : grand_ot_hour,
                            'grand_ot_taka' : grand_ot_taka,
                            'grand_stamp' : grand_stamp,
                            'grand_tax':grand_tax,
                            'grand_total_advance_salary':grand_total_advance_salary,
                            'grand_total_loan':grand_total_loan,
                            'grand_attendance_bonus' : grand_attendance_bonus,
                            'grand_manpower' :grand_manpower,
                            'grand_night':grand_night,
                            'grand_tiffin':grand_tiffin,
                            'grand_lunch':grand_lunch,
                            'grand_payable_taka' :grand_payable_taka + grand_total_el + grand_night+ grand_tiffin - (grand_tax+ grand_lunch ),
                            'user_permission_list':user_permission_list,
                            'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                            'additional_salary':additional_salary,
                            'grand_total_absent_penalty_amount':grand_total_absent_penalty_amount,
                            'user_permission_list':user_permission_list
                        })
                else:
                    item_list = []
                    grand_gross = 0
                    grand_tax=0
                    grand_lunch=0
                    grand_ot_hour = 0
                    grand_ot_taka = 0
                    grand_stamp = 0
                    grand_attendance_bonus = 0
                    grand_total_absent_penalty_amount=0
                    grand_manpower = 0
                    grand_payable_taka = 0
                    grand_total_payable_taka_attendance_bonus=0
                    grand_total_el=0
                    grand_night=0
                    grand_tiffin=0
                    grand_late_amount=0
                    grand_total_advance_salary=0
                    grand_total_loan=0
                    grand_total_duduction=0
                    grand_total_payable=0
                    sister_organization_obj=sister_organization_models.SisterOrganizations.objects.get(id=sister_organization_id.id)
                    branch_list=branch_models.Branches.objects.filter(id=branch_id.id)
                    additional_salary=additional_salary_models.AdditionalSalary.objects.filter(month=month,year=year,branch = branch_id)
                    for branch in branch_list:
                        print('branch',branch)
                        line_list=working_place_models.WorkingPlace.objects.filter(branch=branch)
                        for work_palce in line_list:

                            row_context ={}
                    
                            if status == "all":
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Count('id'))
                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('gross_salary'))
                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('night_bill'))
                                tiffin_bill= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year)
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True)
                            elif status == "without_left":
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('gross_salary'))
                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('night_bill'))
                                tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left')
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True).exclude(employee__emplyment_status='left')
                            else:
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Count('id'))

                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('gross_salary'))

                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('night_bill'))
                                tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status)
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True,employee__emplyment_status=status)

                            ot_hour = 0
                            total_payable_taka = 0
                            total_payable_taka_attendance_bonus = 0
                            total_absent_penalty_amount=0
                            late_amount=0
                            total_advance_salary=0
                            total_loan=0
                            total_duduction=0
                            total_payable=0
                            for item in salary_sheets:
                                advance_salary=0
                                try:
                                    temp=advance_salary_models.AdvanceSalary.objects.get(employee__id=item.employee.id,month=month,year=year)
                                    advance_salary=temp.amount
                                except:
                                    pass
                                total_advance_salary+=advance_salary
                                loan=0
                                try:
                                    temp_loan=personal_loan_models.PersonalLoanInstallment.objects.get(employee__employee__id=item.employee.id,month=month,year=year)
                                    loan=temp_loan.amount
                                except:
                                    pass
                                total_loan+=loan
                                if item.late_count == True:  
                                    late_amount+=item.late_penalty_amount+item.before_penalty_amount
                                total_absent_penalty_amount+=(item.absent_penalty_amount+item.ml_amount)
                                if item.employee_type == 'running':
                                    print(item.employee_type)
                                if item.employee.over_time=='Eligible':
                                    ot_hour += int(item.over_time_hours)
                                    total_payable_taka_attendance_bonus += math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount))))+item.attendance_bonus_amount
                                    total_payable_taka +=  math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)
                                else:
                                    total_payable_taka_attendance_bonus += math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount))))+item.attendance_bonus_amount
                                    total_payable_taka +=  math.floor((item.gross_salary - (item.absent_penalty_amount+item.ml_amount)) - item.stamp + item.attendance_bonus_amount)
                            el_amount=0
                            for item in el :
                                el_amount += round(item.payable_amount)
                            manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                            # print('manpower',manpower)
                            dept_gross = dept_gross['gross_salary__sum'] if dept_gross['gross_salary__sum'] is not None else 0

                            attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0
                            night_bonus=night_bonus['night_bill__sum'] if night_bonus['night_bill__sum'] is not None else 0
                            tiffin_bill=tiffin_bill['tiffin_bill__sum'] if tiffin_bill['tiffin_bill__sum'] is not None else 0
                            tax=tax['tax__sum'] if tax['tax__sum'] is not None else 0
                            lunch =lunch['lunch_bill__sum'] if  lunch['lunch_bill__sum'] is not None else 0
                            stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0
                            
                            overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0



                            grand_tax +=tax
                            grand_night+=night_bonus
                            grand_tiffin+=tiffin_bill
                            grand_gross += dept_gross
                            grand_ot_hour += ot_hour
                            grand_lunch +=lunch
                            grand_late_amount +=late_amount
                            grand_ot_taka += overtime_payable_taka
                            grand_stamp += int(stamp)
                            grand_attendance_bonus += attendance_bonus
                            grand_total_el +=el_amount
                            grand_total_advance_salary+=total_advance_salary
                            grand_total_loan+=total_loan
                            grand_total_absent_penalty_amount +=total_absent_penalty_amount
                            grand_payable_taka += total_payable_taka
                            grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus
                            total_deduction=total_advance_salary+total_loan+total_absent_penalty_amount+lunch+late_amount+tax
                            total_payable=dept_gross-total_deduction
                            grand_total_duduction+=total_deduction
                            grand_total_payable+=total_payable
                            row_context ={
                                'branch':branch,
                                'Department': work_palce,
                                'manpower':manpower,
                                'dept_gross':dept_gross,
                                'total_advance_salary':total_advance_salary,
                                'total_loan':total_loan,
                                'Attendance_Bonus': attendance_bonus,
                                'night_bonus':night_bonus,
                                'total_absent_penalty_amount':total_absent_penalty_amount,
                                'tiffin_bill':tiffin_bill,
                                'lunch':lunch,
                                'late_amount':late_amount,
                                'tax':tax,
                                "Overtime_Payable_Taka":overtime_payable_taka ,
                                'OT_Hour':ot_hour,
                                'stamp':stamp,
                                'el_amount':el_amount,
                                'total_deduction':total_advance_salary+total_loan+total_absent_penalty_amount+lunch+late_amount+tax,
                                'total_payable':total_payable,
                                "total_payable_taka":total_payable_taka + el_amount + night_bonus +  tiffin_bill -(tax+lunch),
                                "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                            }
                            item_list.append(row_context)
                            grand_manpower += manpower
                            manpower=0
                        grouped_data = process_data(item_list)

                    return render(request,'report_app/salary_summary_report/head_office_index.html',context={
                            # 'branch': branch_obj,
                            'month':datetime.datetime(1900, int(month), 1).strftime('%B'),
                            'year':year,
                            'sister_organization_obj':sister_organization_obj,
                            'grouped_data': dict(grouped_data),
                            'item_list':item_list,
                            'form':form,
                            'search_form':search_form,
                            'grand_gross' : grand_gross,
                            'grand_total_el':grand_total_el,
                            'grand_total_deduction': grand_total_duduction,
                            'grand_total_payable':grand_total_payable,
                            'grand_late_amount':grand_late_amount,
                            'grand_ot_hour' : grand_ot_hour,
                            'grand_ot_taka' : grand_ot_taka,
                            'grand_stamp' : grand_stamp,
                            'grand_tax':grand_tax,
                            'grand_total_advance_salary':grand_total_advance_salary,
                            'grand_total_loan':grand_total_loan,
                            'grand_attendance_bonus' : grand_attendance_bonus,
                            'grand_manpower' :grand_manpower,
                            'grand_night':grand_night,
                            'grand_tiffin':grand_tiffin,
                            'grand_lunch':grand_lunch,
                            'grand_payable_taka' :grand_payable_taka + grand_total_el + grand_night+ grand_tiffin - (grand_tax+ grand_lunch ),
                            'user_permission_list':user_permission_list,
                            'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                            'additional_salary':additional_salary,
                            'grand_total_absent_penalty_amount':grand_total_absent_penalty_amount,
                            'user_permission_list':user_permission_list
                        })

            return HttpResponse("Form is not valid")
        return render(request,'report_app/salary_summary_report/head_office_index.html',context={
                        'branch': request.user.branch,
                        'search_form':search_form,
                        'form':form,
                        'user_permission_list':user_permission_list
                    })      
    elif request.user.user_type=='Sister_Organization_admin':
        user_permission_list = permission_function.has_permissions(request)
        search_form= global_forms.SisterAdminSearchSalarySummaryHeadOfficeForms()
        search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
        form =  salary_summary_forms.YearMonthWiseForm()
        if request.method=='POST':
            search_form= global_forms.SisterAdminSearchSalarySummaryHeadOfficeForms(request.POST)
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
            form =  salary_summary_forms.YearMonthWiseForm(request.POST)
            if search_form.is_valid() and form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = request.user.sister_organization
                branch_id = search_form.cleaned_data['branch']
                month = int(form.cleaned_data['month'])
                year = int(form.cleaned_data['year'])
                status = form.cleaned_data['status']
                if branch_id == None:
                    item_list = []
                    grand_gross = 0
                    grand_tax=0
                    grand_lunch=0
                    grand_ot_hour = 0
                    grand_ot_taka = 0
                    grand_stamp = 0
                    grand_attendance_bonus = 0
                    grand_total_absent_penalty_amount=0
                    grand_manpower = 0
                    grand_payable_taka = 0
                    grand_total_payable_taka_attendance_bonus=0
                    grand_total_el=0
                    grand_night=0
                    grand_tiffin=0
                    grand_late_amount=0
                    grand_total_advance_salary=0
                    grand_total_loan=0
                    grand_total_duduction=0
                    grand_total_payable=0
                    sister_organization_obj=sister_organization_models.SisterOrganizations.objects.get(id=sister_organization_id.id)
                    branch_list=branch_models.Branches.objects.filter(sister_organization_id=sister_organization_id)

                    for branch in branch_list:
                        print('branch',branch)
                        line_list=working_place_models.WorkingPlace.objects.filter(branch=branch)
                        for work_palce in line_list:

                            row_context ={}
                    
                            if status == "all":
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Count('id'))
                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('gross_salary'))
                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('night_bill'))
                                tiffin_bill= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year)
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True)
                            elif status == "without_left":
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('gross_salary'))
                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('night_bill'))
                                tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left')
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True).exclude(employee__emplyment_status='left')
                            else:
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Count('id'))

                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('gross_salary'))

                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('night_bill'))
                                tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status)
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True,employee__emplyment_status=status)

                            ot_hour = 0
                            total_payable_taka = 0
                            total_payable_taka_attendance_bonus = 0
                            total_absent_penalty_amount=0
                            late_amount=0
                            total_advance_salary=0
                            total_loan=0
                            total_duduction=0
                            total_payable=0
                            for item in salary_sheets:
                                advance_salary=0
                                try:
                                    temp=advance_salary_models.AdvanceSalary.objects.get(employee__id=item.employee.id,month=month,year=year)
                                    advance_salary=temp.amount
                                except:
                                    pass
                                total_advance_salary+=advance_salary
                                loan=0
                                try:
                                    temp_loan=personal_loan_models.PersonalLoanInstallment.objects.get(employee__employee__id=item.employee.id,month=month,year=year)
                                    loan=temp_loan.amount
                                except:
                                    pass
                                total_loan+=loan
                                if item.late_count == True:  
                                    late_amount+=item.late_penalty_amount+item.before_penalty_amount
                                total_absent_penalty_amount+=(item.absent_penalty_amount+item.ml_amount)
                                if item.employee_type == 'running':
                                    print(item.employee_type)
                                if item.employee.over_time=='Eligible':
                                    ot_hour += int(item.over_time_hours)
                                    total_payable_taka_attendance_bonus += math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount))))+item.attendance_bonus_amount
                                    total_payable_taka +=  math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)
                                else:
                                    total_payable_taka_attendance_bonus += math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount))))+item.attendance_bonus_amount
                                    total_payable_taka +=  math.floor((item.gross_salary - (item.absent_penalty_amount+item.ml_amount)) - item.stamp + item.attendance_bonus_amount)
                            el_amount=0
                            for item in el :
                                el_amount += round(item.payable_amount)
                            manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                            # print('manpower',manpower)
                            dept_gross = dept_gross['gross_salary__sum'] if dept_gross['gross_salary__sum'] is not None else 0

                            attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0
                            night_bonus=night_bonus['night_bill__sum'] if night_bonus['night_bill__sum'] is not None else 0
                            tiffin_bill=tiffin_bill['tiffin_bill__sum'] if tiffin_bill['tiffin_bill__sum'] is not None else 0
                            tax=tax['tax__sum'] if tax['tax__sum'] is not None else 0
                            lunch =lunch['lunch_bill__sum'] if  lunch['lunch_bill__sum'] is not None else 0
                            stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0
                            
                            overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0


                            additional_salary=additional_salary_models.AdditionalSalary.objects.filter(month=month,year=year,branch = branch,)
                            grand_tax +=tax
                            grand_night+=night_bonus
                            grand_tiffin+=tiffin_bill
                            grand_gross += dept_gross
                            grand_ot_hour += ot_hour
                            grand_lunch +=lunch
                            grand_late_amount +=late_amount
                            grand_ot_taka += overtime_payable_taka
                            grand_stamp += int(stamp)
                            grand_attendance_bonus += attendance_bonus
                            grand_total_el +=el_amount
                            grand_total_advance_salary+=total_advance_salary
                            grand_total_loan+=total_loan
                            grand_total_absent_penalty_amount +=total_absent_penalty_amount
                            grand_payable_taka += total_payable_taka
                            grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus
                            total_deduction=total_advance_salary+total_loan+total_absent_penalty_amount+lunch+late_amount+tax
                            total_payable=dept_gross-total_deduction
                            grand_total_duduction+=total_deduction
                            grand_total_payable+=total_payable
                            row_context ={
                                'branch':branch,
                                'Department': work_palce,
                                'manpower':manpower,
                                'dept_gross':dept_gross,
                                'total_advance_salary':total_advance_salary,
                                'total_loan':total_loan,
                                'Attendance_Bonus': attendance_bonus,
                                'night_bonus':night_bonus,
                                'total_absent_penalty_amount':total_absent_penalty_amount,
                                'tiffin_bill':tiffin_bill,
                                'lunch':lunch,
                                'late_amount':late_amount,
                                'tax':tax,
                                "Overtime_Payable_Taka":overtime_payable_taka ,
                                'OT_Hour':ot_hour,
                                'stamp':stamp,
                                'el_amount':el_amount,
                                'total_deduction':total_advance_salary+total_loan+total_absent_penalty_amount+lunch+late_amount+tax,
                                'total_payable':total_payable,
                                "total_payable_taka":total_payable_taka + el_amount + night_bonus +  tiffin_bill -(tax+lunch),
                                "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                            }
                            item_list.append(row_context)
                            grand_manpower += manpower
                            manpower=0
                        grouped_data = process_data(item_list)

                    return render(request,'report_app/salary_summary_report/head_office_index.html',context={
                            # 'branch': branch_obj,
                            'month':datetime.datetime(1900, int(month), 1).strftime('%B'),
                            'year':year,
                            'sister_organization_obj':sister_organization_obj,
                            'grouped_data': dict(grouped_data),
                            'item_list':item_list,
                            'form':form,
                            'search_form':search_form,
                            'grand_gross' : grand_gross,
                            'grand_total_el':grand_total_el,
                            'grand_total_deduction': grand_total_duduction,
                            'grand_total_payable':grand_total_payable,
                            'grand_late_amount':grand_late_amount,
                            'grand_ot_hour' : grand_ot_hour,
                            'grand_ot_taka' : grand_ot_taka,
                            'grand_stamp' : grand_stamp,
                            'grand_tax':grand_tax,
                            'grand_total_advance_salary':grand_total_advance_salary,
                            'grand_total_loan':grand_total_loan,
                            'grand_attendance_bonus' : grand_attendance_bonus,
                            'grand_manpower' :grand_manpower,
                            'grand_night':grand_night,
                            'grand_tiffin':grand_tiffin,
                            'grand_lunch':grand_lunch,
                            'grand_payable_taka' :grand_payable_taka + grand_total_el + grand_night+ grand_tiffin - (grand_tax+ grand_lunch ),
                            'user_permission_list':user_permission_list,
                            'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                            'additional_salary':additional_salary,
                            'grand_total_absent_penalty_amount':grand_total_absent_penalty_amount,
                            'user_permission_list':user_permission_list
                        })
                else:
                    item_list = []
                    grand_gross = 0
                    grand_tax=0
                    grand_lunch=0
                    grand_ot_hour = 0
                    grand_ot_taka = 0
                    grand_stamp = 0
                    grand_attendance_bonus = 0
                    grand_total_absent_penalty_amount=0
                    grand_manpower = 0
                    grand_payable_taka = 0
                    grand_total_payable_taka_attendance_bonus=0
                    grand_total_el=0
                    grand_night=0
                    grand_tiffin=0
                    grand_late_amount=0
                    grand_total_advance_salary=0
                    grand_total_loan=0
                    grand_total_duduction=0
                    grand_total_payable=0
                    sister_organization_obj=sister_organization_models.SisterOrganizations.objects.get(id=sister_organization_id.id)
                    branch_list=branch_models.Branches.objects.filter(id=branch_id.id)
                    additional_salary=additional_salary_models.AdditionalSalary.objects.filter(month=month,year=year,branch = branch_id)
                    for branch in branch_list:
                        print('branch',branch)
                        line_list=working_place_models.WorkingPlace.objects.filter(branch=branch)
                        for work_palce in line_list:

                            row_context ={}
                    
                            if status == "all":
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Count('id'))
                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('gross_salary'))
                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('night_bill'))
                                tiffin_bill= payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year)
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True)
                            elif status == "without_left":
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Count('id'))
                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('gross_salary'))
                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('night_bill'))
                                tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, employee__over_time='Eligible', month=month, year=year).exclude(employee_type='left').aggregate(Sum('over_time_payable_taka'))
                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left').aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year).exclude(employee_type='left')
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True).exclude(employee__emplyment_status='left')
                            else:
                                manpower = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Count('id'))

                                dept_gross = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('gross_salary'))

                                attendance_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                                night_bonus = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('night_bill'))
                                tiffin_bill = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('tiffin_bill'))
                                tax= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('tax'))
                                lunch= payroll_models.SalarySheets.objects.filter(branch=branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('lunch_bill'))
                                overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))

                                stamp =  payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status).aggregate(Sum('stamp'))
                                salary_sheets = payroll_models.SalarySheets.objects.filter(branch = branch,working_place=work_palce, month=month,year=year,employee_type=status)
                                el=el_payment_models.ELPayment.objects.filter(branch = branch,employee__working_place=work_palce, month=month,year=year,salary_mode=True,employee__emplyment_status=status)

                            ot_hour = 0
                            total_payable_taka = 0
                            total_payable_taka_attendance_bonus = 0
                            total_absent_penalty_amount=0
                            late_amount=0
                            total_advance_salary=0
                            total_loan=0
                            total_duduction=0
                            total_payable=0
                            for item in salary_sheets:
                                advance_salary=0
                                try:
                                    temp=advance_salary_models.AdvanceSalary.objects.get(employee__id=item.employee.id,month=month,year=year)
                                    advance_salary=temp.amount
                                except:
                                    pass
                                total_advance_salary+=advance_salary
                                loan=0
                                try:
                                    temp_loan=personal_loan_models.PersonalLoanInstallment.objects.get(employee__employee__id=item.employee.id,month=month,year=year)
                                    loan=temp_loan.amount
                                except:
                                    pass
                                total_loan+=loan
                                if item.late_count == True:  
                                    late_amount+=item.late_penalty_amount+item.before_penalty_amount
                                total_absent_penalty_amount+=(item.absent_penalty_amount+item.ml_amount)
                                if item.employee_type == 'running':
                                    print(item.employee_type)
                                if item.employee.over_time=='Eligible':
                                    ot_hour += int(item.over_time_hours)
                                    total_payable_taka_attendance_bonus += math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount))))+item.attendance_bonus_amount
                                    total_payable_taka +=  math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount)) + item.over_time_payable_taka) - item.stamp + item.attendance_bonus_amount)
                                else:
                                    total_payable_taka_attendance_bonus += math.floor(((item.gross_salary - (item.absent_penalty_amount+item.ml_amount))))+item.attendance_bonus_amount
                                    total_payable_taka +=  math.floor((item.gross_salary - (item.absent_penalty_amount+item.ml_amount)) - item.stamp + item.attendance_bonus_amount)
                            el_amount=0
                            for item in el :
                                el_amount += round(item.payable_amount)
                            manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 
                            # print('manpower',manpower)
                            dept_gross = dept_gross['gross_salary__sum'] if dept_gross['gross_salary__sum'] is not None else 0

                            attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0
                            night_bonus=night_bonus['night_bill__sum'] if night_bonus['night_bill__sum'] is not None else 0
                            tiffin_bill=tiffin_bill['tiffin_bill__sum'] if tiffin_bill['tiffin_bill__sum'] is not None else 0
                            tax=tax['tax__sum'] if tax['tax__sum'] is not None else 0
                            lunch =lunch['lunch_bill__sum'] if  lunch['lunch_bill__sum'] is not None else 0
                            stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0
                            
                            overtime_payable_taka=overtime_payable_taka['over_time_payable_taka__sum'] if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0
                            grand_tax +=tax
                            grand_night+=night_bonus
                            grand_tiffin+=tiffin_bill
                            grand_gross += dept_gross
                            grand_ot_hour += ot_hour
                            grand_lunch +=lunch
                            grand_late_amount +=late_amount
                            grand_ot_taka += overtime_payable_taka
                            grand_stamp += int(stamp)
                            grand_attendance_bonus += attendance_bonus
                            grand_total_el +=el_amount
                            grand_total_advance_salary+=total_advance_salary
                            grand_total_loan+=total_loan
                            grand_total_absent_penalty_amount +=total_absent_penalty_amount
                            grand_payable_taka += total_payable_taka
                            grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus
                            total_deduction=total_advance_salary+total_loan+total_absent_penalty_amount+lunch+late_amount+tax
                            total_payable=dept_gross-total_deduction
                            grand_total_duduction+=total_deduction
                            grand_total_payable+=total_payable
                            row_context ={
                                'branch':branch,
                                'Department': work_palce,
                                'manpower':manpower,
                                'dept_gross':dept_gross,
                                'total_advance_salary':total_advance_salary,
                                'total_loan':total_loan,
                                'Attendance_Bonus': attendance_bonus,
                                'night_bonus':night_bonus,
                                'total_absent_penalty_amount':total_absent_penalty_amount,
                                'tiffin_bill':tiffin_bill,
                                'lunch':lunch,
                                'late_amount':late_amount,
                                'tax':tax,
                                "Overtime_Payable_Taka":overtime_payable_taka ,
                                'OT_Hour':ot_hour,
                                'stamp':stamp,
                                'el_amount':el_amount,
                                'total_deduction':total_advance_salary+total_loan+total_absent_penalty_amount+lunch+late_amount+tax,
                                'total_payable':total_payable,
                                "total_payable_taka":total_payable_taka + el_amount + night_bonus +  tiffin_bill -(tax+lunch),
                                "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                            }
                            item_list.append(row_context)
                            grand_manpower += manpower
                            manpower=0
                        grouped_data = process_data(item_list)

                    return render(request,'report_app/salary_summary_report/head_office_index.html',context={
                            # 'branch': branch_obj,
                            'month':datetime.datetime(1900, int(month), 1).strftime('%B'),
                            'year':year,
                            'sister_organization_obj':sister_organization_obj,
                            'grouped_data': dict(grouped_data),
                            'item_list':item_list,
                            'form':form,
                            'search_form':search_form,
                            'grand_gross' : grand_gross,
                            'grand_total_el':grand_total_el,
                            'grand_total_deduction': grand_total_duduction,
                            'grand_total_payable':grand_total_payable,
                            'grand_late_amount':grand_late_amount,
                            'grand_ot_hour' : grand_ot_hour,
                            'grand_ot_taka' : grand_ot_taka,
                            'grand_stamp' : grand_stamp,
                            'grand_tax':grand_tax,
                            'grand_total_advance_salary':grand_total_advance_salary,
                            'grand_total_loan':grand_total_loan,
                            'grand_attendance_bonus' : grand_attendance_bonus,
                            'grand_manpower' :grand_manpower,
                            'grand_night':grand_night,
                            'grand_tiffin':grand_tiffin,
                            'grand_lunch':grand_lunch,
                            'grand_payable_taka' :grand_payable_taka + grand_total_el + grand_night+ grand_tiffin - (grand_tax+ grand_lunch ),
                            'user_permission_list':user_permission_list,
                            'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus,
                            'additional_salary':additional_salary,
                            'grand_total_absent_penalty_amount':grand_total_absent_penalty_amount,
                            'user_permission_list':user_permission_list
                        })

            return HttpResponse("Form is not valid")
        return render(request,'report_app/salary_summary_report/head_office_index.html',context={
                        'branch': request.user.branch,
                        'search_form':search_form,
                        'form':form,
                        'user_permission_list':user_permission_list
                    }) 
    return HttpResponse("Only Branch admin and Mother Admin is at live")


def process_data(item_list):
    grouped_data = defaultdict(list)
    for item in item_list:
        branch = item['branch']
        grouped_data[branch].append(item)

    # Calculate subtotals
    for branch, items in grouped_data.items():
        subtotal = {
            'branch': branch,
            'Department': 'Sub Total',
            'manpower': sum(item['manpower'] for item in items),
            'dept_gross': sum(item['dept_gross'] for item in items),
            'tax': sum(item['tax'] for item in items),
            'lunch': sum(item['lunch'] for item in items),
            'total_absent_penalty_amount': sum(item['total_absent_penalty_amount'] for item in items),
            'late_amount': sum(item['late_amount'] for item in items),
            'total_advance_salary': sum(item['total_advance_salary'] for item in items),
            'total_loan': sum(item['total_loan'] for item in items),
            'total_deduction': sum(item['total_deduction'] for item in items),
            'total_payable': sum(item['total_payable'] for item in items),       
        }
        grouped_data[branch].append(subtotal)

    return grouped_data
