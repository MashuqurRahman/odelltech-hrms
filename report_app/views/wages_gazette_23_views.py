from calendar import monthrange
import pandas as pd
import datetime
from django.shortcuts import render
from ..forms import multiple_employee_monthly_attendace_report_forms, global_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import holiday_setup_models, department_models,employee_models
from attendance_app.models import attendance_log_models
from . import global_function
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views import permission_function
from datetime import datetime,timedelta
from datetime import date
from datetime import date as today
import bangla
from payroll_app.models import payroll_models
@login_required
def multiple_employee_wages_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'single_employee_monthly_attendance_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSearchForms()
            # year_wise_form = global_forms.YearMonthWiseForm()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)

            
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSearchForms()
            # year_wise_form = global_forms.YearMonthWiseForm()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id =request.user.sister_organization.id)

            
        elif request.user.user_type == 'Branch':
            search_form = global_forms.BranchAdminSearchWagesForms()
            # year_wise_form = global_forms.YearMonthWiseForm()
            search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchForms()
            # year_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchForms(request.POST)
               #year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)

                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchForms(request.POST)
               #year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id =request.user.sister_organization.id)
                
            elif request.user.user_type == 'Branch':
                search_form = global_forms.BranchAdminSearchWagesForms(request.POST)
                search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
               #year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchForms(request.POST)
               #year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                # employee = search_form.cleaned_data['employee'
                department_id = search_form.cleaned_data['department']
                designation_id = search_form.cleaned_data['designation']
                employee_id=search_form.cleaned_data['employee']
                all_employee_dict = []
                if department_id is None and designation_id is None and employee_id is None :
                    running_employee = employee_models.Employees.objects.filter(branch__id = branch.id,emplyment_status='running').order_by('id')
                elif department_id is not None and designation_id is None and employee_id is None:
                    running_employee = employee_models.Employees.objects.filter(branch__id = branch.id, department__id = department_id.id,emplyment_status='running').order_by('id')
                elif department_id is not None and designation_id is not None and employee_id is None:
                    running_employee = employee_models.Employees.objects.filter(branch__id = branch.id, department__id = department_id.id, designation__id = designation_id.id, emplyment_status='running').order_by('id')
                elif department_id is not None and designation_id is not None and employee_id is not None:
                    running_employee = employee_models.Employees.objects.filter(branch__id = branch.id,id=employee_id.id).order_by('id')
                elif department_id is  None and designation_id is  None and employee_id is not None:
                    running_employee = employee_models.Employees.objects.filter(branch__id = branch.id,id=employee_id.id).order_by('id')
                for employee in running_employee:
                    employee_dict =[]
                    employee_dict.append(employee)
                    gross_18=employee.gross_salary_18
                    if gross_18 is None:
                        gross_18=employee.gross_salary
                    employee_dict.append(bangla.convert_english_digit_to_bangla_digit(gross_18))
                    old_basic=((gross_18-1850)/1.5)
                    employee_dict.append(bangla.convert_english_digit_to_bangla_digit(round(old_basic)))
                    old_hr=(old_basic/2)
                    employee_dict.append(bangla.convert_english_digit_to_bangla_digit(round(old_hr)))
                    basic=global_function.basic_calculation(employee)
                    employee_dict.append(bangla.convert_english_digit_to_bangla_digit(round(basic)))
                    hr=global_function.house_rent(employee)
                    employee_dict.append(bangla.convert_english_digit_to_bangla_digit(round(hr)))
                    employee_dict.append(bangla.convert_english_digit_to_bangla_digit(employee.gross_salary))
                    try:
                        payroll_list=payroll_models.SalarySheets.objects.get(employee__id=employee.id,month=11,year=2023)
                    except:
                       payroll_list=None
                    if  payroll_list:
                        employee_dict.append(payroll_list.designation.name_bn)
                    else:
                        employee_dict.append(employee.designation.name_bn)
                    employee_dict.append(employee.designation.name_bn)
                    all_employee_dict.append(employee_dict)
                    


                   
                context = {
                    'all_employee_dict': all_employee_dict,
                  
                    'search_form': search_form,
                    'branch': branch,
                    
                    'sister_organization':sister_organization,
                   
                }
                return render(request, 'report_app/wages/index.html', context)
                
        context = {
            
            'search_form': search_form,
            
        }    
        return render(request, 'report_app/wages/index.html', context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 
