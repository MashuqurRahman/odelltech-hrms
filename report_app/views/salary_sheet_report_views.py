import datetime
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..forms import global_forms
from payroll_app.models import payroll_models,increment_models,advance_salary_models,personal_loan_models,el_payment_models
from mother_organization_app.models import branch_models, sister_organization_models
from hr_app.models import employee_models, movement_models, department_models,working_place_models
from . import global_function
from permission_app.views import permission_function
import math

@login_required
def salary_sheet_report_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                #work_place_form = global_forms.SlarayWorkSpaceSeacrhForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if year_month_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                workplace = search_form.cleaned_data['work_place']
                # print('workplace',workplace)
                if branch is not None and department is not None and designation is not None and workplace is None:
                    
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month).order_by('-id').exclude(employee_type='left')
             
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_tax=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el=0
                    total_attendance_bonus = 0
                    total_deduct=0
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        
                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary_sheet.employee.id,month=month,year=year)
                            increments_amount=increments.increment_amount
                        except:
                            pass
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount)
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        total_deduct+=salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount
                        total_tax +=salary_sheet.tax 
                        over_time_payable_taka = 0.0
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=(payable_taka + over_time_payable_taka +salary_sheet.night_bill + salary_sheet.tiffin_bill) - salary_sheet.tax
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
                            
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
                        total_el +=el_amount
                        
                        salary_sheets = {
                            'payable_taka': payable_taka,
                            'salary_sheet':salary_sheet,
                            'increments_amount':increments_amount,
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary':  math.floor((payable_taka + over_time_payable_taka + el_amount) - salary_sheet.tax +salary_sheet.attendance_bonus_amount+salary_sheet.night_bill + salary_sheet.tiffin_bill)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                    # print('total_payable',total_payable)  
                    # print('total_basic',total_basic)  
                    # print('total_hr',total_hr)  
                    # print('total_food',total_food)
                    # print('total_medical',total_medical)
                    # print('total_conveyance',total_conveyance)
                    # print('total_gross',total_gross)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_tax':total_tax,
                        # 'total_el':total_el,
                        'total_deduct':total_deduct,
                        'total_payable':total_payable + math.floor(total_attendance_bonus)+ total_el  ,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'report_app/payroll_report/salary_sheet_report_index.html', context)
                
                elif branch is not None and department is not None and designation == None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month).order_by('-id').exclude(employee_type='left')
   
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_tax=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el=0
                    total_deduct=0
                    salary_sheet_list = []
                    total_attendance_bonus = 0

                    for salary_sheet in salary_sheets:
                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary_sheet.employee.id,month=month,year=year)
                            increments_amount=increments.increment_amount
                        except:
                            pass
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount)
                        
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_deduct+=salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        total_tax +=salary_sheet.tax
    
                        over_time_payable_taka = 0.0
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=(payable_taka + over_time_payable_taka + salary_sheet.night_bill + salary_sheet.tiffin_bill) - salary_sheet.tax
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
                            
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
                        total_el +=el_amount

                        salary_sheets = {
                            'payable_taka': payable_taka,
                            'salary_sheet':salary_sheet,
                            'increments_amount':increments_amount,
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'over_time_payable_taka':over_time_payable_taka,
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'total_salary':  math.floor((payable_taka + over_time_payable_taka + el_amount) - salary_sheet.tax +salary_sheet.attendance_bonus_amount+salary_sheet.night_bill + salary_sheet.tiffin_bill)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_deduct':total_deduct,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_tax':total_tax,
                        'total_el':total_el,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus)+total_el ,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'report_app/payroll_report/salary_sheet_report_index.html', context)
                
                elif branch is not None and department is None and designation is None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month).order_by('-id').exclude(employee_type='left')
                   
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el =0
                    total_deduct=0
                    total_tax=0
                    salary_sheet_list = []
                    total_attendance_bonus = 0
                    for salary_sheet in salary_sheets:
                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary_sheet.employee.id,month=month,year=year)
                            increments_amount=increments.increment_amount
                        except:
                            pass

                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount)
                        
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_deduct+=salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        total_tax +=salary_sheet.tax
                        over_time_payable_taka = 0.0
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=math.floor(payable_taka + over_time_payable_taka + salary_sheet.night_bill + salary_sheet.tiffin_bill) - salary_sheet.tax
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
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
                        total_el +=el_amount

                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'increments_amount':increments_amount,
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'over_time_payable_taka':over_time_payable_taka,
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'total_salary':  math.floor((payable_taka + over_time_payable_taka + el_amount) - salary_sheet.tax+salary_sheet.attendance_bonus_amount+salary_sheet.night_bill + salary_sheet.tiffin_bill)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_deduct':total_deduct,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_tax':total_tax,
                        'total_el':total_el,
                        'total_gross':total_gross,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus) + total_el ,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'report_app/payroll_report/salary_sheet_report_index.html', context)
                elif branch is not None and department is None and designation is None and workplace is not None:
                    workplace= working_place_models.WorkingPlace.objects.get(id=workplace.id)
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month,employee__working_place__id=workplace.id).order_by('department','employee__employee_code').exclude(employee_type='left')
                   
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_tax=0
                    total_gross=0
                    total_deduct=0
                    total_el =0
                    salary_sheet_list = []
                    total_attendance_bonus = 0
                    for salary_sheet in salary_sheets:
                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary_sheet.employee.id,month=month,year=year)
                            increments_amount=increments.increment_amount
                        except:
                            pass
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount)
                        
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_deduct+=salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        
                        over_time_payable_taka = 0.0

                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.tax
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount

                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
                            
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
                        total_el +=el_amount

                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'increments_amount':increments_amount,
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary':  math.floor((payable_taka + over_time_payable_taka + el_amount) - salary_sheet.tax +salary_sheet.attendance_bonus_amount+salary_sheet.night_bill + salary_sheet.tiffin_bill)

                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_deduct':total_deduct,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_el':total_el,
                        'total_tax':total_tax,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus) + total_el ,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus),
                        'workplace':workplace,
                    }
                    return render(request,'report_app/payroll_report/salary_sheet_report_index.html', context)
            
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'report_app/payroll_report/salary_sheet_report_index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 

@login_required
def leftee_salary_sheet_report_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSearchForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSearchForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            search_form = global_forms.BranchAdminSearchForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchForms(request.POST)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if year_month_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = request.user.sister_organization_id
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                
                if branch is not None and department is not None and designation is not None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month, employee_type='left').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el =0
                    total_attendance_bonus=0
                    for salary_sheet in salary_sheets:
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+late_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor((salary_sheet.over_time_hours * salary_sheet.over_time_rate))                       
                        total_payable+=(payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax-late_amount
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
                            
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
                        total_el +=el_amount
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary': math.floor((payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization':sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_el':total_el,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus),
                        'total_attendance_bonus' : math.floor(total_attendance_bonus),
                    }
                    return render(request,'report_app/payroll_report/leefte_new_employee/salary_sheet_report_index.html', context)
                
                if branch is not None and department is not None and designation is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month, employee_type='left').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el =0
                    total_attendance_bonus=0
                    for salary_sheet in salary_sheets:
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+late_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor((salary_sheet.over_time_hours * salary_sheet.over_time_rate))
                        total_payable+=(payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
                            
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
                        total_el +=el_amount
                 
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'total_salary': math.floor((payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax) 
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization':sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_el':total_el,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus),
                        'total_attendance_bonus' : math.floor(total_attendance_bonus),
                    }
                    return render(request,'report_app/payroll_report/leefte_new_employee/salary_sheet_report_index.html', context)
                
                
                if branch is not None and department is None and designation is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month, employee_type='left').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el =0
                    total_attendance_bonus=0
                    for salary_sheet in salary_sheets:
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+late_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary  
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor((salary_sheet.over_time_hours * salary_sheet.over_time_rate))
                        total_payable+=(payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
                            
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
                        total_el +=el_amount

                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'salary_sheet':salary_sheet,
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary': math.floor((payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization':sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_el':total_el,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus),
                        'total_attendance_bonus' : math.floor(total_attendance_bonus),
                    }
                    return render(request,'report_app/payroll_report/leefte_new_employee/salary_sheet_report_index.html', context)
                
            
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'user_permission_list': user_permission_list,
        }
        return render(request,'report_app/payroll_report/leefte_new_employee/salary_sheet_report_index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 






@login_required
def new_employee_salary_sheet_report_views(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSearchForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSearchForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            search_form = global_forms.BranchAdminSearchForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchForms(request.POST)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if year_month_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = branch_models.Branches.objects.filter(sister_organization_id__id = request.user.branch.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                
                if branch is not None and department is not None and designation is not None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month, employee_type='new employee').order_by('-id')
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el =0
                    total_deduct=0
                    total_attendance_bonus=0
                    total_salary=0
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+late_amount)
                        
                        employee = salary_sheet.employee
                        over_time_payable_taka = 0.0
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        over_time_payable_taka = 0.0
                        total_deduct+=salary_sheet.absent_penalty_amount+late_amount
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours* salary_sheet.over_time_rate)
                        total_salary+=math.floor((payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,

                            'total_salary': math.floor((payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_deduct':total_deduct,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_el':total_el,
                        'total_salary':total_salary,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'report_app/payroll_report/leefte_new_employee/salary_sheet_report_index.html', context)
                
                if branch is not None and department is not None and designation is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month, employee_type='new employee').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el =0
                    total_deduct=0
                    total_attendance_bonus=0
                    total_salary=0
                    for salary_sheet in salary_sheets:
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+late_amount)
                        
                        employee = salary_sheet.employee
                        over_time_payable_taka = 0.0
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                      
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        total_salary+=math.floor((payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'total_salary': math.floor((payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax )
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_deduct':total_deduct,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_el':total_el,
                        'total_salary':total_salary,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'report_app/payroll_report/leefte_new_employee/salary_sheet_report_index.html', context)
                
                
                if branch is not None and department is None and designation is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month, employee_type='new employee').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el =0
                    total_deduct=0
                    total_attendance_bonus=0
                    total_salary=0
                    for salary_sheet in salary_sheets:
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+late_amount)
                        
                        employee = salary_sheet.employee
                        over_time_payable_taka = 0.0
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                     
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        total_salary+=math.floor((payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax)
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'total_salary': math.floor((payable_taka + over_time_payable_taka + salary_sheet.night_bill+ salary_sheet.tiffin_bill ) - salary_sheet.tax)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_deduct':total_deduct,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_el':total_el,
                        'total_salary':total_salary,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'report_app/payroll_report/leefte_new_employee/salary_sheet_report_index.html', context)
                
            
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'user_permission_list': user_permission_list,
        }
        return render(request,'report_app/payroll_report/leefte_new_employee/salary_sheet_report_index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 





@login_required
def actual_salary_sheet_report_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'actual_salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            work_place_form = global_forms.WorkSpaceSeacrhForms()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
         
            
        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                work_place_form = global_forms.WorkSpaceSeacrhForms(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                work_place_form = global_forms.WorkSpaceSeacrhForms(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchForms(request.POST)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                work_place_form = global_forms.WorkSpaceSeacrhForms(request.POST)
                
            if year_month_wise_form.is_valid() and search_form.is_valid() :
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                work_place = search_form.cleaned_data['work_place']
                
                if branch is not None and department is not None and designation is not None:
                    if work_place:
                        employee_list=payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month,working_place=work_place).order_by('employee__employee_code')
                    else:
                        employee_list=payroll_models.SalarySheets.objects.filter(designation__id=designation.id,month=month,year=year).order_by('employee__employee_code')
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
                        lunch_bill_amount=employee.lunch_bill
                        if employee.lunch_bill is None:
                            lunch_bill_amount=0
                        late_amount=0
                        if employee.late_count == True:  
                            late_amount=employee.late_penalty_amount+employee.before_penalty_amount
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
                        
                    context = {
                        'search_form': search_form,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                        'bank_salary_list':bank_salary_list,
                        'department_temp':department_temp,
                        'grant_total':grant_total
                    }
                    return render(request,'report_app/payroll_report/actual_salary_sheet_report_index.html', context)
                
                if branch is not None and department is not None and designation == None:
                    if work_place:
                        employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,working_place=work_place).order_by('employee__employee_code')
                    else:
                        employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).order_by('employee__employee_code')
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
                        lunch_bill_amount=employee.lunch_bill
                        if employee.lunch_bill is None:
                            lunch_bill_amount=0
                        late_amount=0
                        if employee.late_count == True:  
                            late_amount=employee.late_penalty_amount+employee.before_penalty_amount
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
                        
                    context = {
                        'search_form': search_form,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                        'bank_salary_list':bank_salary_list,
                        'department_temp':department_temp,
                        'grant_total':grant_total
                    }
                    return render(request,'report_app/payroll_report/actual_salary_sheet_report_index.html', context)
                
                if branch is not None and department is None and designation is None:
                    department_list=department_models.Departments.objects.filter(branch__id=branch.id)
                    department_temp=[]
                    grant_total=0
                    for department in department_list:
                        
                        if work_place:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year,working_place=work_place).order_by('employee__employee_code')
                        else:
                            employee_list=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=month,year=year).order_by('employee__employee_code')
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
                            lunch_bill_amount=employee.lunch_bill
                            if employee.lunch_bill is None:
                                lunch_bill_amount=0
                            late_amount=0
                            if employee.late_count == True:  
                                late_amount=employee.late_penalty_amount+employee.before_penalty_amount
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

                    context = {
                        'search_form': search_form,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                        'bank_salary_list':bank_salary_list,
                        'department_temp':department_temp,
                        'grant_total':grant_total
                    }
                    return render(request,'report_app/payroll_report/actual_salary_sheet_report_index.html', context)
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'user_permission_list': user_permission_list,
        }
        return render(request,'report_app/payroll_report/actual_salary_sheet_report_index.html', context)
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 

@login_required
def partial_salary_sheet_report_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            #work_place_form = global_forms.SlarayWorkSpaceSeacrhForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                #work_place_form = global_forms.SlarayWorkSpaceSeacrhForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if year_month_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                workplace = search_form.cleaned_data['work_place']
                print('workplace',workplace)
                if branch is not None and department is not None and designation is not None and workplace is None:
                    
                    salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month).order_by('-id')
             
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        temp_gross=(salary_sheet.gross_salary)/30
                        demo_gross=temp_gross*(salary_sheet.total_working_day+salary_sheet.weekly_holiday+salary_sheet.general_holiday)
                        # demo_gross=temp_gross*(salary_sheet.total_present_day)
                        payable_taka = demo_gross - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        over_time_payable_taka = 0.0
                        total_attendance_bonus = 0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(int(salary_sheet.over_time_hours) * salary_sheet.over_time_rate)
                        # total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
                        total_payable+=math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp)
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        salary_sheets = {
                            'payable_taka': payable_taka,
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary':  math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp +salary_sheet.attendance_bonus_amount)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                    # print('total_payable',total_payable)  
                    # print('total_basic',total_basic)  
                    # print('total_hr',total_hr)  
                    # print('total_food',total_food)
                    # print('total_medical',total_medical)
                    # print('total_conveyance',total_conveyance)
                    # print('total_gross',total_gross)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_payable':total_payable + math.floor(total_attendance_bonus) ,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'report_app/payroll_report/partial_salary_sheet_report_index.html', context)
                
                elif branch is not None and department is not None and designation == None and workplace is None:
                    salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month).order_by('-id')
   
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    salary_sheet_list = []
                    total_attendance_bonus = 0

                    for salary_sheet in salary_sheets:
                        # print('test',salary_sheet.total_working_day , salary_sheet.weekly_holiday , salary_sheet.general_holiday)
                        temp_gross=(salary_sheet.gross_salary)/30
                        demo_gross=temp_gross*(salary_sheet.total_working_day+salary_sheet.weekly_holiday+salary_sheet.general_holiday)
                        # demo_gross=temp_gross*(salary_sheet.total_present_day)
                        payable_taka = demo_gross - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(int(salary_sheet.over_time_hours) * salary_sheet.over_time_rate)
                        # total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
                        total_payable+=math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp)
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        salary_sheets = {
                            'payable_taka': payable_taka,
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp + salary_sheet.attendance_bonus_amount)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus),
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'report_app/payroll_report/partial_salary_sheet_report_index.html', context)
                
                elif branch is not None and department is None and designation is None and workplace is None:
                    
                    salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch__id=branch.id, year=year, month=month).order_by('-id')
                   
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    salary_sheet_list = []
                    total_attendance_bonus = 0
                    for salary_sheet in salary_sheets:
                        temp_gross=(salary_sheet.gross_salary)/30
                        demo_gross=temp_gross*(salary_sheet.total_working_day+salary_sheet.weekly_holiday+salary_sheet.general_holiday)
                        # demo_gross=temp_gross*(salary_sheet.total_present_day)
                        payable_taka = demo_gross - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(int(salary_sheet.over_time_hours) * salary_sheet.over_time_rate)
                        total_payable+=math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp)
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp + salary_sheet.attendance_bonus_amount)

                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus),
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'report_app/payroll_report/partial_salary_sheet_report_index.html', context)
                elif branch is not None and department is None and designation is None and workplace is not None:
                    
                    salary_sheets = payroll_models.PartialSalarySheets.objects.filter(branch__id=branch.id, year=year, month=month,employee__working_place__id=workplace.id).order_by('-id')
                   
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    salary_sheet_list = []
                    total_attendance_bonus = 0
                    for salary_sheet in salary_sheets:
                        temp_gross=(salary_sheet.gross_salary)/30
                        demo_gross=temp_gross*(salary_sheet.total_working_day+salary_sheet.weekly_holiday+salary_sheet.general_holiday)
                        # demo_gross=temp_gross*(salary_sheet.total_present_day)
                        payable_taka = demo_gross - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(int(salary_sheet.over_time_hours) * salary_sheet.over_time_rate)

                        total_payable+=math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp)
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp + salary_sheet.attendance_bonus_amount)

                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus),
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'report_app/payroll_report/partial_salary_sheet_report_index.html', context)
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'report_app/payroll_report/partial_salary_sheet_report_index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 

@login_required
def salary_sheet_create_mode_report_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                #work_place_form = global_forms.SlarayWorkSpaceSeacrhForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if year_month_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                workplace = search_form.cleaned_data['work_place']
                # print('workplace',workplace)
                if branch is not None and department is not None and designation is not None and workplace is None:
                    
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month,punch_status='manual_salary').order_by('-id')
             
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_tax=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el=0
                    total_attendance_bonus = 0
                    total_deduct=0
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        
                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary_sheet.employee.id,month=month,year=year)
                            increments_amount=increments.increment_amount
                        except:
                            pass
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount)
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        total_deduct+=salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount
                        total_tax +=salary_sheet.tax 
                        over_time_payable_taka = 0.0
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=(payable_taka + over_time_payable_taka +salary_sheet.night_bill + salary_sheet.tiffin_bill) - salary_sheet.tax
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
                            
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
                        total_el +=el_amount
                        
                        salary_sheets = {
                            'payable_taka': payable_taka,
                            'salary_sheet':salary_sheet,
                            'increments_amount':increments_amount,
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary':  math.floor((payable_taka + over_time_payable_taka + el_amount) - salary_sheet.tax +salary_sheet.attendance_bonus_amount+salary_sheet.night_bill + salary_sheet.tiffin_bill)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                    # print('total_payable',total_payable)  
                    # print('total_basic',total_basic)  
                    # print('total_hr',total_hr)  
                    # print('total_food',total_food)
                    # print('total_medical',total_medical)
                    # print('total_conveyance',total_conveyance)
                    # print('total_gross',total_gross)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_tax':total_tax,
                        # 'total_el':total_el,
                        'total_deduct':total_deduct,
                        'total_payable':total_payable + math.floor(total_attendance_bonus)+ total_el  ,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'report_app/payroll_report/salary_mode_status.html', context)
                
                elif branch is not None and department is not None and designation == None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month,punch_status='manual_salary').order_by('-id')
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_tax=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el=0
                    total_deduct=0
                    salary_sheet_list = []
                    total_attendance_bonus = 0

                    for salary_sheet in salary_sheets:
                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary_sheet.employee.id,month=month,year=year)
                            increments_amount=increments.increment_amount
                        except:
                            pass
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount)
                        
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_deduct+=salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        total_tax +=salary_sheet.tax
    
                        over_time_payable_taka = 0.0
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=(payable_taka + over_time_payable_taka + salary_sheet.night_bill + salary_sheet.tiffin_bill) - salary_sheet.tax
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
                            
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
                        total_el +=el_amount

                        salary_sheets = {
                            'payable_taka': payable_taka,
                            'salary_sheet':salary_sheet,
                            'increments_amount':increments_amount,
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'over_time_payable_taka':over_time_payable_taka,
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'total_salary':  math.floor((payable_taka + over_time_payable_taka + el_amount) - salary_sheet.tax +salary_sheet.attendance_bonus_amount+salary_sheet.night_bill + salary_sheet.tiffin_bill)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_deduct':total_deduct,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_tax':total_tax,
                        'total_el':total_el,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus)+total_el ,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'report_app/payroll_report/salary_mode_status.html', context)
                
                elif branch is not None and department is None and designation is None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month,punch_status='manual_salary').order_by('-id')
                   
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el =0
                    total_deduct=0
                    total_tax=0
                    salary_sheet_list = []
                    total_attendance_bonus = 0
                    for salary_sheet in salary_sheets:
                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary_sheet.employee.id,month=month,year=year)
                            increments_amount=increments.increment_amount
                        except:
                            pass

                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount)
                        
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_deduct+=salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        total_tax +=salary_sheet.tax
                        over_time_payable_taka = 0.0
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=math.floor(payable_taka + over_time_payable_taka + salary_sheet.night_bill + salary_sheet.tiffin_bill) - salary_sheet.tax
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount
                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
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
                        total_el +=el_amount

                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'increments_amount':increments_amount,
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'over_time_payable_taka':over_time_payable_taka,
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'total_salary':  math.floor((payable_taka + over_time_payable_taka + el_amount) - salary_sheet.tax+salary_sheet.attendance_bonus_amount+salary_sheet.night_bill + salary_sheet.tiffin_bill)
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_deduct':total_deduct,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_tax':total_tax,
                        'total_el':total_el,
                        'total_gross':total_gross,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus) + total_el ,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'report_app/payroll_report/salary_mode_status.html', context)
                elif branch is not None and department is None and designation is None and workplace is not None:
                    workplace= working_place_models.WorkingPlace.objects.get(id=workplace.id)
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month,employee__working_place__id=workplace.id,punch_status='manual_salary').order_by('department','employee__employee_code')
                   
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_tax=0
                    total_gross=0
                    total_deduct=0
                    total_el =0
                    salary_sheet_list = []
                    total_attendance_bonus = 0
                    for salary_sheet in salary_sheets:
                        increments_amount=0
                        try:
                            increments=increment_models.Increments.objects.get(employee__id=salary_sheet.employee.id,month=month,year=year)
                            increments_amount=increments.increment_amount
                        except:
                            pass
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount)
                        
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_deduct+=salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        
                        over_time_payable_taka = 0.0

                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(salary_sheet.over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.tax
                        total_attendance_bonus += salary_sheet.attendance_bonus_amount

                        try:
                            el=el_payment_models.ELPayment.objects.get(branch__id=branch.id, year=year, month=month,employee__id=salary_sheet.employee.id,salary_mode=True)
                            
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
                        total_el +=el_amount

                        salary_sheets = {
                            'payable_taka': math.floor(payable_taka),
                            'salary_sheet':salary_sheet,
                            'increments_amount':increments_amount,
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'deduct':late_amount+salary_sheet.absent_penalty_amount,
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary':  math.floor((payable_taka + over_time_payable_taka + el_amount) - salary_sheet.tax +salary_sheet.attendance_bonus_amount+salary_sheet.night_bill + salary_sheet.tiffin_bill)

                        }
                        
                        salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_basic':total_basic,
                        'total_hr':total_hr,
                        'total_food':total_food,
                        'total_deduct':total_deduct,
                        'total_conveyance':total_conveyance,
                        'total_medical':total_medical,
                        'total_gross':total_gross,
                        'total_el':total_el,
                        'total_tax':total_tax,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus) + total_el ,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus),
                        'workplace':workplace,
                    }
                    return render(request,'report_app/payroll_report/salary_mode_status.html', context)
            
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'report_app/payroll_report/salary_mode_status.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 