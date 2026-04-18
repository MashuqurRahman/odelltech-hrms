from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..forms import global_forms
from . import global_function
from hr_app.models import employee_models, leave_models, department_models
import datetime
from django.db.models import Sum
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views import permission_function

@login_required
def leave_balance_report_views(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leave_balance_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchForms()
            year_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                date_form = year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                date_form = year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                date_form = year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchForms(request.POST)
                date_form = year_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if date_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    # sister_organization = branch_models.Branches.objects.get(sister_organization_id__id = request.user.sister_organization.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)              
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_wise_form.cleaned_data['year']
                
                if branch is not None and department is not None and designation is not None:
                    report_list = []
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                    for employee in employess:
                        designation = employee.designation
                        leave_allocations = leave_models.LeaveAllocations.objects.filter(designation__id=designation.id)
                        for leave in leave_allocations: 
                            leave_spend = leave_models.LeaveAplications.objects.filter(leave_type=leave.leave_type,employee__id = employee.id, status='Approved', from_date__year=year).aggregate(Sum('allocated_day'))                
                            print(employee.name_en,' ',leave_spend, ' ',leave.leave_type)
                            leave_spend = leave_spend['allocated_day__sum']
                            if leave_spend is None:
                                leave_spend = 0
                            # print('leave_spend', leave_spend)
                            user_dict = {}
                            user_dict['code'] = employee.employee_code
                            user_dict['name'] = employee.name_en
                            user_dict['department'] = employee.department.name_en
                            user_dict['designation'] = employee.designation.name_en
                            user_dict['leave_type'] = leave.leave_type
                            user_dict['allocated'] = int(leave.allocated)
                            user_dict['leave_spend'] = leave_spend
                            user_dict['leave_balance'] = int(leave.allocated) - leave_spend
                            report_list.append(user_dict)

                    context = {
                        'year_wise_form': year_wise_form,
                        'report_list': report_list,
                        'search_form': search_form,
                        'year': year,
                        'branch':branch,
                        'sister_organization':sister_organization,
                        'department': department,
                        'designation': designation,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'report_app/leave_balance_report/index.html', context)
                
                
                if branch is not None and department is not None and designation is None:
                    report_list = []
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                    for employee in employess:
                        designation = employee.designation
                        leave_allocations = leave_models.LeaveAllocations.objects.filter(designation__id=designation.id)
                        for leave in leave_allocations: 
                            leave_spend = leave_models.LeaveAplications.objects.filter(leave_type=leave.leave_type,employee__id = employee.id, status='Approved', from_date__year=year).aggregate(Sum('allocated_day'))  
                            leave_spend = leave_spend['allocated_day__sum']
                            if leave_spend is None:
                                leave_spend = 0
                            print('leave_spend', leave_spend)
                            user_dict = {}
                            user_dict['code'] = employee.employee_code
                            user_dict['name'] = employee.name_en
                            user_dict['department'] = employee.department.name_en
                            user_dict['designation'] = employee.designation.name_en
                            user_dict['leave_type'] = leave.leave_type
                            user_dict['allocated'] = int(leave.allocated)
                            user_dict['leave_spend'] = leave_spend
                            user_dict['leave_balance'] = int(leave.allocated) - leave_spend
                            report_list.append(user_dict)

                    context = {
                        'year_wise_form': year_wise_form,
                        'report_list': report_list,
                        'search_form': search_form,
                        'year': year,
                        'branch':branch,
                        'sister_organization':sister_organization,
                        'department': department,
                        'designation': designation,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'report_app/leave_balance_report/index.html', context)
                
                if branch is not None and department is None and designation is None:
                    report_list = []
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                    for employee in employess:
                        designation = employee.designation
                        leave_allocations = leave_models.LeaveAllocations.objects.filter(designation__id=designation.id)
                        for leave in leave_allocations: 
                            # leave_spend = leave_models.LeaveAplications.objects.filter(id = leave.id, employee__id = employee.id, status='Approved', from_date__year=year).aggregate(Sum('allocated_day'))
                            leave_spend = leave_models.LeaveAplications.objects.filter(leave_type=leave.leave_type,employee__id = employee.id, status='Approved', from_date__year=year).aggregate(Sum('allocated_day'))
                            # print(employee.name_en,' ',leave_spend, ' ',leave.leave_type)
                            leave_spend = leave_spend['allocated_day__sum']
                            if leave_spend is None:
                                leave_spend = 0
                            # print('leave_spend', leave_spend)
                            user_dict = {}
                            user_dict['code'] = employee.employee_code
                            user_dict['name'] = employee.name_en
                            user_dict['department'] = employee.department.name_en
                            user_dict['designation'] = employee.designation.name_en
                            user_dict['leave_type'] = leave.leave_type
                            user_dict['allocated'] = int(leave.allocated)
                            user_dict['leave_spend'] = leave_spend
                            user_dict['leave_balance'] = int(leave.allocated) - leave_spend
                            report_list.append(user_dict)

                    context = {
                        'year_wise_form': year_wise_form,
                        'report_list': report_list,
                        'search_form': search_form,
                        'year': year,
                        'branch':branch,
                        'sister_organization':sister_organization,
                        'department': department,
                        'designation': designation,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'report_app/leave_balance_report/index.html', context)

        context = {
            'year_wise_form': year_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/leave_balance_report/index.html', context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 