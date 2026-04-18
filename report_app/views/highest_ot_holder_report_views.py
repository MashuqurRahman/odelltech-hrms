from django.shortcuts import render
from ..forms import global_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models,working_place_models,designation_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from permission_app.views import permission_function
import datetime


@login_required
def highest_ot_holder_report_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':

            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            form = global_forms.DateWiseForm()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            form = global_forms.DateWiseForm()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            form = global_forms.DateWiseForm()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            form = global_forms.DateWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                form = global_forms.DateWiseForm(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                form = global_forms.DateWiseForm(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                form = global_forms.DateWiseForm(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                form = global_forms.DateWiseForm(request.POST)
            if search_form.is_valid() and form.is_valid():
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
                work_place= search_form.cleaned_data['work_place']
                from_date = form.cleaned_data['from_date']
                to_date = form.cleaned_data['to_date']
                print('djhc',work_place)
                employee_list = []
                temp_employee=None
                if branch is not None and department is not None and designation is not None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running').order_by('salary_mode')
                    high_ot=0
                    for employee in employees:
                        if employee.over_time == 'Eligible':
                            employee_context = global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            total_OT = employee_context['total_OT']
                            if high_ot < total_OT:
                                high_ot=total_OT
                                temp_employee=employee
   
                elif branch is not None and department is not None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running').order_by('salary_mode')
                    high_ot=0
                    for employee in employees:
                        if employee.over_time == 'Eligible':
                            employee_context = global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            total_OT = employee_context['total_OT']
                            if high_ot < total_OT:
                                high_ot=total_OT
                                temp_employee=employee
                    
                elif branch is not None and department is None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running').order_by('salary_mode')
                    high_ot=0
                    for employee in employees:
                        if employee.over_time == 'Eligible':
                            employee_context = global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            total_OT = employee_context['total_OT']
                            if high_ot < total_OT:
                                high_ot=total_OT
                                temp_employee=employee
                elif branch is not None and department is None and designation is None and work_place is not None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,working_place__id=work_place.id, emplyment_status = 'running').order_by('salary_mode')
                    high_ot=0
                    for employee in employees:
                        if employee.over_time == 'Eligible':
                            employee_context = global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            total_OT = employee_context['total_OT']
                            if high_ot < total_OT:
                                high_ot=total_OT
                                temp_employee=employee     
                context = {
                    'employee': temp_employee,
                    'high_ot':high_ot,
                    'search_form': search_form,
                    'form':form,
                    'department': department,
                    'designation': designation,
                    'branch': branch,
                    'sister_organization':sister_organization,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    
                    }
                return render(request, 'report_app/highest_ot_holder/index.html', context)

        context = {
            'search_form': search_form,
            'form':form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/highest_ot_holder/index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})              
                    

