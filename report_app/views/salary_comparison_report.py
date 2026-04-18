from django.shortcuts import render
from ..forms import salary_comparison_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models, production_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from attendance_app.models import attendance_log_models
from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from permission_app.views import permission_function
from payroll_app.models import payroll_models,el_payment_models,advance_salary_models,personal_loan_models,additional_salary_models
from django.db.models.functions import Coalesce
from django.db.models import F
from datetime import datetime, timedelta
from django.db.models import Count, Sum

def get_previous_two_months(month, year):
    current_date = datetime(year, month, 1)
    previous_month_1 = current_date - timedelta(days=current_date.day)
    previous_month_2 = previous_month_1 - timedelta(days=previous_month_1.day)
    return [previous_month_2, previous_month_1, current_date]

@login_required
def salary_comparison_report_view(request):
    form= salary_comparison_report_forms.SalaryComparisonForm()
    
    if request.method=='POST':
        form = salary_comparison_report_forms.SalaryComparisonForm(request.POST)
        if form.is_valid():
            month = (form.cleaned_data['month'])
            year = (form.cleaned_data['year'])
            branches = form.cleaned_data['branch']
            employment_status = form.cleaned_data['employment_status']
            disbursement_status = form.cleaned_data['disbursement_status']
            color_list = ['#ccc0d9','#95b3d7','#c2d696','#d99594','#fbd4b4']

            month_list = get_previous_two_months(int(month),int(year))
            information_list = []
            for branch in branches:
                temp = []
                for item in month_list:
                    month = item.month
                    year = item.year
                    if not disbursement_status:
                        
                        if employment_status == "all":
                            salary_sheets=payroll_models.SalarySheets.objects.filter(branch=branch,month=month,year=year).order_by('employee__employee_code')
                        elif employment_status == "without_left":
                            salary_sheets=payroll_models.SalarySheets.objects.filter(branch=branch,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                        else:
                            salary_sheets=payroll_models.SalarySheets.objects.filter(branch=branch,month=month,year=year,employee_type=employment_status).order_by('employee__employee_code')

                    else:
                        
                        if employment_status == "all":
                            
                            salary_sheets=payroll_models.SalarySheets.objects.filter(branch=branch,month=month,year=year,disbursement_status=disbursement_status).order_by('employee__employee_code')
                        elif employment_status == "without_left":
                            salary_sheets=payroll_models.SalarySheets.objects.filter(branch=branch,month=month,year=year,disbursement_status=disbursement_status).exclude(employee_type='left').order_by('employee__employee_code')
                        else:
                            salary_sheets=payroll_models.SalarySheets.objects.filter(branch=branch,month=month,year=year,employee_type=employment_status,disbursement_status=disbursement_status).order_by('employee__employee_code')
                    
                    el_amount = el_payment_models.ELPayment.objects.filter(month=month,year=year,salary_mode=True,branch=branch).aggregate(Sum('payable_amount'))['payable_amount__sum']  or 0


                    gross= salary_sheets.aggregate(Sum('gross_salary'))['gross_salary__sum'] or 0
                    OT_tk= salary_sheets.aggregate(Sum('over_time_payable_taka'))['over_time_payable_taka__sum']  or 0 
                    att_bonus=salary_sheets.aggregate(Sum('attendance_bonus_amount'))['attendance_bonus_amount__sum']  or 0
                    if len(salary_sheets) != 0:
                        el= el_amount
                    else:
                        el=0

                    print("EL",el_amount,"MONTH",month,"YEAR",year)
                    night=salary_sheets.aggregate(Sum('night_bill'))['night_bill__sum']  or 0
                    tiffin = salary_sheets.aggregate(Sum('tiffin_bill'))['tiffin_bill__sum']  or 0
                    additional_amount= additional_salary_models.AdditionalSalary.objects.filter(branch = branch, month=month,year=year).aggregate(Sum('amount'))
                    additional_amount=additional_amount['amount__sum'] if additional_amount['amount__sum'] is not None else 0
                    total_earnings = gross+OT_tk+att_bonus+el+night+tiffin+additional_amount

                     #deductions
                    absent = salary_sheets.aggregate(Sum('absent_penalty_amount'))['absent_penalty_amount__sum'] or 0
                    late = salary_sheets.filter(late_count=True).aggregate(Sum('late_penalty_amount'))['late_penalty_amount__sum'] or 0
                    berfore_late = salary_sheets.filter(late_count=True).aggregate(Sum('before_penalty_amount'))['before_penalty_amount__sum'] or 0
                    tax = salary_sheets.aggregate(Sum('tax'))['tax__sum'] or 0
                    ml_deductions = salary_sheets.aggregate(Sum('ml_amount'))['ml_amount__sum'] or 0
                    # stamp = salary_sheets.aggregate(Sum('tax'))['stamp'],

                  
                    advance_salary_object=advance_salary_models.AdvanceSalary.objects.filter(branch=branch,month=month,year=year)
                    advance_salary = advance_salary_object.aggregate(Sum('amount'))['amount__sum'] or 0
                                   

                    loan_object=personal_loan_models.PersonalLoanInstallment.objects.filter(employee__branch=branch,month=month,year=year)
                    personal_loan = loan_object.aggregate(Sum('amount'))['amount__sum'] or 0
                    
                   

                    total_deductions = absent+late+tax+ml_deductions+advance_salary+personal_loan+berfore_late
                    
                    #production report
                    salary_sheets=salary_sheets.exclude(employee__over_time='Ineligible')
                    ot_hour = salary_sheets.aggregate(Sum('over_time_hours'))['over_time_hours__sum'] or 0
                    try:
                        production_report = production_models.MonthlySewingProductions.objects.get(branch=branch, month=month, year=year)
                        targetted_production = production_report.targeted_qty
                        sewing_qty = production_report.production_qty
                        remaining = production_report.remaining_qty
                    except:
                        targetted_production = 0
                        sewing_qty = 0
                        remaining = 0
                    
                    if remaining > 0:
                        production_highlight = 'red'
                    elif remaining ==0:
                        production_highlight = 'warning'

                    else:
                        production_highlight= 'green'

                    
                    temp.append({
                        'branch':branch,
                        'man_power':len(salary_sheets),
                        'gross':gross,
                        'OT_tk':OT_tk,
                        'att_bonus':att_bonus,
                        'el':el,
                        'night':night,
                        'tiffin':tiffin,
                        'additional_amount':additional_amount,
                        'total_earnings':total_earnings,
                        'absent':absent,
                        'late':late+berfore_late,
                        'tax':tax,
                        'total_deductions':total_deductions,
                        'total_payable':total_earnings-total_deductions,
                        'ot_hour':ot_hour,
                        'targetted_production':targetted_production,
                        'sewing_qty':sewing_qty,
                        'remaining':remaining,
                        'production_highlight':production_highlight
                    })
                #comparative_analysis:
                prev_month = temp[-2]
                temp.append(
                    {
                    'gross':-prev_month['gross']+gross,
                    'man_power': -prev_month['man_power']+len(salary_sheets),
                    'OT_tk':-prev_month['OT_tk']+OT_tk,
                    'att_bonus':-prev_month['att_bonus']+att_bonus,
                    'el':-prev_month['el']+el,
                    'night':-prev_month['night']+night,
                    'tiffin':-prev_month['tiffin']+tiffin,
                    'total_earnings':-prev_month['total_earnings']+total_earnings,
                    'absent':-prev_month['absent'],
                    'late':-prev_month['late']+late+berfore_late,
                    'tax':-prev_month['tax']+tax,
                    'total_deductions':-prev_month['total_deductions']+total_deductions,
                    'total_payable':-prev_month['total_payable']+(total_earnings-total_deductions),
                    'ot_hour':-prev_month['ot_hour']+ot_hour,
                    'targetted_production':-prev_month['targetted_production']+targetted_production,
                    'sewing_qty':-prev_month['sewing_qty']+sewing_qty,
                    'remaining':-prev_month['remaining']+remaining,
                    

                    }
                )
                  
                information_list.append(temp)
            
            # Grand Total Calculation
            grand_total_list = []
            for item in month_list:
               
                month = item.month
                year = item.year

                if  not disbursement_status:

                        if employment_status == "all":
                            grand_salary_sheet=payroll_models.SalarySheets.objects.filter(branch__in=branches,month=month,year=year).order_by('employee__employee_code')
                        elif employment_status == "without_left":
                            grand_salary_sheet=payroll_models.SalarySheets.objects.filter(branch__in=branches,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                        else:
                            grand_salary_sheet=payroll_models.SalarySheets.objects.filter(branch__in=branches,month=month,year=year,employee_type=employment_status).order_by('employee__employee_code')

                else:
                        
                        if employment_status == "all":
                            grand_salary_sheet=payroll_models.SalarySheets.objects.filter(branch__in=branches,month=month,year=year,disbursement_status=disbursement_status).order_by('employee__employee_code')
                        elif employment_status == "without_left":
                           grand_salary_sheet=payroll_models.SalarySheets.objects.filter(branch__in=branches,month=month,year=year,disbursement_status=disbursement_status).exclude(employee_type='left').order_by('employee__employee_code')
                        else:
                            grand_salary_sheet=payroll_models.SalarySheets.objects.filter(branch__in=branches,month=month,year=year,employee_type=employment_status,disbursement_status=disbursement_status).order_by('employee__employee_code')
                    
                el_amount = el_payment_models.ELPayment.objects.filter(month=month,year=year,salary_mode=True,branch__in=branches).aggregate(Sum('payable_amount'))['payable_amount__sum']  or 0
                grand_gross= grand_salary_sheet.aggregate(Sum('gross_salary'))['gross_salary__sum'] or 0
                grand_OT_tk= grand_salary_sheet.aggregate(Sum('over_time_payable_taka'))['over_time_payable_taka__sum']  or 0 
                grand_att_bonus=grand_salary_sheet.aggregate(Sum('attendance_bonus_amount'))['attendance_bonus_amount__sum']  or 0
                if len(grand_salary_sheet) !=0:
                    grand_el= el_amount
                else:
                    grand_el= 0
                grand_night=grand_salary_sheet.aggregate(Sum('night_bill'))['night_bill__sum']  or 0
                grand_tiffin = grand_salary_sheet.aggregate(Sum('tiffin_bill'))['tiffin_bill__sum']  or 0
                additional_amount= additional_salary_models.AdditionalSalary.objects.filter(branch__in=branches, month=month,year=year).aggregate(Sum('amount'))
                additional_amount=additional_amount['amount__sum'] if additional_amount['amount__sum'] is not None else 0
                print('additional_amount',additional_amount)

                grand_total_earnings = grand_gross+grand_OT_tk+grand_att_bonus+grand_el+grand_night+grand_tiffin+additional_amount
         
                    #deductions
                grand_absent = grand_salary_sheet.aggregate(Sum('absent_penalty_amount'))['absent_penalty_amount__sum'] or 0
                grand_late = grand_salary_sheet.filter(late_count=True).aggregate(Sum('late_penalty_amount'))['late_penalty_amount__sum'] or 0
                grand_berfore_late = grand_salary_sheet.filter(late_count=True).aggregate(Sum('before_penalty_amount'))['before_penalty_amount__sum'] or 0
                grand_tax = grand_salary_sheet.aggregate(Sum('tax'))['tax__sum'] or 0
                grand_ml_deductions = grand_salary_sheet.aggregate(Sum('ml_amount'))['ml_amount__sum'] or 0
                # stamp = salary_sheets.aggregate(Sum('tax'))['stamp'],


                grand_advance_salary_object=advance_salary_models.AdvanceSalary.objects.filter(branch__in=branches,month=month,year=year)
                grand_advance_salary = grand_advance_salary_object.aggregate(Sum('amount'))['amount__sum'] or 0
                                   

                grand_loan_object=personal_loan_models.PersonalLoanInstallment.objects.filter(employee__branch__in=branches,month=month,year=year)
                grand_personal_loan = grand_loan_object.aggregate(Sum('amount'))['amount__sum'] or 0





                
                grand_total_deductions = grand_absent+grand_late+grand_tax+grand_ml_deductions+grand_personal_loan+grand_advance_salary+grand_berfore_late

                 #production report
                grand_salary_sheet=grand_salary_sheet.exclude(employee__over_time='Ineligible')
                 
                grand_ot_hour = grand_salary_sheet.aggregate(Sum('over_time_hours'))['over_time_hours__sum'] or 0

                # try:
                grand_production_report = production_models.MonthlySewingProductions.objects.filter(branch__in=branches, month=month, year=year)
                grand_targetted_production = grand_production_report.aggregate(Sum('targeted_qty'))['targeted_qty__sum'] or 0
                grand_sewing_qty = grand_production_report.aggregate(Sum('production_qty'))['production_qty__sum'] or 0
                # grand_remaining = grand_production_report.aggregate(Sum('remaining_qty'))['remaining_qty__sum']

                annotated_queryset = grand_production_report.annotate(remaining_qty=F('targeted_qty') - F('production_qty'))
               
                #     Aggregate on the annotated field
                grand_remaining = annotated_queryset.aggregate(total_remaining_qty=Sum('remaining_qty'))['total_remaining_qty'] or 0
                
            # except:
                # grand_targetted_production = 0
                # grand_sewing_qty = 0
                # grand_remaining = 0
                
                if grand_remaining > 0:
                    grand_production_highlight = 'red'
                elif grand_remaining ==0:

                    grand_production_highlight = 'warning'

                else:
                    grand_production_highlight= 'green'

                
                grand_total_list.append({
                    
                    'grand_man_power':len(grand_salary_sheet),
                    'grand_gross':grand_gross,
                    'grand_OT_tk':grand_OT_tk,
                    'grand_att_bonus':grand_att_bonus,
                    'grand_el':grand_el,
                    'grand_night':grand_night,
                    'grand_tiffin':grand_tiffin,
                    'grand_total_earnings':grand_total_earnings,
                    'grand_absent':grand_absent,
                    'grand_late':grand_late+grand_berfore_late,
                    'grand_tax':grand_tax,
                    'grand_total_deductions':grand_total_deductions,
                    'grand_total_payable':grand_total_earnings-grand_total_deductions,
                    'grand_ot_hour':grand_ot_hour,
                    'grand_targetted_production':grand_targetted_production,
                    'grand_sewing_qty':grand_sewing_qty,
                    'grand_remaining':grand_remaining,
                    'grand_production_highlight':grand_production_highlight
                })

            prev_month = grand_total_list[-2]
            grand_total_list.append(
                {
                'grand_gross':-prev_month['grand_gross']+grand_gross,
                'grand_man_power': -prev_month['grand_man_power']+len(grand_salary_sheet),
                'grand_OT_tk':-prev_month['grand_OT_tk']+grand_OT_tk,
                'grand_att_bonus':-prev_month['grand_att_bonus']+grand_att_bonus,
                'grand_el':-prev_month['grand_el']+grand_el,
                'grand_night':-prev_month['grand_night']+grand_night,
                'grand_tiffin':-prev_month['grand_tiffin']+grand_tiffin,
                'grand_total_earnings':-prev_month['grand_total_earnings']+grand_total_earnings,
                'grand_absent':-prev_month['grand_absent'],
                'grand_late':-prev_month['grand_late']+grand_late+grand_berfore_late,
                'grand_tax':-prev_month['grand_tax']+grand_tax,
                'grand_total_deductions':-prev_month['grand_total_deductions']+grand_total_deductions,
                'grand_total_payable':-prev_month['grand_total_payable']+(grand_total_earnings-grand_total_deductions),
                'grand_ot_hour':-prev_month['grand_ot_hour']+grand_ot_hour,
                'grand_targetted_production':-prev_month['grand_targetted_production']+grand_targetted_production,
                'grand_sewing_qty':-prev_month['grand_sewing_qty']+grand_sewing_qty,
                'grand_remaining':-prev_month['grand_remaining']+grand_remaining,
                

                }
            )
            


                    
            context={
                'form':form,
                'branches':branches,
                'information_list':information_list,
                'month_list':month_list,
                'color_list':color_list,
                'grand_total_list':grand_total_list
            }
            return render(request,'report_app/salary_comparison_report/index.html',context)
                    
                    

    
    context={
        'form': form,
        
    }
    return render(request,'report_app/salary_comparison_report/index.html',context)
