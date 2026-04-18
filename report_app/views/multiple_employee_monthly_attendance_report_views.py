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

@login_required
def multiple_employee_monthly_attendence_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'single_employee_monthly_attendance_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSearchForms()
            year_wise_form = global_forms.YearMonthWiseForm()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)

            
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSearchForms()
            year_wise_form = global_forms.YearMonthWiseForm()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id =request.user.sister_organization.id)

            
        elif request.user.user_type == 'Branch':
            search_form = global_forms.BranchAdminSearchForms()
            year_wise_form = global_forms.YearMonthWiseForm()
            # search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchForms()
            year_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)

                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id =request.user.sister_organization.id)
                
            elif request.user.user_type == 'Branch':
                search_form = global_forms.BranchAdminSearchForms(request.POST)
                # search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if year_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                # employee = search_form.cleaned_data['employee']
                month = year_wise_form.cleaned_data['month']
                month_number = year_wise_form.cleaned_data['month']
                year = year_wise_form.cleaned_data['year']
                year_leave = year_wise_form.cleaned_data['year']
                department_id = search_form.cleaned_data['department']
                designation_id = search_form.cleaned_data['designation']
                all_employee_dict = []
                if department_id is None and designation_id is None:
                    running_employee = employee_models.Employees.objects.filter(branch__id = branch.id,emplyment_status='running')
                elif department_id is not None and designation_id is None:
                    running_employee = employee_models.Employees.objects.filter(branch__id = branch.id, department__id = department_id.id,emplyment_status='running')
                elif department_id is not None and designation_id is not None:
                    running_employee = employee_models.Employees.objects.filter(branch__id = branch.id, department__id = department_id.id, designation__id = designation_id.id, emplyment_status='running')
                for employee in running_employee:
                    employee_context = global_function.single_employee_attendance_parameters(employee,month,year)
                    employee_dict =[]
                        
                    employee_dict.append(employee_context['employee'])
                    employee_dict.append(employee_context['report_dict']) 
                    employee_dict.append(employee_context['total_present'])
                    employee_dict.append(employee_context['total_OT'])
                    employee_dict.append(employee_context['total_absent'])
                    employee_dict.append(employee_context['total_holiday'])
                    employee_dict.append(employee_context['present'])
                    employee_dict.append(employee_context['leave_type_date'])
                    employee_dict.append(employee_context['total_leave'])
                    all_employee_dict.append(employee_dict)

                    


                   
                context = {
                    'all_employee_dict': all_employee_dict,
                  
                    'year_wise_form': year_wise_form,
                    'search_form': search_form,
                    'month': datetime(1900, int(month), 1).strftime('%B'),
                    'year': year,
                    'branch': branch,
                    
                    'sister_organization':sister_organization,
                   
                }
                return render(request, 'report_app/multiple_employee_monthly_report/index.html', context)
                
        context = {
            'year_wise_form': year_wise_form,
            'search_form': search_form,
            
        }    
        return render(request, 'report_app/multiple_employee_monthly_report/index.html', context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 





@login_required
def multiple_employee_monthly_attendence_with_row_data_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'single_employee_monthly_attendance_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchRowEmployeeWiseForms()
            year_wise_form = global_forms.YearMonthWiseForm()
        elif request.user.user_type == 'Mother_Organization_admin':
            search_form=global_forms.MotherUserSearchRowEmployeeWiseForms()   
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_wise_form = global_forms.YearMonthWiseForm()
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form=global_forms.SisterUserSearchRowEmployeeWiseForms()   
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id =request.user.sister_organization.id)
            year_wise_form = global_forms.YearMonthWiseForm()
        elif request.user.user_type == 'Branch':
            search_form=global_forms.BranchUserSearchRowEmployeeWiseForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_wise_form = global_forms.YearMonthWiseForm() 
        if request.method == 'POST':


            if request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchRowEmployeeWiseForms(request.POST)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
            elif request.user.user_type == 'Mother_Organization_admin':
                search_form=global_forms.MotherUserSearchRowEmployeeWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)   
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form=global_forms.SisterUserSearchRowEmployeeWiseForms(request.POST)   
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id =request.user.sister_organization.id)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
            elif request.user.user_type == 'Branch':
                search_form=global_forms.BranchUserSearchRowEmployeeWiseForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST) 
            if year_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True:
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch':
                    branch = request.user.branch
                employee_obj = search_form.cleaned_data['employee']
                department = search_form.cleaned_data['department']
                # print('employee',employee)
                month = year_wise_form.cleaned_data['month']
                month_number = year_wise_form.cleaned_data['month']
                year = year_wise_form.cleaned_data['year']
                year_leave = year_wise_form.cleaned_data['year']

                all_employee_dict = []
                if employee_obj:
                    running_employee=employee_obj
                elif department:
                    running_employee = employee_models.Employees.objects.filter(branch__id = branch.id,emplyment_status='running',department__id=department.id)
                else:
                    running_employee = employee_models.Employees.objects.filter(branch__id = branch.id,emplyment_status='running')
              
                for employee in running_employee:
                    employee_context = global_function.single_employee_attendance_with_row_data_parameters(employee,month,year)
                    employee_dict =[]
                        
                    employee_dict.append(employee_context['employee'])
                    employee_dict.append(employee_context['report_dict']) 
                    employee_dict.append(employee_context['total_present'])
                    employee_dict.append(employee_context['total_OT'])
                    employee_dict.append(employee_context['total_absent'])
                    employee_dict.append(employee_context['total_holiday'])
                    employee_dict.append(employee_context['present'])
                    employee_dict.append(employee_context['leave_type_date'])
                    employee_dict.append(employee_context['total_leave'])
                    all_employee_dict.append(employee_dict)

                    


                   
                context = {
                    'all_employee_dict': all_employee_dict,
                  
                    'year_wise_form': year_wise_form,
                    'search_form': search_form,
                    'month': datetime(1900, int(month), 1).strftime('%B'),
                    'year': year,
                    'branch': branch,
                    
                    # 'sister_organization':sister_organization,
                   
                }
                return render(request, 'report_app/multiple_employee_monthly_report/row_data/index.html', context)
                
        context = {
            'year_wise_form': year_wise_form,
            'search_form': search_form,
            
        }    
        return render(request, 'report_app/multiple_employee_monthly_report/row_data/index.html', context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 
