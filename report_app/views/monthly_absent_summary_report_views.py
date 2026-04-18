
from django.shortcuts import render
from ..forms import global_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models,working_place_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from permission_app.views import permission_function
from payroll_app.models import payroll_models
import datetime


@login_required
def absent_summary_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            form = global_forms.MotherAdminSearchLineWiseForms()
            month_form=global_forms.YearMonthWiseForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            form = global_forms.SisterAdminSearchLineWiseForms()
            month_form=global_forms.YearMonthWiseForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            form = global_forms.BranchAdminSearchLineWiseForms()
            month_form=global_forms.YearMonthWiseForm()
            form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            form = global_forms.SuperUserSearchLineWiseForms()
            month_form=global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                month_form=global_forms.YearMonthWiseForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                month_form=global_forms.YearMonthWiseForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                month_form=global_forms.YearMonthWiseForm(request.POST)
                form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                month_form=global_forms.YearMonthWiseForm(request.POST)
                
            if form.is_valid() and month_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                department = form.cleaned_data['department']
                designation = form.cleaned_data['designation']
                work_place= form.cleaned_data['work_place']
                month=month_form.cleaned_data['month']
                year=month_form.cleaned_data['year']
                print('djhc',work_place)
                employee_list = []
                if branch is not None and department is not None and designation is not None and work_place is None:
                    company_info=branch_models.Branches.objects.get(id=branch.id)
                    
                    department_temp=[]
                    grant_total=0
                    # department_list=department_models.Departments.objects.filter(branch__id=branch.id)
                    # for department in department_list:
                        
                    employee_list=payroll_models.SalarySheets.objects.filter(branch__id=branch.id,designation__id=designation.id,month=month,year=year)
                    temp_list=[]
                    sub_total=0
                    for employee in employee_list:
                        report_list=[]
                        report_list.append(employee.department)
                        report_list.append(employee.employee.working_place)
                        report_list.append(employee.employee.employee_code)
                        report_list.append(employee.employee.name_en)
                        report_list.append(employee.employee.joining_date)
                        report_list.append(employee.designation)
                        report_list.append(employee.employee_type)
                        report_list.append(employee.employee.shift_name)
                        report_list.append(int(employee.absent_day))
                        
                        temp_list.append( report_list)   
                    if employee_list:
                        temp_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(temp_list) 
                        
                elif branch is not None and department is not None and designation is None and work_place is None:
                    company_info=branch_models.Branches.objects.get(id=branch.id)
                    
                    department_temp=[]
                    grant_total=0
                    # department_list=department_models.Departments.objects.filter(branch__id=branch.id)
                    # for department in department_list:
                        
                    employee_list=payroll_models.SalarySheets.objects.filter(branch__id=branch.id,department__id=department.id,month=month,year=year)
                    temp_list=[]
                    sub_total=0
                    for employee in employee_list:
                        report_list=[]
                        report_list.append(employee.department)
                        report_list.append(employee.employee.working_place)
                        report_list.append(employee.employee.employee_code)
                        report_list.append(employee.employee.name_en)
                        report_list.append(employee.employee.joining_date)
                        report_list.append(employee.designation)
                        report_list.append(employee.employee_type)
                        report_list.append(employee.employee.shift_name)
                        report_list.append(int(employee.absent_day))
                        
                        temp_list.append( report_list)   
                    if employee_list:
                        temp_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(temp_list) 
                    
                elif branch is not None and department is None and designation is None and work_place is None:
                    company_info=branch_models.Branches.objects.get(id=branch.id)
                    
                    department_temp=[]
                    grant_total=0
                    working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch.id)
                    working_temp=[]
                    if working_place:
                        i=0
                        for working  in working_place:
                            i+=1
                            working_temp.append(working)
                            if i ==len(working_place):
                                working_temp.append(None)   
                    else:
                        working_temp.append(None)  
                    for working  in working_temp:
                        department_list=department_models.Departments.objects.filter(branch__id=branch.id)
                        for department in department_list:
                            
                            employee_list=payroll_models.SalarySheets.objects.filter(branch__id=branch.id,employee__working_place=working,department__id=department.id,month=month,year=year)
                            temp_list=[]
                            sub_total=0
                            for employee in employee_list:
                                report_list=[]
                                report_list.append(employee.department)
                                report_list.append(employee.employee.working_place)
                                report_list.append(employee.employee.employee_code)
                                report_list.append(employee.employee.name_en)
                                report_list.append(employee.employee.joining_date)
                                report_list.append(employee.designation)
                                report_list.append(employee.employee_type)
                                report_list.append(employee.employee.shift_name)
                                report_list.append(int(employee.absent_day))
                                
                                temp_list.append( report_list)   
                            if employee_list:
                                temp_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(temp_list) 
                elif branch is not None and department is None and designation is None and work_place is not None:
                    company_info=branch_models.Branches.objects.get(id=branch.id)
                    
                    department_temp=[]
                    grant_total=0
                    department_list=department_models.Departments.objects.filter(branch__id=branch.id)
                    for department in department_list:
                        
                        employee_list=payroll_models.SalarySheets.objects.filter(branch__id=branch.id,employee__working_place=work_place,department__id=department.id,month=month,year=year)
                        temp_list=[]
                        sub_total=0
                        for employee in employee_list:
                            report_list=[]
                            report_list.append(employee.department)
                            report_list.append(employee.employee.working_place)
                            report_list.append(employee.employee.employee_code)
                            report_list.append(employee.employee.name_en)
                            report_list.append(employee.employee.joining_date)
                            report_list.append(employee.designation)
                            report_list.append(employee.employee_type)
                            report_list.append(employee.employee.shift_name)
                            report_list.append(int(employee.absent_day))
                            
                            temp_list.append( report_list)   
                        if employee_list:
                            temp_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(temp_list)      
                context = {
                    'employee_list': employee_list,
                    'form': form,
                    'company_info':company_info,
                    'month_form':month_form,
                    'branch': branch,
                    'sister_organization':sister_organization,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    'department_temp':department_temp,
                    'month':datetime.date(1900, int(month), 1).strftime('%B'),
                    'year':year,
                    
                    }
                return render(request, 'report_app/monthly_absent_summary_report/index.html', context)

        context = {
            'form': form,
            'month_form':month_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/monthly_absent_summary_report/index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})              
                    

