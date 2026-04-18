from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..forms import global_forms
from hr_app.models import employee_models, show_causes_models, department_models
import datetime
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from permission_app.views import permission_function

@login_required
def show_causes_report_views(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'show_causes_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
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
            search_form = global_forms.BranchAdminSearchForms()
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
                    sister_organization = branch_models.Branches.objects.get(sister_organization_id__id = request.user.branch.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                month = year_month_wise_form.cleaned_data['month']
                year = year_month_wise_form.cleaned_data['year']
                
                if branch is not None and department is not None and designation is not None:
                    report_list = []
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                    for employee in employess:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(employee__id=employee.id, date_time__month = month, date_time__year = year, status = 'answered')
                        
                        for show_cause in show_causes_list:
                            user_dict = {}
                            user_dict['code'] = employee.employee_code
                            user_dict['name'] = employee.name_en
                            user_dict['department'] = employee.department.name_en
                            user_dict['designation'] = employee.designation.name_en
                            user_dict['date_time'] = show_cause.date_time
                            user_dict['subject'] = show_cause.subject
                            report_list.append(user_dict)
        
                    context = {
                        'year_month_wise_form': year_month_wise_form,
                        'report_list': report_list,
                        'search_form': search_form,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'branch':branch,
                        'sister_organization':sister_organization,
                        'department': department,
                        'designation': designation,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'report_app/show_causes_report/index.html', context)
                
                
                if branch is not None and department is not None and designation is None:
                    report_list = []
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                    for employee in employess:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(employee__id=employee.id, date_time__month = month, date_time__year = year, status = 'answered')
                        
                        for show_cause in show_causes_list:
                            user_dict = {}
                            user_dict['code'] = employee.employee_code
                            user_dict['name'] = employee.name_en
                            user_dict['department'] = employee.department.name_en
                            user_dict['designation'] = employee.designation.name_en
                            user_dict['date_time'] = show_cause.date_time
                            user_dict['subject'] = show_cause.subject
                            report_list.append(user_dict)
        
                    context = {
                        'year_month_wise_form': year_month_wise_form,
                        'report_list': report_list,
                        'search_form': search_form,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'branch':branch,
                        'sister_organization':sister_organization,
                        'department': department,
                        'designation': designation,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'report_app/show_causes_report/index.html', context)
                
                if branch is not None and department is None and designation is None:
                    report_list = []
                    employess = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                    print('employess', employess)
                    for employee in employess:
                        show_causes_list = show_causes_models.ShowCauses.objects.filter(employee__id=employee.id, date_time__month = month, date_time__year = year, status = 'answered')
                        
                        for show_cause in show_causes_list:
                            user_dict = {}
                            user_dict['code'] = employee.employee_code
                            user_dict['name'] = employee.name_en
                            user_dict['department'] = employee.department.name_en
                            user_dict['designation'] = employee.designation.name_en
                            user_dict['date_time'] = show_cause.date_time
                            user_dict['subject'] = show_cause.subject
                            report_list.append(user_dict)
        
                    context = {
                        'year_month_wise_form': year_month_wise_form,
                        'report_list': report_list,
                        'search_form': search_form,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'branch':branch,
                        'sister_organization':sister_organization,
                        'department': department,
                        'designation': designation,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'report_app/show_causes_report/index.html', context)

    
        context = {
            'year_month_wise_form': year_month_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/show_causes_report/index.html', context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 