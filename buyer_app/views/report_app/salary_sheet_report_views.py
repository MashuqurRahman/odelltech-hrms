import datetime
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from report_app.forms import global_forms
from payroll_app.models import payroll_models,el_payment_models
from mother_organization_app.models import branch_models, sister_organization_models
from hr_app.models import employee_models, movement_models, department_models,working_place_models
from buyer_app.views.report_app import global_function
from permission_app.views import permission_function
import math

@login_required
def salary_sheet_report_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            # work_place_form = global_forms.SlarayWorkSpaceSeacrhForms()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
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
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                # work_place_form = global_forms.SlarayWorkSpaceSeacrhForms(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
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
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                workplace = search_form.cleaned_data['work_place']
                
                if branch is not None and department is not None and designation is not None and workplace is None:
                   
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month).order_by('-id')
                    print('salary_sheets',salary_sheets)
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el=0
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        late_amount=0
                        if salary_sheet.late_count == True:
                            late_amount=salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount

                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount+salary_sheet.ml_amount+late_amount)

                        print('emp',salary_sheet.employee)
                        employee = salary_sheet.employee
                        total_basic+=salary_sheet.basic
                        total_hr+=salary_sheet.house_rent
                        total_food+=salary_sheet.food
                        total_medical+=salary_sheet.medical
                        total_conveyance+=salary_sheet.conveyance
                        total_gross+=salary_sheet.gross_salary
                        over_time_payable_taka = 0.0
                        total_attendance_bonus = 0
                        over_time_hours=0
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            print('ot',employee,over_time_hours)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary':  math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp +salary_sheet.attendance_bonus_amount + el_amount),
                            'over_time_hours':over_time_hours,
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
                        'total_el':total_el,
                        'total_payable':total_payable + math.floor(total_attendance_bonus) ,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                
                elif branch is not None and department is not None and designation == None and workplace is None:
                   
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month).order_by('-id')
                
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el=0
                    salary_sheet_list = []
                    total_attendance_bonus = 0

                    for salary_sheet in salary_sheets:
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
    
                        over_time_payable_taka = 0.0
                        over_time_hours=0
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'el_amount':el_amount,
                            'el_balance':el_balance,
                            'total_el_balance':total_el_balance,
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp + salary_sheet.attendance_bonus_amount + el_amount),
                            'over_time_hours':over_time_hours,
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
                        'total_el':total_el,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus)+total_el,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                
                elif branch is not None and department is None and designation is None and workplace is None:
                   
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month).order_by('-id')
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el=0
                    salary_sheet_list = []
                    total_attendance_bonus = 0
                    for salary_sheet in salary_sheets:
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
                        
                        over_time_payable_taka = 0.0
                        over_time_hours=0
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp + salary_sheet.attendance_bonus_amount + el_amount),
                            'over_time_hours':over_time_hours,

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
                        'total_el':total_el,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus)+total_el,
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                elif branch is not None and department is None and designation is None and workplace is not None:
                   
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month,employee__working_place__id=workplace.id).order_by('department','employee__employee_code').exclude(employee_type='left')
                    total_payable=0
                    total_basic=0
                    total_hr=0
                    total_food=0
                    total_conveyance=0
                    total_medical=0
                    total_gross=0
                    total_el=0
                    salary_sheet_list = []
                    total_attendance_bonus = 0
                    for salary_sheet in salary_sheets:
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
                        
                        over_time_payable_taka = 0.0
                        over_time_hours=0
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                        total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'over_time_payable_taka':over_time_payable_taka,
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp + salary_sheet.attendance_bonus_amount+el_amount),
                            'over_time_hours':over_time_hours,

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
                        'workplace':workplace,
                        'total_gross':total_gross,
                        'total_el':total_el,
                        'total_payable':math.floor(total_payable) + math.floor(total_attendance_bonus),
                        'total_attendance_bonus' : math.floor(total_attendance_bonus)
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
            
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)

    return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list}) 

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
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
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
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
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
                    sister_organization = branch_models.Branches.objects.get(sister_organization_id__id = request.user.branch.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                workplace = search_form.cleaned_data['work_place']
                
                if branch is not None and department is not None and designation is not None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month, employee_type='left').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_attendance_bonus=0
                    total_el=0
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                            total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'over_time_payable_taka':math.floor(over_time_payable_taka),
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp ),
                            'over_time_hours':over_time_hours,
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
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                
                elif branch is not None and department is not None and designation is None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month, employee_type='left').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_attendance_bonus=0
                    total_el=0
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                            total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp),
                            'over_time_hours':over_time_hours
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
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                
                
                elif branch is not None and department is None and designation is None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month, employee_type='left').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_attendance_bonus=0
                    total_el=0
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                            total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp ),
                            'over_time_hours':over_time_hours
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
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                elif branch is not None and department is None and designation is None and workplace is not None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month, employee_type='left',employee__working_place__id=workplace.id).order_by('department','employee__employee_code')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_attendance_bonus=0
                    total_el=0
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                            total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp ),
                            'over_time_hours':over_time_hours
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
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                
            
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'user_permission_list': user_permission_list,
        }
        return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)

    return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list}) 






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
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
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
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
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
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                workplace = search_form.cleaned_data['work_place']
                
                if branch is not None and department is not None and designation is not None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month, employee_type='new employee').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_attendance_bonus=0
                    total_el=0
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                            total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp),
                            'over_time_hours':over_time_hours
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
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                
                elif branch is not None and department is not None and designation is None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month, employee_type='new employee').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_attendance_bonus=0
                    total_el=0
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                            total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp ),
                            'over_time_hours':over_time_hours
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
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                
                
                elif branch is not None and department is None and designation is None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month, employee_type='new employee').order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_attendance_bonus=0
                    total_el=0
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                            total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp ),
                            'over_time_hours':over_time_hours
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
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                elif branch is not None and department is None and designation is None and workplace is not None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month, employee_type='new employee',employee__working_place__id=workplace.id).order_by('-id')
                    
                    salary_sheet_list = []
                    total_payable=0
                    total_attendance_bonus=0
                    total_el=0
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.gross_salary+salary_sheet.arrear_amount - (salary_sheet.absent_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        over_time_hours=0
                        if employee.over_time == 'Eligible':
                            over_time_hours=global_function.tow_hour_single_employee_salary_parameters(employee,month,year)
                            over_time_payable_taka = math.floor(over_time_hours * salary_sheet.over_time_rate)
                            total_payable+=(payable_taka + over_time_payable_taka) - salary_sheet.stamp 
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
                            'total_salary': math.floor((payable_taka + over_time_payable_taka) - salary_sheet.stamp ),
                            'over_time_hours':over_time_hours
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
                        'user_permission_list': user_permission_list
                    }
                    return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)
                
            
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'user_permission_list': user_permission_list,
        }
        return render(request,'buyer_app/report_app/payroll_report/salary_sheet_report_index.html', context)

    return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list}) 





@login_required
def actual_salary_sheet_report_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'actual_salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSearchForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            work_place_form = global_forms.WorkSpaceSeacrhForms()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSearchForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            work_place_form = global_forms.WorkSpaceSeacrhForms()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            search_form = global_forms.BranchAdminSearchForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            work_place_form = global_forms.WorkSpaceSeacrhForms()
            
        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
            work_place_form = global_forms.WorkSpaceSeacrhForms()
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                work_place_form = global_forms.WorkSpaceSeacrhForms(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                work_place_form = global_forms.WorkSpaceSeacrhForms(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                work_place_form = global_forms.WorkSpaceSeacrhForms(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchForms(request.POST)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                work_place_form = global_forms.WorkSpaceSeacrhForms(request.POST)
                
            if year_month_wise_form.is_valid() and search_form.is_valid() and work_place_form.is_valid():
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
                work_place = work_place_form.cleaned_data['work_place']
                
                if branch is not None and department is not None and designation is not None:
                    if work_place is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month).order_by('-id')
                    else:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month, work_place__icontains = work_place).order_by('-id')
                    
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        if salary_sheet.late_count == True:  
                            payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount)
                        else:
                            payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.before_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka = math.floor(int(salary_sheet.over_time_hours) * salary_sheet.over_time_rate)
                        if salary_sheet.late_count == True:  
                            salary_sheets = {
                                'gross': salary_sheet.gross_salary,
                                'basic': salary_sheet.basic,
                                'work_place' :salary_sheet.work_place,
                                'absent_penalty_amount': salary_sheet.absent_penalty_amount,
                                'late_penalty_amount': salary_sheet.late_penalty_amount,
                                'salary_sheet':salary_sheet,
                                'over_time_payable_taka':over_time_payable_taka,
                                'attendance_bonus':salary_sheet.attendance_bonus_amount,
                                'stamp': salary_sheet.stamp,
                                'total_salary': math.floor(salary_sheet.gross_salary-salary_sheet.absent_penalty_amount+over_time_payable_taka+salary_sheet.attendance_bonus_amount-salary_sheet.stamp - salary_sheet.late_penalty_amount)
                            }
                            salary_sheet_list.append(salary_sheets)
                        else:
                            salary_sheets = {
                                'gross': salary_sheet.gross_salary,
                                'basic': salary_sheet.basic,
                                'work_place' :salary_sheet.work_place,
                                'absent_penalty_amount': salary_sheet.absent_penalty_amount,
                                'late_penalty_amount': 0.0,
                                'salary_sheet':salary_sheet,
                                'over_time_payable_taka':math.floor(over_time_payable_taka),
                                'attendance_bonus':salary_sheet.attendance_bonus_amount,
                                'stamp': salary_sheet.stamp,
                                'total_salary': math.floor(salary_sheet.gross_salary-salary_sheet.absent_penalty_amount+over_time_payable_taka+salary_sheet.attendance_bonus_amount-salary_sheet.stamp)
                            }
                            
                            salary_sheet_list.append(salary_sheets)
                        
                        
                        
                    context = {
                        'search_form': search_form,
                        'work_place_form': work_place_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'report_app/payroll_report/actual_salary_sheet_report_index.html', context)
                
                if branch is not None and department is not None and designation == None:
                    if work_place is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month).order_by('-id')
                    else:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month, work_place__icontains=work_place).order_by('-id')
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                        if salary_sheet.late_count == True:  
                            payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.late_penalty_amount+salary_sheet.before_penalty_amount)
                        else:
                            payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.before_penalty_amount)
                        
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka =math.floor( int(salary_sheet.over_time_hours) * salary_sheet.over_time_rate)
                        if salary_sheet.late_count == True:  
                            salary_sheets = {
                                'gross': salary_sheet.gross_salary,
                                'basic': salary_sheet.basic,
                                'work_place' :salary_sheet.work_place,
                                'absent_penalty_amount': salary_sheet.absent_penalty_amount,
                                'late_penalty_amount': salary_sheet.late_penalty_amount,
                                'salary_sheet':salary_sheet,
                                'over_time_payable_taka':math.floor(over_time_payable_taka),
                                'attendance_bonus':salary_sheet.attendance_bonus_amount,
                                'stamp': salary_sheet.stamp,
                                'total_salary': math.floor(salary_sheet.gross_salary-salary_sheet.absent_penalty_amount+over_time_payable_taka+salary_sheet.attendance_bonus_amount-salary_sheet.stamp - salary_sheet.late_penalty_amount )
                            }
                            salary_sheet_list.append(salary_sheets)
                        else:
                            salary_sheets = {
                                'gross': salary_sheet.gross_salary,
                                'basic': salary_sheet.basic,
                                'work_place' :salary_sheet.work_place,
                                'absent_penalty_amount': salary_sheet.absent_penalty_amount,
                                'late_penalty_amount': 0.0,
                                'salary_sheet':salary_sheet,
                                'over_time_payable_taka':math.floor(over_time_payable_taka),
                                'attendance_bonus':salary_sheet.attendance_bonus_amount,
                                'stamp': salary_sheet.stamp,
                                'total_salary': math.floor(salary_sheet.gross_salary-salary_sheet.absent_penalty_amount+over_time_payable_taka+salary_sheet.attendance_bonus_amount-salary_sheet.stamp) 
                            }
                            salary_sheet_list.append(salary_sheets)
                        
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'work_place_form': work_place_form,
                        'year_month_wise_form': year_month_wise_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'report_app/payroll_report/actual_salary_sheet_report_index.html', context)
                
                if branch is not None and department is None and designation is None:
                    # print('asdji')
                    if work_place is None:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id,year=year, month=month)
                    else:
                        salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id,year=year, month=month)
                    salary_sheet_list = []
                    
                    for salary_sheet in salary_sheets:
                       
                        if salary_sheet.late_count == True:  
                            # print('salary_sheet.gross_salary',salary_sheet.gross_salary)
                            # print('salary_sheet.absent_penalty_amount',salary_sheet.absent_penalty_amount)
                            # print('salary_sheet.late_penalty_amount',salary_sheet.late_penalty_amount)
                            # print('salary_sheet.before_penalty_amount',salary_sheet.before_penalty_amount)
                            payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.late_penalty_amount)
                            # print('payable_taka',payable_taka)
                        else:
                            payable_taka = salary_sheet.gross_salary - (salary_sheet.absent_penalty_amount+salary_sheet.before_penalty_amount)
                            
                        employee = salary_sheet.employee
    
                        over_time_payable_taka = 0.0
                        
                        if employee.over_time == 'Eligible':
                            over_time_payable_taka =math.floor( int(salary_sheet.over_time_hours) * salary_sheet.over_time_rate)
                        if salary_sheet.late_count == True:  
                            salary_sheets = {
                                'gross': salary_sheet.gross_salary,
                                'basic': salary_sheet.basic,
                                'work_place' :salary_sheet.work_place,
                                'absent_penalty_amount': salary_sheet.absent_penalty_amount,
                                'late_penalty_amount': salary_sheet.late_penalty_amount,
                                'salary_sheet':salary_sheet,
                                'over_time_payable_taka':over_time_payable_taka,
                                'attendance_bonus':salary_sheet.attendance_bonus_amount,
                                'stamp': salary_sheet.stamp,
                                'total_salary': math.floor(salary_sheet.gross_salary-salary_sheet.absent_penalty_amount+over_time_payable_taka+salary_sheet.attendance_bonus_amount-salary_sheet.stamp - salary_sheet.late_penalty_amount)
                            }
                            salary_sheet_list.append(salary_sheets)
                        else:
                            salary_sheets = {
                                'gross': salary_sheet.gross_salary,
                                'basic': salary_sheet.basic,
                                'work_place' :salary_sheet.work_place,
                                'absent_penalty_amount': salary_sheet.absent_penalty_amount,
                                'late_penalty_amount': 0.0,
                                'salary_sheet':salary_sheet,
                                'over_time_payable_taka':math.floor(over_time_payable_taka),
                                'attendance_bonus':salary_sheet.attendance_bonus_amount,
                                'stamp': salary_sheet.stamp,
                                'total_salary': math.floor(salary_sheet.gross_salary-salary_sheet.absent_penalty_amount+over_time_payable_taka+salary_sheet.attendance_bonus_amount-salary_sheet.stamp )
                            }
                            salary_sheet_list.append(salary_sheets)
                            if employee.employee_code == "100428":
                                print("Total Salary :",salary_sheets['total_salary'])

                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'work_place_form': work_place_form,
                        'sister_organization': sister_organization,
                        'branch': branch,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'report_app/payroll_report/actual_salary_sheet_report_index.html', context)
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'work_place_form': work_place_form,
            'user_permission_list': user_permission_list,
        }
        return render(request,'report_app/payroll_report/actual_salary_sheet_report_index.html', context)
    return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list}) 