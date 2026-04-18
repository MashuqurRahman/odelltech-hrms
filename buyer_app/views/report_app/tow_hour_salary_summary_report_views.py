import datetime
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from payroll_app.models import payroll_models,el_payment_models
from mother_organization_app.models import branch_models, sister_organization_models
from hr_app.models import employee_models, movement_models, department_models
from buyer_app.views.report_app import global_function
from permission_app.views import permission_function
import math
from django.http import HttpResponse
from django.db.models import Avg, Count, Min, Sum
from report_app.forms import salary_summary_forms
def tow_hour_salary_summary_report(request):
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
                grand_total_el=0
                grand_total_payable_taka_attendance_bonus=0
                department_list = department_models.Departments.objects.filter(branch = request.user.branch)
                for department in department_list:
                    row_context ={}
                    if status == "all":
                        manpower = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).aggregate(Count('id'))
                        dept_gross = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).aggregate(Sum('employee__gross_salary'))
                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).aggregate(Sum('attendance_bonus_amount'))
                        
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, employee__over_time='Eligible', month=month, year=year).aggregate(Sum('over_time_payable_taka'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year)
                        el=el_payment_models.ELPayment.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,salary_mode=True)
                        late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,late_count=True).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,late_count=True).aggregate(Sum('before_penalty_amount'))
                    else:
                        manpower = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,employee_type=status).aggregate(Count('id'))

                        dept_gross = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,employee_type__icontains=status).aggregate(Sum('employee__gross_salary'))

                        attendance_bonus = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,employee_type=status).aggregate(Sum('attendance_bonus_amount'))
                        
                        overtime_payable_taka = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month, year=year,employee_type=status,employee__over_time='Eligible').aggregate(Sum('over_time_payable_taka'))
                        late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status,late_count=True).aggregate(Sum('late_penalty_amount'))
                        before_late_amount= payroll_models.SalarySheets.objects.filter(branch=request.user.branch,department=department, month=month,year=year,employee_type=status,late_count=True).aggregate(Sum('before_penalty_amount'))
                        stamp =  payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,employee_type__icontains=status).aggregate(Sum('stamp'))
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,employee_type=status)
                        el=el_payment_models.ELPayment.objects.filter(branch=request.user.branch,employee__department=department, month=month,year=year,salary_mode=True,employee__emplyment_status=status)
                    ot_hour = 0
                    total_payable_taka = 0
                    total_payable_taka_attendance_bonus = 0
                    dept_ot_taka=0
                    el_amount=0
                    for item in salary_sheets:
                        employee_late_amount=0
                        if item.late_count==True:
                            employee_late_amount=item.late_penalty_amount+item.before_penalty_amount
                        if item.employee.over_time=='Eligible':
                            tow_hour=global_function.tow_hour_single_employee_attendance_parameters(item.employee,month,year)
                            tow_hour_ot=tow_hour['total_OT']
                            tow_hour_ot_taka=tow_hour_ot*item.over_time_rate
                            ot_hour += tow_hour_ot
                            dept_ot_taka+=math.floor(tow_hour_ot_taka)
                        else:
                           tow_hour_ot_taka=0 

                        total_payable_taka_attendance_bonus += math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount))) - item.stamp + item.attendance_bonus_amount)
                        total_payable_taka +=  math.floor(((item.gross_salary+item.arrear_amount - (item.absent_penalty_amount+item.ml_amount)) + tow_hour_ot_taka) - item.stamp + item.attendance_bonus_amount)

                        try:
                            el_obj=el_payment_models.ELPayment.objects.get(employee__id=item.employee.id,month=month,year=year,branch=request.user.branch)
                            el_amount += round(el_obj.payable_amount)
                        except:
                            pass


                    manpower = manpower['id__count'] if manpower['id__count'] is not None else 0 

                    dept_gross = dept_gross['employee__gross_salary__sum'] if dept_gross['employee__gross_salary__sum'] is not None else 0

                    attendance_bonus = attendance_bonus['attendance_bonus_amount__sum'] if attendance_bonus['attendance_bonus_amount__sum'] is not None else 0

                    stamp = stamp['stamp__sum'] if stamp['stamp__sum'] is not None else 0

                    overtime_payable_taka=round(dept_ot_taka) if  overtime_payable_taka['over_time_payable_taka__sum'] is not None else 0

                   
                    grand_gross += dept_gross
                    grand_ot_hour += ot_hour
                    grand_ot_taka += overtime_payable_taka
                    grand_stamp += int(stamp)
                    grand_attendance_bonus += attendance_bonus
                    grand_manpower += manpower
                    grand_total_el +=el_amount
                    print('grand_total_el',grand_total_el)
                    grand_payable_taka += total_payable_taka
                    grand_total_payable_taka_attendance_bonus += total_payable_taka_attendance_bonus

                    row_context ={
                        'Department': department,
                        'manpower':manpower,
                        'dept_gross':dept_gross,
                        'Attendance_Bonus': attendance_bonus,
                        "Overtime_Payable_Taka":overtime_payable_taka ,
                        'OT_Hour':ot_hour,
                        'el_amount':el_amount,
                        'stamp':stamp,
                        "total_payable_taka":total_payable_taka + el_amount,
                        "total_payable_taka_attendance_bonus":total_payable_taka_attendance_bonus

                    }
                    item_list.append(row_context)


                return render(request,'buyer_app/report_app/salary_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'item_list':item_list,
                        'year_month_wise_form':year_month_form,
                        'grand_gross' : grand_gross,
                        'grand_ot_hour' : grand_ot_hour,
                        'grand_ot_taka' : grand_ot_taka,
                        'grand_total_el':grand_total_el,
                        'grand_stamp' : grand_stamp,
                        'grand_attendance_bonus' : grand_attendance_bonus,
                        'grand_manpower' :grand_manpower,
                        'grand_payable_taka' :grand_payable_taka + grand_total_el,
                        'grand_total_payable_taka_attendance_bonus':grand_total_payable_taka_attendance_bonus
                    })
            return HttpResponse("Form is not valid")
        return render(request,'buyer_app/report_app/salary_summary_report/index.html',context={
                        'branch': request.user.branch,
                        'year_month_wise_form':year_month_form
                    })
        
    return HttpResponse("Only Branch admin is at live")
    