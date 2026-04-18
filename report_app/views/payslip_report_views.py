from calendar import monthrange
import datetime
from django.shortcuts import render
from attendance_app.models import attendance_log_models,working_shift_setup_models
from hr_app.models import employee_models, designation_models,department_models,working_place_models
from ..forms import  global_forms,ot_holder_employee_report_forms,ot_summary_report_forms,payslip_report_forms
# from hr_app.views import global_function
from report_app.views import global_function
from mother_organization_app.models import branch_models,sister_organization_models
from django.contrib.auth.decorators import login_required
from permission_app.views import permission_function
from datetime import datetime
from datetime import timedelta
from django.contrib import messages
from payroll_app.models import payroll_models,increment_models,el_payment_models
import bangla
import calendar
from datetime import date
import math
import math

@login_required
def payslip_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_summary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = payslip_report_forms.SuperUserSearchLineWiseForms(request.POST)
                date_form = payslip_report_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    department=form.cleaned_data['department']
                    workplace = form.cleaned_data['work_place']
                    print(department)
                    designation=form.cleaned_data['designation']
                    # print(department_id)
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                
                    month_format=date(int(year), int(month), 1).strftime('%b-%y')

                    if branch_id is not None and department is None and designation is None and workplace is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year).order_by('employee__department').order_by('employee__employee_code')
                    elif branch_id is not None and department is not None and designation is None and workplace is None :
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department.id).order_by('employee__department').order_by('employee__employee_code')
                    elif branch_id is not None and department is not None and designation is not None and workplace is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department.id,designation__id=designation.id).order_by('employee__department').order_by('employee__employee_code')
                    elif branch_id is not None and department is None and designation is  None and workplace is not None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,employee__working_place__id=workplace.id).order_by('employee__department').order_by('employee__employee_code')
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    payslip_temp=[]
                    for salary in salary_sheets:
                        
                        temp=[]
                        # print(salary.employee.name_bn)
                        temp.append(salary.employee.name_en)
                        # print(salary.employee.employee_code)
                        temp.append(salary.employee.employee_code)
                        # print(salary.designation.name_bn)
                        temp.append(salary.designation.name_bn)
                        
                        total_day=salary.total_working_day+salary.weekly_holiday+salary.general_holiday
                        bangla_total_day=bangla.convert_english_digit_to_bangla_digit(int(total_day))
                        temp.append(bangla_total_day)
                        grade=salary.employee.grade
                        if grade:
                            bangla_grade = bangla.convert_english_digit_to_bangla_digit(int(grade))
                            # print(bangla_grade)
                            temp.append(bangla_grade)
                        else:
                            temp.append(grade)
                        basic=salary.basic
                        bangla_basic=bangla.convert_english_digit_to_bangla_digit(int(basic))
                        temp.append(bangla_basic)
                        HR=salary.house_rent
                        bangla_HR=bangla.convert_english_digit_to_bangla_digit(int(HR))
                        temp.append(bangla_HR)
                        food=salary.food
                        bangla_food=bangla.convert_english_digit_to_bangla_digit(int(food))
                        temp.append(bangla_food)
                        conveyance=salary.conveyance
                        bangla_conveyance=bangla.convert_english_digit_to_bangla_digit(int(conveyance))
                        temp.append(bangla_conveyance)
                        medical=salary.medical
                        bangla_medical=bangla.convert_english_digit_to_bangla_digit(int(medical))
                        temp.append(bangla_medical)
                        gross_salary=salary.gross_salary
                        bangla_gross_salary=bangla.convert_english_digit_to_bangla_digit(int(gross_salary))
                        temp.append(bangla_gross_salary)
                        absent_day=salary.absent_day
                        bangla_absent_day=bangla.convert_english_digit_to_bangla_digit(int(absent_day))
                        temp.append(bangla_absent_day)
                        total_present_day=salary.total_present_day
                        bangla_total_present_day=bangla.convert_english_digit_to_bangla_digit(int(total_present_day))
                        temp.append(bangla_total_present_day)
                        over_time_hours=salary.over_time_hours
                        bangla_over_time_hours=bangla.convert_english_digit_to_bangla_digit(int(over_time_hours))
                        temp.append(bangla_over_time_hours)
                        over_time_rate=salary.over_time_rate
                        bangla_over_time_rate=bangla.convert_english_digit_to_bangla_digit(int(over_time_rate))
                        temp.append(bangla_over_time_rate)
                        over_time_payable_taka=salary.over_time_payable_taka
                        bangla_over_time_payable_taka=bangla.convert_english_digit_to_bangla_digit(int(over_time_payable_taka))
                        temp.append(bangla_over_time_payable_taka)
                        attendance_bonus_amount=salary.attendance_bonus_amount
                        bangla_attendance_bonus_amount=bangla.convert_english_digit_to_bangla_digit(int(attendance_bonus_amount))
                        temp.append(bangla_attendance_bonus_amount)

                        payable_taka = salary.gross_salary+salary.arrear_amount - (salary.absent_penalty_amount+salary.ml_amount)
                        ot_payable_taka = 0.0
                        night_tiffin=  salary.night_bill + salary.tiffin_bill
                        if salary.employee.over_time == 'Eligible':
                            ot_payable_taka = (salary.over_time_hours * salary.over_time_rate)
                        late_amount=0
                        if salary.late_count == True:
                            late_amount=salary.late_penalty_amount+salary.before_penalty_amount
                        total_salary=((payable_taka + ot_payable_taka + salary.attendance_bonus_amount + night_tiffin) - salary.tax-late_amount)
                        bangla_total_salary=bangla.convert_english_digit_to_bangla_digit(int(total_salary))
                        temp.append(bangla_total_salary)
                        absent_penalty_amount=salary.absent_penalty_amount+late_amount
                        bangla_absent_penalty_amount=bangla.convert_english_digit_to_bangla_digit(int(absent_penalty_amount))
                        temp.append(bangla_absent_penalty_amount)
                        line=salary.employee.working_place
                        temp.append(line)
                        rocket=salary.employee.rocket_number
                        if rocket:
                            bangla_rocket=rocket
                        else:
                            bangla_rocket='N/A'
                        temp.append(bangla_rocket)

                        bank=salary.employee.bank_ac
                        if bank:                         
                            bangla_bank=bank
                        else:
                            bangla_bank='N/A'
                        temp.append(bangla_bank)

                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary.employee.id,month=month,year=year,branch__id=branch_id.id)
                            increments_amount=increments.increment_amount
                        except:
                            pass
                        increment_bangla=bangla.convert_english_digit_to_bangla_digit(int(increments_amount))
                        temp.append(increment_bangla)
                        payslip_temp.append(temp)
                    
                  
                    context = {'form': form,'date_form':date_form,'payslip_temp':payslip_temp,'month_format':month_format,'company_info':company_info}
                    return render(request, 'report_app/payslip/index.html',context) 

            elif request.user.user_type=='Mother_Organization_admin':
                form = payslip_report_forms.MotherAdminSearchLineWiseForms(request.POST)
                date_form = payslip_report_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    department=form.cleaned_data['department']
                    workplace = form.cleaned_data['work_place']
                    print(department)
                    designation=form.cleaned_data['designation']
                    # print(department_id)
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                
                    month_format=date(int(year), int(month), 1).strftime('%b-%y')

                    if branch_id is not None and department is None and designation is None and workplace is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year).order_by('employee__department').order_by('employee__employee_code')
                    elif branch_id is not None and department is not None and designation is None and workplace is None :
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department.id).order_by('employee__department').order_by('employee__employee_code')
                    elif branch_id is not None and department is not None and designation is not None and workplace is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department.id,designation__id=designation.id).order_by('employee__department').order_by('employee__employee_code')
                    elif branch_id is not None and department is None and designation is  None and workplace is not None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,employee__working_place__id=workplace.id).order_by('employee__department').order_by('employee__employee_code')
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    payslip_temp=[]
                    for salary in salary_sheets:
                        
                        temp=[]
                        # print(salary.employee.name_bn)
                        temp.append(salary.employee.name_en)
                        # print(salary.employee.employee_code)
                        temp.append(salary.employee.employee_code)
                        # print(salary.designation.name_bn)
                        temp.append(salary.designation.name_bn)
                        
                        total_day=salary.total_working_day+salary.weekly_holiday+salary.general_holiday
                        bangla_total_day=bangla.convert_english_digit_to_bangla_digit(int(total_day))
                        temp.append(bangla_total_day)
                        grade=salary.employee.grade
                        if grade:
                            bangla_grade = bangla.convert_english_digit_to_bangla_digit(int(grade))
                            # print(bangla_grade)
                            temp.append(bangla_grade)
                        else:
                            temp.append(grade)
                        basic=salary.basic
                        bangla_basic=bangla.convert_english_digit_to_bangla_digit(int(basic))
                        temp.append(bangla_basic)
                        HR=salary.house_rent
                        bangla_HR=bangla.convert_english_digit_to_bangla_digit(int(HR))
                        temp.append(bangla_HR)
                        food=salary.food
                        bangla_food=bangla.convert_english_digit_to_bangla_digit(int(food))
                        temp.append(bangla_food)
                        conveyance=salary.conveyance
                        bangla_conveyance=bangla.convert_english_digit_to_bangla_digit(int(conveyance))
                        temp.append(bangla_conveyance)
                        medical=salary.medical
                        bangla_medical=bangla.convert_english_digit_to_bangla_digit(int(medical))
                        temp.append(bangla_medical)
                        gross_salary=salary.gross_salary
                        bangla_gross_salary=bangla.convert_english_digit_to_bangla_digit(int(gross_salary))
                        temp.append(bangla_gross_salary)
                        absent_day=salary.absent_day
                        bangla_absent_day=bangla.convert_english_digit_to_bangla_digit(int(absent_day))
                        temp.append(bangla_absent_day)
                        total_present_day=salary.total_present_day
                        bangla_total_present_day=bangla.convert_english_digit_to_bangla_digit(int(total_present_day))
                        temp.append(bangla_total_present_day)
                        over_time_hours=salary.over_time_hours
                        bangla_over_time_hours=bangla.convert_english_digit_to_bangla_digit(int(over_time_hours))
                        temp.append(bangla_over_time_hours)
                        over_time_rate=salary.over_time_rate
                        bangla_over_time_rate=bangla.convert_english_digit_to_bangla_digit(int(over_time_rate))
                        temp.append(bangla_over_time_rate)
                        over_time_payable_taka=salary.over_time_payable_taka
                        bangla_over_time_payable_taka=bangla.convert_english_digit_to_bangla_digit(int(over_time_payable_taka))
                        temp.append(bangla_over_time_payable_taka)
                        attendance_bonus_amount=salary.attendance_bonus_amount
                        bangla_attendance_bonus_amount=bangla.convert_english_digit_to_bangla_digit(int(attendance_bonus_amount))
                        temp.append(bangla_attendance_bonus_amount)

                        payable_taka = salary.gross_salary+salary.arrear_amount - (salary.absent_penalty_amount+salary.ml_amount)
                        ot_payable_taka = 0.0
                        night_tiffin=  salary.night_bill + salary.tiffin_bill
                        if salary.employee.over_time == 'Eligible':
                            ot_payable_taka = (salary.over_time_hours * salary.over_time_rate)
                        late_amount=0
                        if salary.late_count == True:
                            late_amount=salary.late_penalty_amount+salary.before_penalty_amount
                        total_salary=((payable_taka + ot_payable_taka+salary.attendance_bonus_amount + night_tiffin) - salary.tax-late_amount)
                        bangla_total_salary=bangla.convert_english_digit_to_bangla_digit(int(total_salary))
                        temp.append(bangla_total_salary)
                        absent_penalty_amount=salary.absent_penalty_amount+late_amount
                        bangla_absent_penalty_amount=bangla.convert_english_digit_to_bangla_digit(int(absent_penalty_amount))
                        temp.append(bangla_absent_penalty_amount)
                        line=salary.employee.working_place
                        temp.append(line)
                        rocket=salary.employee.rocket_number
                        if rocket:
                            bangla_rocket=rocket
                        else:
                            bangla_rocket='N/A'
                        temp.append(bangla_rocket)

                        bank=salary.employee.bank_ac
                        if bank:                         
                            bangla_bank=bank
                        else:
                            bangla_bank='N/A'
                        temp.append(bangla_bank)

                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary.employee.id,month=month,year=year,branch__id=branch_id.id)
                            increments_amount=increments.increment_amount
                        except:
                            pass
                        increment_bangla=bangla.convert_english_digit_to_bangla_digit(int(increments_amount))
                        temp.append(increment_bangla)
                        payslip_temp.append(temp)
                    
                    
                    context = {'form': form,'date_form':date_form,'payslip_temp':payslip_temp,'month_format':month_format,'company_info':company_info}
                    return render(request, 'report_app/payslip/index.html',context) 
            elif request.user.user_type=='Sister_Organization_admin':
                form = payslip_report_forms.SisterAdminSearchLineWiseForms(request.POST)
                date_form = payslip_report_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    department=form.cleaned_data['department']
                    workplace = form.cleaned_data['work_place']
                    print(department)
                    designation=form.cleaned_data['designation']
                    # print(department_id)
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                
                    month_format=date(int(year), int(month), 1).strftime('%b-%y')

                    if branch_id is not None and department is None and designation is None and workplace is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year).order_by('employee__department').order_by('employee__employee_code')
                    elif branch_id is not None and department is not None and designation is None and workplace is None :
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department.id).order_by('employee__department').order_by('employee__employee_code')
                    elif branch_id is not None and department is not None and designation is not None and workplace is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department.id,designation__id=designation.id).order_by('employee__department').order_by('employee__employee_code')
                    elif branch_id is not None and department is None and designation is  None and workplace is not None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,employee__working_place__id=workplace.id).order_by('employee__department').order_by('employee__employee_code')
                    payslip_temp=[]
                    for salary in salary_sheets:
                        
                        temp=[]
                        # print(salary.employee.name_bn)
                        temp.append(salary.employee.name_en)
                        # print(salary.employee.employee_code)
                        temp.append(salary.employee.employee_code)
                        # print(salary.designation.name_bn)
                        temp.append(salary.designation.name_bn)
                        
                        total_day=salary.total_working_day+salary.weekly_holiday+salary.general_holiday
                        bangla_total_day=bangla.convert_english_digit_to_bangla_digit(int(total_day))
                        temp.append(bangla_total_day)
                        grade=salary.employee.grade
                        if grade:
                            bangla_grade = bangla.convert_english_digit_to_bangla_digit(int(grade))
                            # print(bangla_grade)
                            temp.append(bangla_grade)
                        else:
                            temp.append(grade)
                        basic=salary.basic
                        bangla_basic=bangla.convert_english_digit_to_bangla_digit(int(basic))
                        temp.append(bangla_basic)
                        HR=salary.house_rent
                        bangla_HR=bangla.convert_english_digit_to_bangla_digit(int(HR))
                        temp.append(bangla_HR)
                        food=salary.food
                        bangla_food=bangla.convert_english_digit_to_bangla_digit(int(food))
                        temp.append(bangla_food)
                        conveyance=salary.conveyance
                        bangla_conveyance=bangla.convert_english_digit_to_bangla_digit(int(conveyance))
                        temp.append(bangla_conveyance)
                        medical=salary.medical
                        bangla_medical=bangla.convert_english_digit_to_bangla_digit(int(medical))
                        temp.append(bangla_medical)
                        gross_salary=salary.gross_salary
                        bangla_gross_salary=bangla.convert_english_digit_to_bangla_digit(int(gross_salary))
                        temp.append(bangla_gross_salary)
                        absent_day=salary.absent_day
                        bangla_absent_day=bangla.convert_english_digit_to_bangla_digit(int(absent_day))
                        temp.append(bangla_absent_day)
                        total_present_day=salary.total_present_day
                        bangla_total_present_day=bangla.convert_english_digit_to_bangla_digit(int(total_present_day))
                        temp.append(bangla_total_present_day)
                        over_time_hours=salary.over_time_hours
                        bangla_over_time_hours=bangla.convert_english_digit_to_bangla_digit(int(over_time_hours))
                        temp.append(bangla_over_time_hours)
                        over_time_rate=salary.over_time_rate
                        bangla_over_time_rate=bangla.convert_english_digit_to_bangla_digit(int(over_time_rate))
                        temp.append(bangla_over_time_rate)
                        over_time_payable_taka=salary.over_time_payable_taka
                        bangla_over_time_payable_taka=bangla.convert_english_digit_to_bangla_digit(int(over_time_payable_taka))
                        temp.append(bangla_over_time_payable_taka)
                        attendance_bonus_amount=salary.attendance_bonus_amount
                        bangla_attendance_bonus_amount=bangla.convert_english_digit_to_bangla_digit(int(attendance_bonus_amount))
                        temp.append(bangla_attendance_bonus_amount)

                        payable_taka = salary.gross_salary+salary.arrear_amount - (salary.absent_penalty_amount+salary.ml_amount)
                        ot_payable_taka = 0.0
                        night_tiffin=  salary.night_bill + salary.tiffin_bill
                        if salary.employee.over_time == 'Eligible':
                            ot_payable_taka = (salary.over_time_hours * salary.over_time_rate)
                        late_amount=0
                        if salary.late_count == True:
                            late_amount=salary.late_penalty_amount+salary.before_penalty_amount
                        total_salary=((payable_taka + ot_payable_taka + salary.attendance_bonus_amount + night_tiffin) - salary.tax-late_amount)
                        bangla_total_salary=bangla.convert_english_digit_to_bangla_digit(int(total_salary))
                        temp.append(bangla_total_salary)
                        absent_penalty_amount=salary.absent_penalty_amount+late_amount
                        bangla_absent_penalty_amount=bangla.convert_english_digit_to_bangla_digit(int(absent_penalty_amount))
                        temp.append(bangla_absent_penalty_amount)
                        line=salary.employee.working_place
                        temp.append(line)
                        rocket=salary.employee.rocket_number
                        if rocket:
                            bangla_rocket=rocket
                        else:
                            bangla_rocket='N/A'
                        temp.append(bangla_rocket)

                        bank=salary.employee.bank_ac
                        if bank:                         
                            bangla_bank=bank
                        else:
                            bangla_bank='N/A'
                        temp.append(bangla_bank)

                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary.employee.id,month=month,year=year,branch__id=branch_id.id)
                            increments_amount=increments.increment_amount
                        except:
                            pass
                        increment_bangla=bangla.convert_english_digit_to_bangla_digit(int(increments_amount))
                        temp.append(increment_bangla)
                        payslip_temp.append(temp)
                    
                    
                    context = {'form': form,'date_form':date_form,'payslip_temp':payslip_temp,'month_format':month_format}
                    return render(request, 'report_app/payslip/index.html',context)
            elif request.user.user_type == 'Branch':
                date_form = payslip_report_forms.YearMonthWiseForm(request.POST)
                branch_admin_form = payslip_report_forms.BranchAdminSearchLineWiseForms(request.POST)
                branch_admin_form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id) 
                branch_admin_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                if date_form.is_valid() and branch_admin_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    # print(department_id)
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department=branch_admin_form.cleaned_data['department']
                    workplace = branch_admin_form.cleaned_data['work_place']
                    print(department)
                    designation=branch_admin_form.cleaned_data['designation']
                    month_format=date(int(year), int(month), 1).strftime('%b-%y')
                    print(workplace)
                    # if len(workplace) == 0:
                    if department is None and designation is None and workplace is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year).order_by('employee__department').order_by('employee__employee_code')
                    elif department is not None and designation is None and workplace is None :
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department.id).order_by('employee__department').order_by('employee__employee_code')
                    elif department is not None and designation is not None and workplace is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department.id,designation__id=designation.id).order_by('employee__department').order_by('employee__employee_code')
                    elif department is None and designation is  None and workplace is not None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch_id.id,month=month,year=year,employee__working_place__id=workplace.id).order_by('employee__department').order_by('employee__employee_code')
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    payslip_temp=[]
                    for salary in salary_sheets:
                        salary.night_bill
                        temp=[]
                        temp.append(salary.employee.name_en)
                        
                        temp.append(salary.employee.employee_code)
                        # print(salary.designation.name_bn)
                        temp.append(salary.designation.name_bn)
                        
                        total_day=salary.total_working_day+salary.weekly_holiday+salary.general_holiday
                        bangla_total_day=bangla.convert_english_digit_to_bangla_digit(int(total_day))
                        temp.append(bangla_total_day)
                        grade=salary.employee.grade
                        if grade:
                            # bangla_grade = bangla.convert_english_digit_to_bangla_digit(int(grade))
                            # print(bangla_grade)
                            bangla_grade = grade
                            temp.append(bangla_grade)
                        else:
                            temp.append(grade)
                        basic=salary.basic
                        bangla_basic=bangla.convert_english_digit_to_bangla_digit(int(basic))
                        temp.append(bangla_basic)
                        HR=salary.house_rent
                        bangla_HR=bangla.convert_english_digit_to_bangla_digit(int(HR))
                        temp.append(bangla_HR)
                        food=salary.food
                        bangla_food=bangla.convert_english_digit_to_bangla_digit(int(food))
                        temp.append(bangla_food)
                        conveyance=salary.conveyance
                        bangla_conveyance=bangla.convert_english_digit_to_bangla_digit(int(conveyance))
                        temp.append(bangla_conveyance)
                        medical=salary.medical
                        bangla_medical=bangla.convert_english_digit_to_bangla_digit(int(medical))
                        temp.append(bangla_medical)
                        gross_salary=salary.gross_salary
                        bangla_gross_salary=bangla.convert_english_digit_to_bangla_digit(int(gross_salary))
                        temp.append(bangla_gross_salary)
                        absent_day=salary.absent_day
                        bangla_absent_day=bangla.convert_english_digit_to_bangla_digit(int(absent_day))
                        temp.append(bangla_absent_day)
                        total_present_day=salary.total_present_day
                        bangla_total_present_day=bangla.convert_english_digit_to_bangla_digit(int(total_present_day))
                        temp.append(bangla_total_present_day)
                        if salary.employee.over_time == 'Eligible':
                            over_time_hours=salary.over_time_hours
                        else:
                            over_time_hours=0
                        bangla_over_time_hours=bangla.convert_english_digit_to_bangla_digit(over_time_hours)
                        temp.append(bangla_over_time_hours)
                        over_time_rate=round(salary.over_time_rate,2)
                        bangla_over_time_rate=bangla.convert_english_digit_to_bangla_digit(over_time_rate)
                        temp.append(bangla_over_time_rate)
                        over_time_payable_taka=salary.over_time_payable_taka
                        
                        bangla_over_time_payable_taka=bangla.convert_english_digit_to_bangla_digit(int(over_time_payable_taka))
                        temp.append(bangla_over_time_payable_taka)
                        attendance_bonus_amount=salary.attendance_bonus_amount
                        bangla_attendance_bonus_amount=bangla.convert_english_digit_to_bangla_digit(int(attendance_bonus_amount))
                        temp.append(bangla_attendance_bonus_amount)

                        payable_taka = salary.gross_salary+salary.arrear_amount - (salary.absent_penalty_amount+salary.ml_amount)
                        ot_payable_taka = 0.0
                        night_tiffin=  salary.night_bill + salary.tiffin_bill
                        late_amount=0
                        if salary.late_count == True:
                            late_amount=salary.late_penalty_amount+salary.before_penalty_amount
                        if salary.employee.over_time == 'Eligible':
                            ot_payable_taka = math.floor(salary.over_time_payable_taka)
                        total_salary=((payable_taka + ot_payable_taka + attendance_bonus_amount) - salary.tax-late_amount)
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch_id.id, year=year, month=month,employee__id=salary.employee.id,salary_mode=True)
                            
                        except:
                            el=None
                        if el:
                            el_amount=round(el.payable_amount)
                        else:
                            el_amount=0
                        bangla_total_salary=bangla.convert_english_digit_to_bangla_digit(int(total_salary + el_amount + night_tiffin ))
                        temp.append(bangla_total_salary)
                        absent_penalty_amount=salary.absent_penalty_amount+late_amount
                        bangla_absent_penalty_amount=bangla.convert_english_digit_to_bangla_digit(int(absent_penalty_amount))
                        temp.append(bangla_absent_penalty_amount)
                        line=salary.employee.working_place
                        temp.append(line)
                        rocket=salary.employee.rocket_number
                        if rocket:
                            bangla_rocket=rocket
                        else:
                            bangla_rocket='N/A'
                        temp.append(bangla_rocket)

                        bank=salary.employee.bank_ac
                        if bank:                         
                            bangla_bank=bank
                        else:
                            bangla_bank='N/A'
                        temp.append(bangla_bank)

                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary.employee.id,month=month,year=year,branch__id=branch_id.id)
                            increments_amount=increments.increment_amount
                        except:
                            pass
                        increment_bangla=bangla.convert_english_digit_to_bangla_digit(int(increments_amount))
                        temp.append(increment_bangla)
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch_id.id, year=year, month=month,employee__id=salary.employee.id,salary_mode=True)
                            
                        except:
                            el=None
                        if el:
                            el_amount=round(el.payable_amount)
                        else:
                            el_amount=0
                        temp.append(bangla.convert_english_digit_to_bangla_digit(int(el_amount)))
                        if salary.employee.over_time == 'Eligible':
                            over_time_hours=salary.total_over_time_hours
                        else:
                            over_time_hours=0
                        # print(salary.employee.employee_code,over_time_hours)
                        bangla_over_time_hours=bangla.convert_english_digit_to_bangla_digit(over_time_hours)
                        temp.append(bangla_over_time_hours)
                        payslip_temp.append(temp)
                    context = {'date_form':date_form,'payslip_temp':payslip_temp,'month_format':month_format,'branch_admin_form':branch_admin_form,'company_info':company_info,"month_num_days" : bangla.convert_english_digit_to_bangla_digit(monthrange(int(year), int(month))[1]),'user_permission_list':user_permission_list}
                    return render(request, 'report_app/payslip/index.html',context)

        else:                       
            if request.user.is_superuser==True:
                form = payslip_report_forms.SuperUserSearchLineWiseForms()
                date_form = payslip_report_forms.YearMonthWiseForm()
                # print(date_form)
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = payslip_report_forms.MotherAdminSearchLineWiseForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form = payslip_report_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = payslip_report_forms.SisterAdminSearchLineWiseForms()
               
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form = payslip_report_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                date_form = payslip_report_forms.YearMonthWiseForm()
                branch_admin_form = payslip_report_forms.BranchAdminSearchLineWiseForms()
                branch_admin_form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                branch_admin_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                context = {'date_form':date_form,'branch_admin_form':branch_admin_form,'user_permission_list':user_permission_list}
        if request.user.user_type == 'Branch':
            context = {'date_form':date_form,'branch_admin_form':branch_admin_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'report_app/payslip/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')