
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
def employee_report_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                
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
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                work_place= search_form.cleaned_data['work_place']
                print('djhc',work_place)
                employee_list = []
                if branch is not None and department is not None and designation is not None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running').order_by('salary_mode')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                        
                elif branch is not None and department is not None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running').order_by('salary_mode')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                    
                elif branch is not None and department is None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running').order_by('salary_mode')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                elif branch is not None and department is None and designation is None and work_place is not None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,working_place__id=work_place.id, emplyment_status = 'running').order_by('salary_mode')
                    for employee in employees:
                        employee_list.append({'employee': employee})       
                context = {
                    'employee_list': employee_list,
                    'search_form': search_form,
                    'department': department,
                    'designation': designation,
                    'branch': branch,
                    'sister_organization':sister_organization,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    
                    }
                return render(request, 'report_app/employee_report/index.html', context)

        context = {
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/employee_report/index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})              
                    



@login_required
def new_employee_report_index(request):
    user_permission_list = permission_function.has_permissions(request)
    
    if request.user.user_type == 'Mother_Organization_admin':
        notification=global_function.notifications(request)
        search_form = global_forms.MotherAdminSearchForms()
        form=global_forms.YearMonthWiseForm()
        search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
    elif request.user.user_type == 'Sister_Organization_admin':
        notification=global_function.notifications(request)
        search_form = global_forms.SisterAdminSearchForms()
        form=global_forms.YearMonthWiseForm()
        search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
        
    elif request.user.user_type == 'Branch':
        notification=global_function.notifications(request)
        search_form = global_forms.BranchAdminSearchForms()
        form=global_forms.YearMonthWiseForm()
        search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
        
    elif request.user.is_superuser == True:
        notification=global_function.notifications(request)
        search_form = global_forms.SuperUserSearchForms()
        form=global_forms.YearMonthWiseForm()
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})  
        
    if request.method == 'POST':

        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSearchForms(request.POST)
            form=global_forms.YearMonthWiseForm(request.POST)
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSearchForms(request.POST)
            form=global_forms.YearMonthWiseForm(request.POST)
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch':
            search_form = global_forms.BranchAdminSearchForms(request.POST)
            form=global_forms.YearMonthWiseForm(request.POST)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchForms(request.POST)
            form=global_forms.YearMonthWiseForm(request.POST)
        else:
            return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})      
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
            month= form.cleaned_data['month']
            year= form.cleaned_data['year']
            employee_list = []
            if branch is not None and department is not None and designation is not None:
                employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running',joining_date__month=month,joining_date__year=year)
                for employee in employees:
                    employee_list.append({'employee': employee})
                    
            elif branch is not None and department is not None and designation is None:
                employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running',joining_date__month=month,joining_date__year=year)
                for employee in employees:
                    employee_list.append({'employee': employee})
                
            elif branch is not None and department is None and designation is None:
                employees = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running',joining_date__month=month,joining_date__year=year)
            
                for employee in employees:
                    employee_list.append({'employee': employee})
                    
            context = {
                'employee_list': employee_list,
                'search_form': search_form,
                'form':form,
                'department': department,
                'designation': designation,
                'branch': branch,
                'sister_organization':sister_organization,
                'notification':notification,
                'user_permission_list': user_permission_list,
                'month': datetime.date(1900, int(month), 1).strftime('%B'),
                'year': year,
                }
            return render(request, 'report_app/new_employee_report/index.html', context)

    context = {
        'search_form': search_form,
        'form':form,
        'notification':notification,
        'user_permission_list': user_permission_list,
    }
    return render(request, 'report_app/new_employee_report/index.html', context)



@login_required
def employee_salary_mode_report_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                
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
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                work_place= search_form.cleaned_data['work_place']
                print('djhc',work_place)
                employee_list = []
                if branch is not None and department is not None and designation is not None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                        
                elif branch is not None and department is not None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                    
                elif branch is not None and department is None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                elif branch is not None and department is None and designation is None and work_place is not None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,working_place__id=work_place.id, emplyment_status = 'running')
                    for employee in employees:
                        employee_list.append({'employee': employee})       
                context = {
                    'employee_list': employee_list,
                    'search_form': search_form,
                    'department': department,
                    'designation': designation,
                    'branch': branch,
                    'sister_organization':sister_organization,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    
                    }
                return render(request, 'report_app/employee_report/employee_salary_mode.html', context)

        context = {
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/employee_report/employee_salary_mode.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})              
                    

@login_required
def employee_report_grade_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                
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
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                work_place= search_form.cleaned_data['work_place']
                print('djhc',work_place)
                employee_list = []
                if branch is not None and department is not None and designation is not None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running').order_by('grade')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                        
                elif branch is not None and department is not None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running').order_by('grade')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                    
                elif branch is not None and department is None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running').order_by('grade')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                elif branch is not None and department is None and designation is None and work_place is not None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,working_place__id=work_place.id, emplyment_status = 'running').order_by('grade')
                    for employee in employees:
                        employee_list.append({'employee': employee})   

                # elif branch is not None and department is  None and designation is not None and work_place is None:
                #     designation_list=[]
                #     employees = employee_models.Employees.objects.filter(branch__id=branch.id, designation__id=designation.id, emplyment_status = 'running').order_by('grade')
                #     for employee in employees:
                #         print(employee)
                #         employee_list.append({'employee': employee})    
                #         designation_l=designation_models.Designations.objects.filter(department=employee.department,name_en__icontains='Jr')
                #         print(designation_l)
                #         designation_list.append(designation_l[0])
                context = {
                    'employee_list': employee_list,
                    'search_form': search_form,
                    'department': department,
                    'designation': designation,
                    # 'designation_list':designation_list,
                    'branch': branch,
                    'sister_organization':sister_organization,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    
                    }
                return render(request, 'report_app/employee_report/grade_index.html', context)

        context = {
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/employee_report/grade_index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})              
                    



@login_required
def employee_report_bgmea_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                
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
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                work_place= search_form.cleaned_data['work_place']
                print('djhc',work_place)
                employee_list = []
                if branch is not None and department is not None and designation is not None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running').order_by('grade')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                        
                elif branch is not None and department is not None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running').order_by('grade')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                    
                elif branch is not None and department is None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running').order_by('grade')
                    for employee in employees:
                        employee_list.append({'employee': employee})
                elif branch is not None and department is None and designation is None and work_place is not None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,working_place__id=work_place.id, emplyment_status = 'running').order_by('grade')
                    for employee in employees:
                        employee_list.append({'employee': employee})       
                context = {
                    'employee_list': employee_list,
                    'search_form': search_form,
                    'department': department,
                    'designation': designation,
                    'branch': branch,
                    'sister_organization':sister_organization,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    
                    }
                return render(request, 'report_app/employee_report/bgmea_index.html', context)

        context = {
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/employee_report/bgmea_index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})              
                    