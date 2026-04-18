from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..forms import global_forms
from . import global_function
from hr_app.models import employee_models, holiday_setup_models, leave_models, department_models
from attendance_app.models import attendance_log_models
import datetime
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views import permission_function

@login_required
def single_employee_leave_audit_report_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'single_employee_leave_audit_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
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
            search_form = global_forms.BranchAdminSingleEmployeeWiseForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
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
                search_form = global_forms.BranchAdminSingleEmployeeWiseForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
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
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                employee = search_form.cleaned_data['employee']
                month = year_wise_form.cleaned_data['month']
                year = year_wise_form.cleaned_data['year']

                leaves_days = 0
                leaves = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__month=month, from_date__year=year)
                report_list = []
                for leave in leaves:
                    user_dict = {}
                    user_dict['code'] = employee.employee_code
                    user_dict['name'] = employee.name_en
                    user_dict['department'] = employee.department.name_en
                    user_dict['designation'] = employee.designation.name_en
                    user_dict['leaves_dates'] =f'{leave.from_date} - {leave.to_date}'
                    user_dict['leaves'] = leave.allocated_day
                    report_list.append(user_dict)
                context = {
                    'year_wise_form': year_wise_form,
                    'report_list': report_list,
                    'search_form': search_form,
                    'month': datetime.date(1900, int(month), 1).strftime('%B'),
                    'year': year,
                    'branch':branch,
                    'sister_organization':sister_organization,
                    'department': department,
                    'designation': designation,
                    'notification':notification,
                    'user_permission_list': user_permission_list
                    
                }
                return render(request, 'report_app/leave_audit_report/single_employee.html', context)
                
        context = {
            'year_wise_form': year_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            
        }
        return render(request, 'report_app/leave_audit_report/single_employee.html', context)
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 