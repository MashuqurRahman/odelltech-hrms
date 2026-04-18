from calendar import monthrange
import pandas as pd
import datetime
from django.shortcuts import render
from ..forms import global_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import holiday_setup_models, department_models,employee_models,working_place_models
from payroll_app.models import increment_models
from attendance_app.models import attendance_log_models
from . import global_function
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views import permission_function
from datetime import datetime,timedelta
from datetime import date as today
from itertools import chain
@login_required
def single_employee_increment_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'single_employee_monthly_attendance_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSingleEmployeeWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSingleEmployeeWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineEmployeeWiseForms()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=request.user.branch.id)
            search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
            year_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchSingleEmployeeWiseForms()
            year_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineEmployeeWiseForms(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=request.user.branch.id)
                search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
                year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchSingleEmployeeWiseForms(request.POST)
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
                work_place = search_form.cleaned_data['work_place']
                employee = search_form.cleaned_data['employee']
                print('employee',employee)
                month = year_wise_form.cleaned_data['month']
                month=int(month)
                year = year_wise_form.cleaned_data['year']
                year=int(year)
                if work_place:
                    employee_list=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch.id,employee__working_place__id=work_place.id)
                elif employee is not None:
                    employee_list=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch.id,employee__id=employee.id)
                else:
                    employee_list=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch.id)
                increment_list=[]
                for employee in employee_list:
                    print(employee)
                    temp=[]
                    temp.append(employee)
                    # food=global_function.food_allowance(employee)
                    # conveyance=global_function.conveyance_allowance(employee)
                    # medical=global_function.medical_allowance(employee)
                    # other_allowance=food+conveyance+medical
                    basic=global_function.basic_calculation(employee.employee)
                    temp.append(round(basic))
                    house_rent=global_function.house_rent(employee.employee)
                    temp.append(round(house_rent))
                    increment_list.append(temp)
                context = {
                    'increment_list':increment_list,
                    'year_wise_form': year_wise_form,
                    'employee_list':employee_list,
                    'search_form': search_form,
                    'month': datetime(1900, int(month), 1).strftime('%B'),
                    'year': year,
                    'branch': branch,
                  
                }
                return render(request, 'report_app/single_employee_increment_report/index.html', context)
                
        context = {
            'year_wise_form': year_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/single_employee_increment_report/index.html', context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 

