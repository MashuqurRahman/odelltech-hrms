import pandas 
from django.shortcuts import render
from report_app.forms import attedance_general_report_forms, global_forms,eid_bonus_report_forms,intime_outtime_missing_report_forms,absent_report_forms,bank_salary_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models
from attendance_app.models import attendance_log_models
from buyer_app.views.report_app import global_function
from hr_app.models import holiday_setup_models, leave_models, department_models
from payroll_app.models import payroll_models,el_payment_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.urls import reverse

from permission_app.views import permission_function

from django.contrib import messages
from django.http import HttpResponseRedirect
import math


@login_required
def tow_hour_ot_bank_salary_report(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'bank_salary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms(request.POST)
                date_form=bank_salary_report_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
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
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            bank_salary_list=[]
                            
                            sub_total=0
                            for employee in employee_list:
                                # department_list=[]
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                             
                                payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                    tow_hour_ot=tow_hour['total_OT']
                                    over_time_payable_taka = (int(tow_hour_ot) * employee.over_time_rate)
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
                                salary_report.append(employee.employee.mobile)
                                salary_report.append(employee.employee.bank_ac)
                
                                total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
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
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year)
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
                            print(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                tow_hour_ot=tow_hour['total_OT']
                                over_time_payable_taka = (int(tow_hour_ot) * employee.over_time_rate)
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
            
                            total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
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
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department_id.id,branch__id=branch_id.id,month=month,year=year)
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
                            print(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                tow_hour_ot=tow_hour['total_OT']
                                over_time_payable_taka = (int(tow_hour_ot) * employee.over_time_rate)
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
                            salary_report.append(employee.employee.mobile)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context) 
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
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                # department_list=[]
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                             
                                payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                    tow_hour_ot=tow_hour['total_OT']
                                    over_time_payable_taka = (int(tow_hour_ot) * employee.over_time_rate)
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
                                salary_report.append(employee.employee.mobile)
                                salary_report.append(employee.employee.bank_ac)
                
                                total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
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
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year)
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
                            print(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                tow_hour_ot=tow_hour['total_OT']
                                over_time_payable_taka = (int(tow_hour_ot) * employee.over_time_rate)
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
                            salary_report.append(employee.employee.mobile)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year)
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
                            print(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                tow_hour_ot=tow_hour['total_OT']
                                over_time_payable_taka = (int(tow_hour_ot) * employee.over_time_rate)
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
                            salary_report.append(employee.employee.mobile)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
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
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context) 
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
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                # department_list=[]
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                             
                                payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount)
                                over_time_payable_taka = 0.0
                            
                                if employee.employee.over_time == 'Eligible':
                                    tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                    tow_hour_ot=tow_hour['total_OT']
                                    over_time_payable_taka = (int(tow_hour_ot) * employee.over_time_rate)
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
                                salary_report.append(employee.employee.mobile)
                                salary_report.append(employee.employee.bank_ac)
                
                                total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
                                salary_report.append(total_present)
                                # print('d',department_list)
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        # print(department_temp)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year)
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
                            print(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                tow_hour_ot=tow_hour['total_OT']
                                over_time_payable_taka = (int(tow_hour_ot) * employee.over_time_rate)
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
                            salary_report.append(employee.employee.mobile)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year)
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
                            print(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount)
                            over_time_payable_taka = 0.0
                        
                            if employee.employee.over_time == 'Eligible':
                                tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                tow_hour_ot=tow_hour['total_OT']
                                over_time_payable_taka = (int(tow_hour_ot) * employee.over_time_rate)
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
                            salary_report.append(employee.employee.mobile)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context) 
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
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).filter(work_place__icontains=work_place)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            else:
                                employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year)
                                #print('employee_list',employee_list)
                                # if employee_list:
                                #     department_temp.append(department.name_en)
                            bank_salary_list=[]
                            sub_total=0
                            for employee in employee_list:
                                # department_list=[]
                                salary_report=[]
                                salary_report.append(employee.employee.department.name_en)
                             
                                payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                                over_time_payable_taka = 0.0
                                try:
                                    el=el_payment_models.ELPayment.objects.get(branch__id=branch_id.id, year=year, month=month,employee__id=employee.employee.id,salary_mode=True)
                                except:
                                    el=None
                                if el:
                                    el_amount=round(el.payable_amount)
                                    el_balance=el.balance_el
                                    total_el_balance=el.total_el
                                else:
                                    el_amount=0
                                    el_balance=0
                                    total_el_balance=0
                                if employee.employee.over_time == 'Eligible':
                                    tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                    tow_hour_ot=tow_hour['total_OT']
                                    over_time_payable_taka = math.floor((tow_hour_ot * employee.over_time_rate))
                                total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+el_amount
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
                                salary_report.append(employee.employee.mobile)
                                salary_report.append(employee.employee.bank_ac)
                
                                total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
                                salary_report.append(total_present)
                                # print('d',department_list)
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)
                        # print(department_temp)
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,designation__id=designation_id.id,branch__id=branch_id.id,month=month,year=year)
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
                            # print(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                            try:
                                el=el_payment_models.ELPayment.objects.get(branch__id=branch_id.id, year=year, month=month,employee__id=employee.employee.id,salary_mode=True)
                            except:
                                el=None
                            if el:
                                el_amount=round(el.payable_amount)
                                el_balance=el.balance_el
                                total_el_balance=el.total_el
                            else:
                                el_amount=0
                                el_balance=0
                                total_el_balance=0
                            if employee.employee.over_time == 'Eligible':
                                tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                tow_hour_ot=tow_hour['total_OT']
                                over_time_payable_taka = math.floor((tow_hour_ot * employee.over_time_rate))
                            total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+el_amount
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
                            salary_report.append(employee.employee.mobile)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context)   
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year).filter(work_place__icontains=work_place)
                            #print('employee_list',employee_list)
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,department__id=department_id.id,branch__id=branch_id.id,month=month,year=year)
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
                            print(employee.employee.department.name_en)
                            payable_taka = employee.gross_salary+employee.arrear_amount - (employee.absent_penalty_amount+employee.ml_amount)
                            over_time_payable_taka = 0.0
                            try:
                                el=el_payment_models.ELPayment.objects.get(branch__id=branch_id.id, year=year, month=month,employee__id=employee.employee.id,salary_mode=True)
                            except:
                                el=None
                            if el:
                                el_amount=round(el.payable_amount)
                                el_balance=el.balance_el
                                total_el_balance=el.total_el
                            else:
                                el_amount=0
                                el_balance=0
                                total_el_balance=0
                            if employee.employee.over_time == 'Eligible':
                                tow_hour=global_function.tow_hour_single_employee_attendance_parameters(employee.employee,month,year)
                                tow_hour_ot=tow_hour['total_OT']
                                over_time_payable_taka = math.floor((tow_hour_ot * employee.over_time_rate))
                            total_payable=payable_taka+over_time_payable_taka+employee.attendance_bonus_amount+el_amount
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
                            salary_report.append(employee.employee.mobile)
                            salary_report.append(employee.employee.bank_ac)
            
                            total_present=employee.total_present_day+employee.weekly_holiday+employee.general_holiday+employee.cl+employee.ml+employee.sl+employee.ol+employee.el
                            salary_report.append(total_present)
                            # print('d',department_list)
                            #print('salary_report',salary_report)
                            bank_salary_list.append(salary_report)
                        #print(bank_salary_list)
                        bank_salary_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(bank_salary_list)

                        context = {'form': form,'date_form':date_form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                        return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context) 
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
                # return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context)
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=bank_salary_report_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=bank_salary_report_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            context = {'form': form,'date_form':date_form}
            return render(request, 'buyer_app/report_app/bank_salary_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')