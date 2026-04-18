from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from attendance_app.models import attendance_log_models
from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from permission_app.views import permission_function
from datetime import datetime
from permission_app.views import permission_function
from payroll_app.forms import payroll_forms,increment_entry_forms,salary_update_forms
from payroll_app.models import increment_models,payroll_models
from django.http import HttpResponseRedirect
from django.urls import reverse
from report_app.forms import global_forms
import math
from django.forms import modelformset_factory
def salary_update_employee_wise_view(request):
    user_permission_list = permission_function.has_permissions(request)
    notification=global_function.notifications(request)
    if 'salary_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            
            if request.user.is_superuser==True:
                search_form = global_forms.SuperUserSearchSingleEmployeeWiseSalaryForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                if search_form.is_valid() and year_wise_form.is_valid():
                    mother_organization_id = search_form.cleaned_data['mother_organization']
                    sister_organization_id = search_form.cleaned_data['sister_organization']
                    branch_id = search_form.cleaned_data['branch']
                    month=year_wise_form.cleaned_data['month']
                    year=year_wise_form.cleaned_data['year'] 
                    employee_id=search_form.cleaned_data['employee']
                request.session['salary_mother'] = int(mother_organization_id.id)
                request.session['salary_sister'] = int(sister_organization_id.id)
                request.session['salary_branch'] = int(branch_id.id)
                request.session['salary_month'] = int(month)
                request.session['salary_employee'] = int(employee_id.id)
                request.session['salary_year'] = int(year)

                return redirect('salary-update')
            elif request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSingleEmployeeWiseSalaryForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                if search_form.is_valid() and year_wise_form.is_valid():
                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=search_form.cleaned_data['sister_organization']
                    branch_id=search_form.cleaned_data['branch']
                    employee_id=search_form.cleaned_data['employee']
                    month=year_wise_form.cleaned_data['month']

                    year=year_wise_form.cleaned_data['year'] 
               
                # request.session['salary_mother'] = int(mother_organization_id.id)
                # request.session['salary_sister'] = int(sister_organization_id.id)
                request.session['salary_branch'] = int(branch_id.id)
                request.session['salary_employee'] = int(employee_id.id)
                request.session['salary_month'] = int(month)
                request.session['salary_year'] = int(year)
                return redirect('salary-update')
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleEmployeeWiseSalaryForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                if search_form.is_valid() and year_wise_form.is_valid():

                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=request.user.sister_organization
                    branch_id=search_form.cleaned_data['branch']
                    employee_id=search_form.cleaned_data['employee']
                    month=year_wise_form.cleaned_data['month']

                    year=year_wise_form.cleaned_data['year'] 
                request.session['salary_branch'] = int(branch_id.id)
                request.session['salary_month'] = int(month)
                request.session['salary_employee'] = int(employee_id.id)
                request.session['salary_year'] = int(year)
                return redirect('salary-update')
     
            elif request.user.user_type == 'Branch':
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                search_form = global_forms.BranchAdminSingleEmployeeWiseForms(request.POST)
                if year_wise_form.is_valid() and search_form.is_valid():
                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=request.user.sister_organization
                    branch_id=request.user.branch
                    employee_id=search_form.cleaned_data['employee']
                    month=year_wise_form.cleaned_data['month']
                    year=year_wise_form.cleaned_data['year'] 
               
                request.session['salary_mother'] = int(mother_organization_id.id)
                request.session['salary_sister'] = int(sister_organization_id.id)
                request.session['salary_branch'] = int(branch_id.id)
                request.session['salary_employee'] = int(employee_id.id)
                request.session['salary_month'] = int(month)
                request.session['salary_year'] = int(year)
                return redirect('salary-update')
        else:
            if request.user.is_superuser==True:
                search_form = global_forms.SuperUserSearchSingleEmployeeWiseSalaryForms()
                year_wise_form = global_forms.YearMonthWiseForm()
                context = {'search_form': search_form,'year_wise_form':year_wise_form}
            elif request.user.user_type=='Mother_Organization_admin':
                search_form = global_forms.MotherAdminSingleEmployeeWiseSalaryForms()
                year_wise_form = global_forms.YearMonthWiseForm()
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {'search_form': search_form,'year_wise_form': year_wise_form,}
            elif request.user.user_type=='Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleEmployeeWiseSalaryForms()
                search_form.fields['branch'].queryset=branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                year_wise_form = global_forms.YearMonthWiseForm()
                context = {'search_form': search_form,'year_wise_form': year_wise_form,}
            elif request.user.user_type == 'Branch':
                notification=global_function.notifications(request)
                search_form = global_forms.BranchAdminSingleEmployeeWiseForms()
                search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_wise_form = global_forms.YearMonthWiseForm()
                
                context = {'year_wise_form': year_wise_form,'notification':notification,'user_permission_list': user_permission_list}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'search_form': search_form,'year_wise_form': year_wise_form,'notification':notification,'user_permission_list': user_permission_list}
            return render(request, 'payroll/salary_update/employee_wise_update.html', context)
        else:            
            context = {'search_form': search_form,'user_permission_list': user_permission_list,'year_wise_form':year_wise_form}
            return render(request, 'payroll/salary_update/employee_wise_update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required
def salary_update_view(request):
    if request.user.user_type == 'Branch' or request.user.user_type=='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True:
        # mother_organization_id=request.session['salary_mother']
        # sister_organization_id=request.session['salary_sister']
        branch_id=request.session['salary_branch']
        employee_id=request.session['salary_employee']
        month=request.session['salary_month'] 
        year=request.session['salary_year'] 
        try:
            get_salary = payroll_models.SalarySheets.objects.get(employee__id=employee_id,month=month,year=year)
        except:
            messages.error(request, 'Success: This Month No salary')
            return redirect('salary-employee-wise-update')
        
        form = salary_update_forms.BranchAdminSalarySheetUpdateForm(instance=get_salary)
        if request.method == 'POST':
            form = salary_update_forms.BranchAdminSalarySheetUpdateForm(request.POST, instance=get_salary)
            if form.is_valid():
                form = form.save(commit=False)
                payroll_models.DeleteSalarySheets.objects.create(employee=get_salary.employee, department=get_salary.department,designation = get_salary.designation, mother_organization=get_salary.mother_organization, sister_organization = get_salary.sister_organization, branch=get_salary.branch,total_working_day= get_salary.total_working_day,total_present_day = get_salary.total_present_day, weekly_holiday = get_salary.weekly_holiday, general_holiday = get_salary.general_holiday, cl=get_salary.cl, ml=get_salary.ml, ol=get_salary.ol, el=get_salary.el,sl=get_salary.sl, ul=get_salary.ul, basic = get_salary.basic, house_rent = get_salary.house_rent, food = get_salary.food,conveyance=get_salary.conveyance, medical = get_salary.medical , gross_salary = get_salary.gross_salary, absent_day = get_salary.absent_day, over_time_hours = get_salary.over_time_hours, over_time_payable_taka = math.floor(get_salary.over_time_payable_taka), over_time_rate = get_salary.over_time_rate,year=get_salary.year, month=get_salary.month, mercy_time = get_salary.mercy_time, mercy_days=get_salary.mercy_days, stamp = get_salary.stamp, on_which_penalty_permanent = get_salary.on_which_penalty_permanent, on_which_penalty_provision = get_salary.on_which_penalty_provision, deduction_process = get_salary.deduction_process, late_penalty_amount = get_salary.late_penalty_amount, before_penalty_amount = get_salary.before_penalty_amount, absent_penalty_amount = get_salary.absent_penalty_amount, late_time = get_salary.late_time, employee_type = get_salary.employee_type,holidays_absent = get_salary.holidays_absent, attendance_bonus_amount = get_salary.attendance_bonus_amount,attendance_bonus_process = get_salary.attendance_bonus_process, late_count = get_salary.late_count, work_place = get_salary.work_place,tax=get_salary.tax,lunch_bill=get_salary.lunch_bill,punch_status=get_salary.punch_status,creation='manually_update',updated_user=request.user)  
                form.creation='manually_update'
                form.save()
                messages.success(request, 'Success: Salary Update')
                return redirect('salary-employee-wise-update')
        context = {
            'form': form,
        }
        return render(request, 'payroll/salary_update/update.html', context)

def salary_arrear_employee_wise_view(request):
    user_permission_list = permission_function.has_permissions(request)
    notification=global_function.notifications(request)
    if 'salary_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            
            if request.user.is_superuser==True:
                search_form = global_forms.SuperUserSearchMultipleEmployeeWiseSalaryForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                if search_form.is_valid() and year_wise_form.is_valid():
                    mother_organization_id = search_form.cleaned_data['mother_organization']
                    sister_organization_id = search_form.cleaned_data['sister_organization']
                    branch_id = search_form.cleaned_data['branch']
                    month=year_wise_form.cleaned_data['month']
                    year=year_wise_form.cleaned_data['year'] 
                    employee_id=search_form.cleaned_data['employee']
                employee_list=[]
                for employee in employee_id:
                    employee_list.append(employee.id)
                # request.session['salary_arrear_mother'] = int(mother_organization_id.id)
                # request.session['salary_arrear_sister'] = int(sister_organization_id.id)
                request.session['salary_arrear_branch'] = int(branch_id.id)
                request.session['salary_arrear_month'] = int(month)
                request.session['salary_arrear_employee'] = employee_list
                request.session['salary_arrear_year'] = int(year)

                return redirect('salary-arrear')
            elif request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminMultipleEmployeeWiseSalaryForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                if search_form.is_valid() and year_wise_form.is_valid():
                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=search_form.cleaned_data['sister_organization']
                    branch_id=search_form.cleaned_data['branch']
                    employee_id=search_form.cleaned_data['employee']
                    month=year_wise_form.cleaned_data['month']

                    year=year_wise_form.cleaned_data['year'] 
                employee_list=[]
                for employee in employee_id:
                    employee_list.append(employee.id)
                # request.session['salary_mother'] = int(mother_organization_id.id)
                # request.session['salary_sister'] = int(sister_organization_id.id)
                request.session['salary_arrear_branch'] = int(branch_id.id)
                request.session['salary_arrear_employee'] = employee_list
                request.session['salary_arrear_month'] = int(month)
                request.session['salary_arrear_year'] = int(year)
                return redirect('salary-arrear')
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleMultipleEmployeeWiseSalaryForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                if search_form.is_valid() and year_wise_form.is_valid():

                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=request.user.sister_organization
                    branch_id=search_form.cleaned_data['branch']
                    employee_id=search_form.cleaned_data['employee']
                    month=year_wise_form.cleaned_data['month']

                    year=year_wise_form.cleaned_data['year'] 
                employee_list=[]
                for employee in employee_id:
                    employee_list.append(employee.id)
                request.session['salary_arrear_branch'] = int(branch_id.id)
                request.session['salary_arrear_month'] = int(month)
                request.session['salary_arrear_employee'] = employee_list
                request.session['salary_arrear_year'] = int(year)
                return redirect('salary-arrear')
     
            elif request.user.user_type == 'Branch':
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                search_form = global_forms.BranchAdminMultiplSingleEmployeeWiseForms(request.POST)
                if year_wise_form.is_valid() and search_form.is_valid():
                    mother_organization_id=request.user.mother_organization
                    sister_organization_id=request.user.sister_organization
                    branch_id=request.user.branch
                    employee_id=search_form.cleaned_data['employee']
                    print('employee_id',employee_id)
                    month=year_wise_form.cleaned_data['month']
                    year=year_wise_form.cleaned_data['year'] 
                employee_list=[]
                for employee in employee_id:
                    employee_list.append(employee.id)
                request.session['salary_arrear_mother'] = int(mother_organization_id.id)
                request.session['salary_arrear_sister'] = int(sister_organization_id.id)
                request.session['salary_arrear_branch'] = int(branch_id.id)
                request.session['salary_arrear_employee'] = employee_list
                request.session['salary_arrear_month'] = int(month)
                request.session['salary_arrear_year'] = int(year)
                return redirect('salary-arrear')
        else:
            if request.user.is_superuser==True:
                search_form = global_forms.SuperUserSearchMultipleEmployeeWiseSalaryForms()
                year_wise_form = global_forms.YearMonthWiseForm()
                context = {'search_form': search_form,'year_wise_form':year_wise_form}
            elif request.user.user_type=='Mother_Organization_admin':
                search_form = global_forms.MotherAdminMultipleEmployeeWiseSalaryForms()
                year_wise_form = global_forms.YearMonthWiseForm()
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {'search_form': search_form,'year_wise_form': year_wise_form,}
            elif request.user.user_type=='Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleMultipleEmployeeWiseSalaryForms()
                search_form.fields['branch'].queryset=branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                year_wise_form = global_forms.YearMonthWiseForm()
                context = {'search_form': search_form,'year_wise_form': year_wise_form,}
            elif request.user.user_type == 'Branch':
                notification=global_function.notifications(request)
                search_form = global_forms.BranchAdminMultiplSingleEmployeeWiseForms()
                search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_wise_form = global_forms.YearMonthWiseForm()
                
                context = {'year_wise_form': year_wise_form,'notification':notification,'user_permission_list': user_permission_list}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'search_form': search_form,'year_wise_form': year_wise_form,'notification':notification,'user_permission_list': user_permission_list}
            return render(request, 'payroll/salary_arrear/update.html', context)
        else:            
            context = {'search_form': search_form,'user_permission_list': user_permission_list,'year_wise_form':year_wise_form}
            return render(request, 'payroll/salary_arrear/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')


@login_required
def salary_arrear_view(request):
    if request.user.user_type == 'Branch' or request.user.user_type=='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True:
        branch_id=request.session['salary_arrear_branch']
        employee_id=request.session['salary_arrear_employee']
        month=request.session['salary_arrear_month'] 
        year=request.session['salary_arrear_year'] 
        try:
            get_salary = payroll_models.SalarySheets.objects.filter(employee__id__in=employee_id,month=month,year=year)
        except:
            messages.error(request, 'Success: This Month No salary')
            return redirect('salary-employee-wise-update')
        SalaryModelFormset = modelformset_factory(payroll_models.SalarySheets, fields=('arrear_amount',),extra=0)
        salary_formsets = SalaryModelFormset(queryset=get_salary, prefix='salary')
        if request.method == 'POST':
            # form = salary_update_forms.BranchAdminSalarySheetUpdateForm(request.POST, instance=get_salary)
            salary_formsets = SalaryModelFormset(request.POST,queryset=get_salary, prefix='salary')
            if salary_formsets.is_valid():
                for form in salary_formsets:
                    form = form.save(commit=False)
                    payroll_models.DeleteSalarySheets.objects.create(employee=form.employee, department=form.department,designation = form.designation, mother_organization=form.mother_organization, sister_organization = form.sister_organization, branch=form.branch,total_working_day= form.total_working_day,total_present_day = form.total_present_day, weekly_holiday = form.weekly_holiday, general_holiday = form.general_holiday, cl=form.cl, ml=form.ml, ol=form.ol, el=form.el,sl=form.sl, ul=form.ul, basic = form.basic, house_rent = form.house_rent, food = form.food,conveyance=form.conveyance, medical = form.medical , gross_salary = form.gross_salary, absent_day = form.absent_day, over_time_hours = form.over_time_hours, over_time_payable_taka = math.floor(form.over_time_payable_taka), over_time_rate = form.over_time_rate,year=form.year, month=form.month, mercy_time = form.mercy_time, mercy_days=form.mercy_days, stamp = form.stamp, on_which_penalty_permanent = form.on_which_penalty_permanent, on_which_penalty_provision = form.on_which_penalty_provision, deduction_process = form.deduction_process, late_penalty_amount = form.late_penalty_amount, before_penalty_amount = form.before_penalty_amount, absent_penalty_amount = form.absent_penalty_amount, late_time = form.late_time, employee_type = form.employee_type,holidays_absent = form.holidays_absent, attendance_bonus_amount = form.attendance_bonus_amount,attendance_bonus_process = form.attendance_bonus_process, late_count = form.late_count, work_place = form.work_place,tax=form.tax,lunch_bill=form.lunch_bill,punch_status=form.punch_status,creation='manually_update',updated_user=request.user)  
                    form.creation='manually_update'
                    form.save()
                messages.success(request, 'Success: Salary Arrear')
                return redirect('salary-arrear-employee-wise')
        context = {
            'salary_formsets':salary_formsets,
        }
        return render(request, 'payroll/salary_arrear/arrear.html', context)


