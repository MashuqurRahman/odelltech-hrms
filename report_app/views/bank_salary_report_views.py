import pandas 
from django.shortcuts import render
from ..forms import attedance_general_report_forms, global_forms,eid_bonus_report_forms,intime_outtime_missing_report_forms,absent_report_forms,bank_salary_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models
from attendance_app.models import attendance_log_models
from . import global_function
from hr_app.models import holiday_setup_models, leave_models, department_models
from payroll_app.models import payroll_models,lunch_bill_models,el_payment_models,additional_salary_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.urls import reverse

from permission_app.views import permission_function
from django.db.models import Count, Sum
from django.contrib import messages
from django.http import HttpResponseRedirect
import math
from django.shortcuts import redirect

@login_required
def bank_salary_report(request, disbursement_view=False):

    
    user_permission_list = permission_function.has_permissions(request)
    if 'bank_salary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if disbursement_view==1:
                    disbursement_status_form = bank_salary_report_forms.SalaryDisbursementChoiceForm(request.POST)
                    if disbursement_status_form.is_valid():
                        disbursement_status=disbursement_status_form.cleaned_data['disbursement_status']
                        later_disbursement_ids = list(request.POST.getlist('later_disbursement'))
                        all_salary_ids = list(request.POST.getlist('all_salary_ids'))
                        disbursed_ids =  [id for id in all_salary_ids if id not in later_disbursement_ids]
                        print("all ids",all_salary_ids, "later_disbursed_ids", later_disbursement_ids,"disbursed_ids",disbursed_ids )
                        salary_sheet_update = payroll_models.SalarySheets.objects.filter(id__in=disbursed_ids).update(disbursement_status=disbursement_status)
                        return redirect('bank-salary-report-index',1)

            if request.user.is_superuser==True:
                
                form = global_forms.SuperUserSearchForms(request.POST)
                date_form=bank_salary_report_forms.SalaryYearMonthWiseForm(request.POST)
                
                    

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    status=date_form.cleaned_data['status']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    lunch_bill_amount=0
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch__id=branch_id.id,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        lunch_bill =None
                    if department_id == None and designation_id == None:
                        
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        for department in department_list:
                            print('department',department)
                            # if work_place:
                            #     employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                            # else:
                            if disbursement_view==1:
                            
                                if status == "all":
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,disbursement_status='not_disbursed').order_by('employee__employee_code')
                                elif status == "without_left":
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,disbursement_status='not_disbursed').exclude(employee_type='left').order_by('employee__employee_code')
                                else:
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,employee_type=status,disbursement_status='not_disbursed').order_by('employee__employee_code')
                            else:
                                if status == "all":
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).order_by('employee__employee_code')
                                elif status == "without_left":
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                                else:
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')
                            

                            bank_salary_list=[]
                            
                            sub_total=0
                            for employee in employee_list:
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                             
                                payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                                if lunch_bill !=None:
                                        lunch_bill_amount=lunch_bill_amount
                                else:
                                        lunch_bill_amount=0
                                if employee.tax:
                                    employee_tax=employee.tax
                                else:
                                    employee_tax=0
                                late_amount=0
                                if employee.late_count == True:
                                    late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                                if employee.employee.lunch_bill=='applicable':
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(employee_tax+lunch_bill_amount+late_amount)
                                else:
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-employee_tax-late_amount
                                total_payable=math.floor(total_payable)
                                sub_total+=total_payable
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
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        
                        if disbursement_view==1:
                            
                            context['disbursement_status_form'] = disbursement_status_form
                            return render(request, 'central_management/salary_disbursement/salary_disbursement.html', context)

                        else:

                            return render(request, 'report_app/bank_salary_report/index.html', context)  

                      
                    elif department_id != None and designation_id != None:
                       
                        if status == "all":
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        elif status == "without_left":
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(employee.tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-employee.tax-late_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append({}.fortmat(employee.employee.mobile))
                            salary_report.append(employee.employee.bank_ac)
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            salary_report.append(employee.gross_salary)
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}

                        if disbursement_view==1:
                            
                            context['disbursement_status_form'] = disbursement_status_form
                            return render(request, 'central_management/salary_disbursement/salary_disbursement.html', context)

                        else:
                            return render(request, 'report_app/bank_salary_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if disbursement_view==1:    
                            if status == "all":
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year,disbursement_status='not_disbursed').order_by('employee__employee_code')
                            elif status == "without_left":
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year,disbursement_status='not_disbursed').exclude(employee_type='left').order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status,disbursement_status='not_disbursed').order_by('employee__employee_code')
                        else:
                            

                            if status == "all":
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                            elif status == "without_left":
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')


                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(employee.tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-employee.tax-late_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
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
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}

                        if disbursement_view==1:
                            
                            context['disbursement_status_form'] = disbursement_status_form
                            return render(request, 'central_management/salary_disbursement/salary_disbursement.html', context)

                        else:
                            return render(request, 'report_app/bank_salary_report/index.html', context) 
                else:
                    print("THIS IS GETTING ERROR")
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms(request.POST)
                date_form=bank_salary_report_forms.SalaryYearMonthWiseForm(request.POST)
                

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    status=date_form.cleaned_data['status']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    lunch_bill_amount=0
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch__id=branch_id.id,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        pass
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        mother_total=0
                        for department in department_list:
                            

                            if disbursement_view==1:
                            
                                if status == "all":
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,disbursement_status='not_disbursed').order_by('employee__employee_code')
                                elif status == "without_left":
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,disbursement_status='not_disbursed').exclude(employee_type='left').order_by('employee__employee_code')
                                else:
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,employee_type=status,disbursement_status='not_disbursed').order_by('employee__employee_code')
                            else:
                                if status == "all":
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).order_by('employee__employee_code')
                                elif status == "without_left":
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                                else:
                                    employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')

                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                                payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                                tax=employee.tax
                                if employee.tax is None:
                                    tax=0
                                late_amount=0
                                if employee.late_count == True:
                                    late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                                if employee.employee.lunch_bill=='applicable':
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                                else:
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-tax-late_amount
                                el_amount=0
                                try:
                                    el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                    el_amount=el.payable_amount
                                except:
                                    el=None
                                total_payable=math.floor(total_payable +el_amount)
                                sub_total+=total_payable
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
                                if el is None:
                                    salary_report.append(0)
                                elif el is not None:
                                    salary_report.append(round(el.payable_amount))
                                salary_report.append(math.floor(employee.payable_taka['total_payable_taka']))
                                bank_salary_list.append(salary_report)
                                mother_total+=employee.payable_taka['total_payable_taka']
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'mother_total':round(mother_total)}

                        if disbursement_view==1:
                            
                            context['disbursement_status_form'] = disbursement_status_form
                            return render(request, 'central_management/salary_disbursement/salary_disbursement.html', context)

                        else:
                            return render(request, 'report_app/bank_salary_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                                            
                        if disbursement_view==1:
                            if status == "all":
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year ,disbursement_status='not_disbursed').order_by('employee__employee_code')
                            elif status == "without_left":
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).exclude(employee_type='left' ,disbursement_status='not_disbursed').order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status ,disbursement_status='not_disbursed').order_by('employee__employee_code')
                        else:
                            if status == "all":
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                            elif status == "without_left":
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')

                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount + employee.night_bill+employee.tiffin_bill)-tax-late_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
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
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        
                        if disbursement_view==1:                                                    
                            context['disbursement_status_form'] = disbursement_status_form
                            return render(request, 'central_management/salary_disbursement/salary_disbursement.html', context)

                        else:
                            return render(request, 'report_app/bank_salary_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        
                        if disbursement_view==1:
                    
                            if status == "all":
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year ,disbursement_status='not_disbursed').order_by('employee__employee_code')
                            elif status == "without_left":
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year ,disbursement_status='not_disbursed').exclude(employee_type='left').order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status ,disbursement_status='not_disbursed').order_by('employee__employee_code')
                        else:
                            if status == "all":
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                            elif status == "without_left":
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')
                        
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-tax-late_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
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
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}

                        if disbursement_view==1:
                            
                            context['disbursement_status_form'] = disbursement_status_form
                            return render(request, 'central_management/salary_disbursement/salary_disbursement.html', context)

                        else:
                
                            return render(request, 'report_app/bank_salary_report/index.html', context) 
                else:
                    print(form.errors, date_form.errors)
                    
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms(request.POST)
                date_form=bank_salary_report_forms.SalaryYearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    status=date_form.cleaned_data['status']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    lunch_bill_amount=0
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch__id=branch_id.id,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        pass
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        for department in department_list:
                            
                            if status == "all":
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).order_by('employee__employee_code')
                            elif status == "without_left":
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                            
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                             
                                payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                                tax=employee.tax
                                if employee.tax is None:
                                    tax=0
                                late_amount=0
                                if employee.late_count == True:
                                    late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                                if employee.employee.lunch_bill=='applicable':
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                                else:
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-tax-late_amount
                                total_payable=math.floor(total_payable)
                                sub_total+=total_payable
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
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if status == "all":
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        elif status == "without_left":
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-tax-late_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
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
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if status == "all":
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        elif status == "without_left":
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-tax-late_amount
                            total_payable= math.floor(total_payable)
                            sub_total+=total_payable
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
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/index.html', context) 
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms(request.POST)
                date_form=bank_salary_report_forms.SalaryYearMonthWiseForm(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id).order_by('name_en')
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    status=date_form.cleaned_data['status']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    lunch_bill_amount=0
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch__id=branch_id.id,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        pass
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        for department in department_list:
                            if status == "all":
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).order_by('employee__employee_code')
                            elif status == "without_left":
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')
                            bank_salary_list=[]
                            sub_total=0
                            el_sub=0
                            for employee in employee_list:
                                # if employee.employee_type != 'left':
                                # print('employee.employee_type',employee.employee_type)
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                             
                                payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                                tax=employee.tax
                                if employee.tax is None:
                                    tax=0
                                late_amount=0
                                if employee.late_count == True:
                                    late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                                if employee.employee.lunch_bill=='applicable':
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                                else:
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-tax-late_amount

                                el_amount=0
                                try:
                                    el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                    el_amount=round(el.payable_amount)
                                except:
                                    el=None
                                total_payable=math.floor(total_payable+el_amount)
                                sub_total+=total_payable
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
                                if el is None:
                                    salary_report.append(0)
                                elif el is not None:
                                    salary_report.append(round(el.payable_amount))
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                        return render(request, 'report_app/bank_salary_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if status == "all":
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        elif status == "without_left":
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-tax-late_amount

                            el_amount=0
                            try:
                                el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                el_amount=round(el.payable_amount)
                            except:
                                el=None
                            total_payable=math.floor(total_payable+el_amount)
                            sub_total+=total_payable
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
                            if el is None:
                                salary_report.append(0)
                            elif el is not None:
                                salary_report.append(round(el.payable_amount))
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                        return render(request, 'report_app/bank_salary_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if status == "all":
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        elif status == "without_left":
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).exclude(employee_type='left').order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year,employee_type=status).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount + employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount + employee.night_bill+employee.tiffin_bill)-tax-late_amount
                            el_amount=0
                            try:
                                el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                el_amount=round(el.payable_amount)
                            except:
                                el=None
                            total_payable=math.floor(total_payable+el_amount)
                            sub_total+=total_payable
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
                            if el is None:
                                salary_report.append(0)
                            elif el is not None:
                                salary_report.append(round(el.payable_amount))
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                        
                        return render(request, 'report_app/bank_salary_report/index.html', context) 

        else:
            
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms()
                date_form=bank_salary_report_forms.SalaryYearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
                
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=bank_salary_report_forms.SalaryYearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            
            elif request.user.user_type=='Sister_Organization_admin' and disbursement_view!=1:
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=bank_salary_report_forms.SalaryYearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch' and  disbursement_view!=1:
                form = global_forms.BranchAdminSearchForms() 
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=bank_salary_report_forms.SalaryYearMonthWiseForm()
                context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
            elif request.user.user_type == 'Branch' and  disbursement_view ==1 and request.user.central_management_user ==  True:
                form = global_forms.BranchAdminSearchForms() 
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=bank_salary_report_forms.SalaryYearMonthWiseForm()
                context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}

           

            if disbursement_view==1:
                disbursement_status_form=bank_salary_report_forms.SalaryDisbursementChoiceForm()
                context['disbursement_status_form'] = disbursement_status_form
                return render(request, 'central_management/salary_disbursement/salary_disbursement.html', context)
            else:

                return render(request, 'report_app/bank_salary_report/index.html', context)
        
        
    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def partial_salary_bank_report(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'bank_salary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms(request.POST)
                date_form=bank_salary_report_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    # print(sister_organization_id)
                    branch_id = form.cleaned_data['branch']
                    # print(branch_id)
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    # print(date)
                    work_place=date_form.cleaned_data['Work_place']
                    print(work_place)
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        for department in department_list:
                            
                            if work_place:
                                employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            else:
                                employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department.id,month=month,year=year)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            bank_salary_list=[]
                            
                            sub_total=0
                            for employee in employee_list:
                                # department_list=[]
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                                temp_gross=(employee.gross_salary)/30
                                # demo_gross=temp_gross*(employee.total_present_day)
                                demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                                payable_taka = demo_gross - (employee.absent_penalty_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                                total_payable=math.floor(total_payable)
                                sub_total+=total_payable
                                salary_report.append(sub_total)
                                salary_report.append(total_payable)
                                # if salary_report[2]  department_list:
                                #     print('department_list',department_list)

                                salary_report.append(employee.employee.name_en)
                                salary_report.append(employee.employee.employee_code)
                                salary_report.append(employee.department)
                                # department_list.append(employee.department)
                                salary_report.append(employee.designation)
                                salary_report.append(employee.employee.rocket_number)
                                salary_report.append(employee.employee.bank_ac)
                
                                total_present=employee.total_present_day
                                salary_report.append(total_present)
                                # print('d',department_list)
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                    # bank_salary_list.append(salary_report)
                                # print(bank_salary_list)
                                    # department_temp.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                            
                        print(department_temp)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year)
                            #print('employee_list',employee_list)
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        # print('employee_list',employee_list)
                        for employee in employee_list:
                            # department_list=[]
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            temp_gross=(employee.gross_salary)/30
                            # demo_gross=temp_gross*(employee.total_present_day)
                            demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                            payable_taka = demo_gross - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            # if salary_report[2]  department_list:
                            #     print('department_list',department_list)

                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            # department_list.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append({}.fortmat(employee.employee.mobile))
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        print(department_temp)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year)
                            #print('employee_list',employee_list)
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        # print('employee_list',employee_list)
                        for employee in employee_list:
                            # department_list=[]
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            temp_gross=(employee.gross_salary)/30
                            # demo_gross=temp_gross*(employee.total_present_day)
                            demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                            payable_taka = demo_gross - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            # if salary_report[2]  department_list:
                            #     print('department_list',department_list)

                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            # department_list.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context) 
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms(request.POST)
                date_form=bank_salary_report_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    print(mother_organization_id)
                    sister_organization_id = form.cleaned_data['sister_organization']
                    # print(sister_organization_id)
                    branch_id = form.cleaned_data['branch']
                    # print(branch_id)
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    # print(date)
                    work_place=date_form.cleaned_data['Work_place']
                    print(work_place)
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        for department in department_list:
                            
                            if work_place:
                                employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            else:
                                employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department.id,month=month,year=year)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                # department_list=[]
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                             
                                temp_gross=(employee.gross_salary)/30
                                # demo_gross=temp_gross*(employee.total_present_day)
                                demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                                payable_taka = demo_gross - (employee.absent_penalty_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                                total_payable=math.floor(total_payable)
                                sub_total+=total_payable
                                salary_report.append(sub_total)
                                salary_report.append(total_payable)
                                # if salary_report[2]  department_list:
                                #     print('department_list',department_list)

                                salary_report.append(employee.employee.name_en)
                                salary_report.append(employee.employee.employee_code)
                                salary_report.append(employee.department)
                                # department_list.append(employee.department)
                                salary_report.append(employee.designation)
                                salary_report.append(employee.employee.rocket_number)
                                salary_report.append(employee.employee.bank_ac)
                
                                total_present=employee.total_present_day
                                salary_report.append(total_present)
                                # print('d',department_list)
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                    # bank_salary_list.append(salary_report)
                                # print(bank_salary_list)
                                    # department_temp.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        # print(department_temp)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year)
                            #print('employee_list',employee_list)
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        # print('employee_list',employee_list)
                        for employee in employee_list:
                            # department_list=[]
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            temp_gross=(employee.gross_salary)/30
                            # demo_gross=temp_gross*(employee.total_present_day)
                            demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                            payable_taka = demo_gross - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            # if salary_report[2]  department_list:
                            #     print('department_list',department_list)

                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            # department_list.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year)
                            #print('employee_list',employee_list)
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        # print('employee_list',employee_list)
                        for employee in employee_list:
                            # department_list=[]
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            temp_gross=(employee.gross_salary)/30
                            # demo_gross=temp_gross*(employee.total_present_day)
                            demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                            payable_taka = demo_gross - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            # if salary_report[2]  department_list:
                            #     print('department_list',department_list)

                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            # department_list.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)
                        print(department_temp)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context) 
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms(request.POST)
                date_form=bank_salary_report_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    print(mother_organization_id)
                    sister_organization_id = request.user.sister_organization
                    # print(sister_organization_id)
                    branch_id = form.cleaned_data['branch']
                    # print(branch_id)
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    # print(date)
                    work_place=date_form.cleaned_data['Work_place']
                    print(work_place)
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        for department in department_list:
                            
                            if work_place:
                                employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            else:
                                employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department.id,month=month,year=year)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                # department_list=[]
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                                temp_gross=(employee.gross_salary)/30
                                # demo_gross=temp_gross*(employee.total_present_day)
                                demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                                payable_taka = demo_gross - (employee.absent_penalty_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                                total_payable=math.floor(total_payable)
                                sub_total+=total_payable
                                salary_report.append(sub_total)
                                salary_report.append(total_payable)
                                # if salary_report[2]  department_list:
                                #     print('department_list',department_list)

                                salary_report.append(employee.employee.name_en)
                                salary_report.append(employee.employee.employee_code)
                                salary_report.append(employee.department)
                                # department_list.append(employee.department)
                                salary_report.append(employee.designation)
                                salary_report.append(employee.employee.rocket_number)
                                salary_report.append(employee.employee.bank_ac)
                
                                total_present=employee.total_present_day
                                salary_report.append(total_present)
                                # print('d',department_list)
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        # print(department_temp)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year)
                            #print('employee_list',employee_list)
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        # print('employee_list',employee_list)
                        for employee in employee_list:
                            # department_list=[]
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            temp_gross=(employee.gross_salary)/30
                            # demo_gross=temp_gross*(employee.total_present_day)
                            demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                            payable_taka = demo_gross - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            # if salary_report[2]  department_list:
                            #     print('department_list',department_list)

                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            # department_list.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year)
                            #print('employee_list',employee_list)
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        # print('employee_list',employee_list)
                        for employee in employee_list:
                            # department_list=[]
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            temp_gross=(employee.gross_salary)/30
                            # demo_gross=temp_gross*(employee.total_present_day)
                            demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                            payable_taka = demo_gross - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            # if salary_report[2]  department_list:
                            #     print('department_list',department_list)

                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            # department_list.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context) 
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms(request.POST)
                date_form=bank_salary_report_forms.YearMonthWiseForm(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id).order_by('name_en')
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    print(mother_organization_id)
                    sister_organization_id = request.user.sister_organization
                    # print(sister_organization_id)
                    branch_id = request.user.branch
                    # print(branch_id)
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    # print(date)
                    work_place=date_form.cleaned_data['Work_place']
                    print(work_place)
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        for department in department_list:
                            
                            if work_place:
                                employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place)
                            else:
                                employee_list=payroll_models.PartialSalarySheets.objects.filter(department__id=department.id,month=month,year=year)
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                # department_list=[]
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                                temp_gross=(employee.gross_salary)/30
                                # demo_gross=temp_gross*(employee.total_present_day)
                                demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                                payable_taka = demo_gross - (employee.absent_penalty_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                                total_payable=math.floor(total_payable)
                                sub_total+=total_payable
                                salary_report.append(sub_total)
                                salary_report.append(total_payable)
                                # if salary_report[2]  department_list:
                                #     print('department_list',department_list)

                                salary_report.append(employee.employee.name_en)
                                salary_report.append(employee.employee.employee_code)
                                salary_report.append(employee.department)
                                # department_list.append(employee.department)
                                salary_report.append(employee.designation)
                                salary_report.append(employee.employee.rocket_number)
                                salary_report.append(employee.employee.bank_ac)
                
                                total_present=employee.total_present_day
                                salary_report.append(total_present)
                                # print('d',department_list)
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        # print(department_temp)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year)
                            #print('employee_list',employee_list)
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        # print('employee_list',employee_list)
                        for employee in employee_list:
                            # department_list=[]
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            temp_gross=(employee.gross_salary)/30
                            # demo_gross=temp_gross*(employee.total_present_day)
                            demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                            payable_taka = demo_gross - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            # if salary_report[2]  department_list:
                            #     print('department_list',department_list)

                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            # department_list.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.PartialSalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year)
                            #print('employee_list',employee_list)
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                                # department_list=[]
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            temp_gross=(employee.gross_salary)/30
                            # demo_gross=temp_gross*(employee.total_present_day)
                            demo_gross=temp_gross*(employee.total_working_day+employee.weekly_holiday+employee.general_holiday)
                            payable_taka = demo_gross - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount
                            total_payable=math.floor(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            # if salary_report[2]  department_list:
                            #     print('department_list',department_list)

                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            # department_list.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                        return render(request, 'report_app/partial_salary_bank_report/index.html', context) 
        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms()
                date_form=bank_salary_report_forms.YearMonthWiseForm()
                # print(date_form)
                context = {'form': form,'date_form':date_form}
                
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=bank_salary_report_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
                # return render(request, 'report_app/bank_salary_report/index.html', context)
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=bank_salary_report_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=bank_salary_report_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
            return render(request, 'report_app/partial_salary_bank_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def remaining_bank_salary_report(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'bank_salary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms(request.POST)
                date_form=bank_salary_report_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    work_place=date_form.cleaned_data['Work_place']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    lunch_bill_amount=0
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch__id=branch_id.id,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        pass
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        for department in department_list:
                            if work_place:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).order_by('employee__employee_code')
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                try:
                                    Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                                except:
                                    Partial_Salary=None
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                                advance_salary=0
                                if Partial_Salary:
                                    temp_gross=(Partial_Salary.gross_salary)/30
                                    demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                    advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                                payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                                tax=employee.tax
                                if employee.tax is None:
                                    tax=0
                                late_amount=0
                                if employee.late_count == True:
                                    late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                                if employee.employee.lunch_bill=='applicable':
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                                else:
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)

                                try:
                                    el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                    el_amount=el.payable_amount
                                except:
                                    el=None                           

                                total_payable_salary=total_payable+el_amount
                                total_payable=total_payable_salary-advance_salary
                                total_payable= round(total_payable)
                                salary_report.append(sub_total)
                                salary_report.append(total_payable)
                                salary_report.append(employee.employee.name_en)
                                salary_report.append(employee.employee.employee_code)
                                salary_report.append(employee.department)
                                salary_report.append(employee.designation)
                                salary_report.append(employee.employee.rocket_number)
                                salary_report.append(employee.employee.bank_ac)
                                total_present=employee.total_present_day
                                salary_report.append(total_present)
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            try:
                                Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                            except:
                                Partial_Salary=None
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            advance_salary=0
                            if Partial_Salary:
                                temp_gross=(Partial_Salary.gross_salary)/30
                                demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                            payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)


                            el_amount=0
                            try:
                                el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                el_amount=el.payable_amount
                            except:
                                el=None                           

                            total_payable_salary=total_payable+el_amount
                            total_payable=total_payable_salary-advance_salary
                            total_payable= round(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append({}.fortmat(employee.employee.mobile))
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            try:
                                Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                            except:
                                Partial_Salary=None
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            advance_salary=0
                            if Partial_Salary:
                                temp_gross=(Partial_Salary.gross_salary)/30
                                demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                            payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)


                            el_amount=0
                            try:
                                el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                el_amount=el.payable_amount
                            except:
                                el=None                           

                            total_payable_salary=total_payable+el_amount
                            total_payable=total_payable_salary-advance_salary
                            total_payable= round(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context) 
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms(request.POST)
                date_form=bank_salary_report_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    work_place=date_form.cleaned_data['Work_place']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    lunch_bill_amount=0
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch__id=branch_id.id,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        pass
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        grant_total_salary=0
                        grant_advance_salary=0
                        for department in department_list:
                            
                            if work_place:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).order_by('employee__employee_code')
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                try:
                                    Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                                except:
                                    Partial_Salary=None
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                                advance_salary=0
                                if Partial_Salary:
                                    temp_gross=(Partial_Salary.gross_salary)/30
                                    demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                    advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                                payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                                tax=employee.tax
                                if employee.tax is None:
                                    tax=0
                                late_amount=0
                                if employee.late_count == True:
                                    late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                                if employee.employee.lunch_bill=='applicable':
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                                else:
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)


                                el_amount=0
                                try:
                                    el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                    el_amount=el.payable_amount
                                except:
                                    el=None                           

                                total_payable_salary=total_payable+el_amount
                                total_payable=total_payable_salary-advance_salary
                                total_payable= round(total_payable)
                                sub_total+=total_payable
                                salary_report.append(sub_total)
                                salary_report.append(total_payable)
                                salary_report.append(employee.employee.name_en)
                                salary_report.append(employee.employee.employee_code)
                                salary_report.append(employee.department)
                                salary_report.append(employee.designation)
                                salary_report.append(employee.employee.rocket_number)
                                salary_report.append(employee.employee.bank_ac)
                                total_present=employee.total_present_day
                                salary_report.append(total_present)
                                salary_report.append(math.floor(total_payable_salary))
                                salary_report.append(math.floor(advance_salary))
                                bank_salary_list.append(salary_report)
                                grant_total_salary += math.floor(total_payable_salary)
                                grant_advance_salary += math.floor(advance_salary)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'grant_total_salary':grant_total_salary,'grant_advance_salary':grant_advance_salary}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            try:
                                Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                            except:
                                Partial_Salary=None
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            advance_salary=0
                            if Partial_Salary:
                                temp_gross=(Partial_Salary.gross_salary)/30
                                demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                            payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)


                            el_amount=0
                            try:
                                el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                el_amount=el.payable_amount
                            except:
                                el=None                           

                            total_payable_salary=total_payable+el_amount
                            total_payable=total_payable_salary-advance_salary
                            total_payable= round(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            try:
                                Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                            except:
                                Partial_Salary=None
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            advance_salary=0
                            if Partial_Salary:
                                temp_gross=(Partial_Salary.gross_salary)/30
                                demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                            payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)


                            el_amount=0
                            try:
                                el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                el_amount=el.payable_amount
                            except:
                                el=None                           

                            total_payable_salary=total_payable+el_amount
                            total_payable=total_payable_salary-advance_salary
                            total_payable= round(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context) 
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms(request.POST)
                date_form=bank_salary_report_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    work_place=date_form.cleaned_data['Work_place']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    lunch_bill_amount=0
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch__id=branch_id.id,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        pass
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        for department in department_list:
                            
                            if work_place:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).order_by('employee__employee_code')
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                try:
                                    Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                                except:
                                    Partial_Salary=None
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                                advance_salary=0
                                if Partial_Salary:
                                    temp_gross=(Partial_Salary.gross_salary)/30
                                    demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                    advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                             
                                payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                                tax=employee.tax
                                if employee.tax is None:
                                    tax=0
                                late_amount=0
                                if employee.late_count == True:
                                    late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                                if employee.employee.lunch_bill=='applicable':
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                                else:
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)

                                el_amount=0
                                try:
                                    el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                    el_amount=el.payable_amount
                                except:
                                    el=None                           

                                total_payable_salary=total_payable+el_amount
                                total_payable=total_payable_salary-advance_salary
                                total_payable= round(total_payable)
                                sub_total+=total_payable
                                salary_report.append(sub_total)
                                salary_report.append(total_payable)
                                salary_report.append(employee.employee.name_en)
                                salary_report.append(employee.employee.employee_code)
                                salary_report.append(employee.department)
                                salary_report.append(employee.designation)
                                salary_report.append(employee.employee.rocket_number)
                                salary_report.append(employee.employee.bank_ac)
                
                                total_present=employee.total_present_day
                                salary_report.append(total_present)
                                salary_report.append(math.floor(total_payable_salary))
                                salary_report.append(math.floor(advance_salary))
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            try:
                                Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                            except:
                                Partial_Salary=None
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            advance_salary=0
                            if Partial_Salary:
                                temp_gross=(Partial_Salary.gross_salary)/30
                                demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                            payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)

                            el_amount=0
                            try:
                                el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                el_amount=el.payable_amount
                            except:
                                el=None                           

                            total_payable_salary=total_payable+el_amount
                            total_payable=total_payable_salary-advance_salary
                            total_payable= round(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            salary_report.append(math.floor(total_payable_salary))
                            salary_report.append(math.floor(advance_salary))
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            try:
                                Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                            except:
                                Partial_Salary=None
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            advance_salary=0
                            if Partial_Salary:
                                temp_gross=(Partial_Salary.gross_salary)/30
                                demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                            payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)


                            el_amount=0
                            try:
                                el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                el_amount=el.payable_amount
                            except:
                                el=None                           

                            total_payable_salary=total_payable+el_amount
                            total_payable=total_payable_salary-advance_salary
                            total_payable= round(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            salary_report.append(math.floor(total_payable_salary))
                            salary_report.append(math.floor(advance_salary))
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context) 
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms(request.POST)
                date_form=bank_salary_report_forms.YearMonthWiseForm(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id).order_by('name_en')
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    work_place=date_form.cleaned_data['Work_place']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    lunch_bill_amount=0
                    try:
                        lunch_bill=lunch_bill_models.LunchBills.objects.get(branch__id=branch_id.id,month=month,year=year)
                        lunch_bill_amount=lunch_bill.amount
                    except:
                        pass
                    if department_id == None and designation_id == None:
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        grant_total_salary=0
                        grant_advance_salary=0
                        for department in department_list:
                            if work_place:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).order_by('employee__employee_code')
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                try:
                                    Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                                except:
                                    Partial_Salary=None
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                                advance_salary=0
                                if Partial_Salary:
                                    temp_gross=(Partial_Salary.gross_salary)/30
                                    demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                    advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                                payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                                # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                                tax=employee.tax
                                if employee.tax is None:
                                    tax=0
                                late_amount=0
                                if employee.late_count == True:
                                    late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                                if employee.employee.lunch_bill=='applicable':
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                                else:
                                    total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)


                                el_amount=0
                                try:
                                    el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                    el_amount=el.payable_amount
                                except:
                                    el=None                           

                                total_payable_salary=total_payable+el_amount
                                total_payable=total_payable_salary-advance_salary
                                total_payable= round(total_payable)
                                sub_total+=total_payable
                                salary_report.append(sub_total)
                                salary_report.append(total_payable)
                                salary_report.append(employee.employee.name_en)
                                salary_report.append(employee.employee.employee_code)
                                salary_report.append(employee.department)
                                salary_report.append(employee.designation)
                                salary_report.append(employee.employee.rocket_number)
                                salary_report.append(employee.employee.bank_ac)
                
                                total_present=employee.total_present_day
                                salary_report.append(total_present)
                                salary_report.append(math.floor(total_payable_salary))
                                salary_report.append(math.floor(advance_salary))
                                bank_salary_list.append(salary_report)
                                grant_total_salary += math.floor(total_payable_salary)
                                grant_advance_salary += math.floor(advance_salary)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list,'grant_total_salary':grant_total_salary,'grant_advance_salary':grant_advance_salary}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            try:
                                Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                            except:
                                Partial_Salary=None
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            advance_salary=0
                            if Partial_Salary:
                                temp_gross=(Partial_Salary.gross_salary)/30
                                demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                advance_salary= demo_gross-Partial_Salary.absent_penalty_amount
                            payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)


                            el_amount=0
                            try:
                                el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                el_amount=el.payable_amount
                            except:
                                el=None                           

                            total_payable_salary=total_payable+el_amount
                            total_payable=total_payable_salary-advance_salary
                            total_payable= round(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            salary_report.append(math.floor(total_payable_salary))
                            salary_report.append(math.floor(advance_salary))
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place).order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).order_by('employee__employee_code')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        bank_salary_list=[]
                        sub_total=0
                        for employee in employee_list:
                            try:
                                Partial_Salary=payroll_models.PartialSalarySheets.objects.get(employee__id=employee.employee.id,month=month,year=year)
                            except:
                                Partial_Salary=None
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            advance_salary=0
                            if Partial_Salary:
                                temp_gross=(Partial_Salary.gross_salary)/30
                                demo_gross=temp_gross*(Partial_Salary.total_working_day+Partial_Salary.weekly_holiday+Partial_Salary.general_holiday)
                                advance_salary= demo_gross-Partial_Salary.absent_penalty_amount

                            payable_taka = employee.gross_salary - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                over_time_payable_taka = (employee.over_time_hours * employee.over_time_rate)
                            # total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount-employee.tax
                            tax=employee.tax
                            if employee.tax is None:
                                tax=0
                            late_amount=0
                            if employee.late_count == True:
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
                            if employee.employee.lunch_bill=='applicable':
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+lunch_bill_amount+late_amount)
                            else:
                                total_payable=(payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+ employee.night_bill+employee.tiffin_bill)-(tax+late_amount)


                            el_amount=0
                            try:
                                el=el_payment_models.ELPayment.objects.get(month=month,year=year,employee__id=employee.employee.id,salary_mode=True)
                                el_amount=el.payable_amount
                            except:
                                el=None                           

                            total_payable_salary=total_payable+el_amount
                            total_payable=total_payable_salary-advance_salary
                            total_payable= round(total_payable)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.department)
                            salary_report.append(employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day
                            salary_report.append(total_present)
                            salary_report.append(math.floor(total_payable_salary))
                            salary_report.append(math.floor(advance_salary))
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                        return render(request, 'report_app/bank_salary_report/remaining_index.html', context) 
        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms()
                date_form=bank_salary_report_forms.YearMonthWiseForm()
                # print(date_form)
                context = {'form': form,'date_form':date_form}
                
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=bank_salary_report_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=bank_salary_report_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=bank_salary_report_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
            return render(request, 'report_app/bank_salary_report/remaining_index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    

@login_required
def final_bank_salary_report(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'bank_salary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                
                form = global_forms.SuperUserFinalSaalrySearchForms(request.POST)
                date_form=bank_salary_report_forms.FianlsuuperuserSalaryYearMonthWiseForm(request.POST)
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

                    return render(request, 'report_app/bank_salary_report/final_index.html', context)  
                else:
                    print("THIS IS GETTING ERROR")
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdmin_final_SearchForms(request.POST)
                date_form=bank_salary_report_forms.FianlSalaryYearMonthWiseForm(request.POST)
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

                    return render(request, 'report_app/bank_salary_report/final_index.html', context)    
                else:
                    print(form.errors, date_form.errors)

        else:
            
            if request.user.is_superuser==True:
                form = global_forms.SuperUserFinalSaalrySearchForms()
                date_form=bank_salary_report_forms.FianlsuuperuserSalaryYearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
                return render(request, 'report_app/bank_salary_report/final_index.html', context)
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdmin_final_SearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=bank_salary_report_forms.FianlSalaryYearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
                return render(request, 'report_app/bank_salary_report/final_index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
