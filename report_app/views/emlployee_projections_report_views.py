import pandas 
from django.shortcuts import render
from ..forms import attedance_general_report_forms, global_forms,eid_bonus_report_forms,intime_outtime_missing_report_forms,absent_report_forms,bank_salary_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models
from attendance_app.models import attendance_log_models
from . import global_function
from hr_app.models import holiday_setup_models, leave_models, department_models,designation_models,employee_projection_models
from payroll_app.models import payroll_models,lunch_bill_models,el_payment_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.urls import reverse
from permission_app.views import permission_function
from django.contrib import messages
from django.http import HttpResponseRedirect
import math


@login_required
def employee_projections_report(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'bank_salary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserAdminSearchForms(request.POST)
        
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    company_info=branch_models.Branches.objects.get(id= branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id).order_by('priority')
                    
                    department_temp=[]
                    grant_total=0
                    foop=0
                    
                    for department in department_list:
                        designation_list=designation_models.Designations.objects.filter(department__id=department.id,branch__id=branch_id.id).order_by('priority')
                    
                        
                        sub_total_Authorization=0
                        foop +=1
                        
                        Authorization=0
                        for designation in designation_list :
                            sub_total=0
                            # Authorization=0
                            try:
                                projection=employee_projection_models.EmployeeProjection.objects.get(designation__id=designation.id,branch__id=branch_id.id)
                            except:
                                projection=None
                            if projection:
                                Authorization=projection.manpower
                            sub_total_Authorization =Authorization
                            employee_list=employee_models.Employees.objects.filter(designation__id=designation.id,emplyment_status='running',branch__id=branch_id.id).order_by('employee_code')
                            bank_salary_list=[]
                            
                            for employee in employee_list:
                                sub_total +=1
                                salary_report=[]
                                if foop ==1:
                                    salary_report.append(employee.department.name_en)
                                # elif foop==2:
                                #     print(employee.department.name_en)
                                #     salary_report.append(employee.department.name_en)
                                else:
                                    salary_report.append('A')
                                foop=0
                                salary_report.append(employee.name_en)
                                salary_report.append(len(employee_list))
                                salary_report.append(Authorization)
                                salary_report.append(employee.designation)
                                salary_report.append(len(employee_list)-Authorization)
                                salary_report.append(employee.joining_date)
                                salary_report.append(employee.gross_salary)
                                salary_report.append(sub_total_Authorization)
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)

                    context = {'form': form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                    return render(request, 'report_app/employee_report/projection_index.html', context) 
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherdminSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    company_info=branch_models.Branches.objects.get(id= branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id).order_by('priority')
                    
                    department_temp=[]
                    grant_total=0
                    foop=0
                    
                    for department in department_list:
                        designation_list=designation_models.Designations.objects.filter(department__id=department.id,branch__id=branch_id.id).order_by('priority')
                    
                        
                        sub_total_Authorization=0
                        foop +=1
                        
                        Authorization=0
                        for designation in designation_list :
                            sub_total=0
                            # Authorization=0
                            try:
                                projection=employee_projection_models.EmployeeProjection.objects.get(designation__id=designation.id,branch__id=branch_id.id)
                            except:
                                projection=None
                            if projection:
                                Authorization=projection.manpower
                            sub_total_Authorization =Authorization
                            employee_list=employee_models.Employees.objects.filter(designation__id=designation.id,emplyment_status='running',branch__id=branch_id.id).order_by('employee_code')
                            bank_salary_list=[]
                            
                            for employee in employee_list:
                                sub_total +=1
                                salary_report=[]
                                if foop ==1:
                                    salary_report.append(employee.department.name_en)
                                # elif foop==2:
                                #     print(employee.department.name_en)
                                #     salary_report.append(employee.department.name_en)
                                else:
                                    salary_report.append('A')
                                foop=0
                                salary_report.append(employee.name_en)
                                salary_report.append(len(employee_list))
                                salary_report.append(Authorization)
                                salary_report.append(employee.designation)
                                salary_report.append(len(employee_list)-Authorization)
                                salary_report.append(employee.joining_date)
                                salary_report.append(employee.gross_salary)
                                salary_report.append(sub_total_Authorization)
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)

                    context = {'form': form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                    return render(request, 'report_app/employee_report/projection_index.html', context) 
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms(request.POST)
 
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    company_info=branch_models.Branches.objects.get(id= branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id).order_by('priority')
                    
                    department_temp=[]
                    grant_total=0
                    foop=0
                    
                    for department in department_list:
                        designation_list=designation_models.Designations.objects.filter(department__id=department.id,branch__id=branch_id.id)
                        
                        sub_total_Authorization=0
                        foop +=1
                        
                        Authorization=0
                        for designation in designation_list :
                            sub_total=0
                            # Authorization=0
                            try:
                                projection=employee_projection_models.EmployeeProjection.objects.get(designation__id=designation.id,branch__id=branch_id.id)
                            except:
                                projection=None
                            if projection:
                                Authorization=projection.manpower
                            sub_total_Authorization =Authorization
                            employee_list=employee_models.Employees.objects.filter(designation__id=designation.id,emplyment_status='running',branch__id=branch_id.id).order_by('employee_code')
                            bank_salary_list=[]
                            
                            for employee in employee_list:
                                sub_total +=1
                                salary_report=[]
                                if foop ==1:
                                    salary_report.append(employee.department.name_en)
                                # elif foop==2:
                                #     print(employee.department.name_en)
                                #     salary_report.append(employee.department.name_en)
                                else:
                                    salary_report.append('A')
                                foop=0
                                salary_report.append(employee.name_en)
                                salary_report.append(len(employee_list))
                                salary_report.append(Authorization)
                                salary_report.append(employee.designation)
                                salary_report.append(len(employee_list)-Authorization)
                                salary_report.append(employee.joining_date)
                                salary_report.append(employee.gross_salary)
                                salary_report.append(sub_total_Authorization)
                                bank_salary_list.append(salary_report)
                            if employee_list:
                                bank_salary_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(bank_salary_list)

                    context = {'form': form,'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total}
                    return render(request, 'report_app/employee_report/projection_index.html', context) 

        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserAdminSearchForms()
                date_form=bank_salary_report_forms.SalaryYearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
                
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                
                context = {'form': form,}
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                context = {'form': form,}
            elif request.user.user_type == 'Branch':
                company_info=branch_models.Branches.objects.get(id= request.user.branch.id)
                department_list=department_models.Departments.objects.filter(branch__id=request.user.branch.id).order_by('priority')
                    
               
                department_temp=[]
                grant_total=0
                foop=0
                
                for department in department_list:
                    # print("deper",department)
                    designation_list=designation_models.Designations.objects.filter(department__id=department.id,branch__id=request.user.branch.id).order_by('priority')
                    
                    sub_total_Authorization=0
                    foop =1
                    
                    Authorization=0
                    for designation in designation_list :
                        sub_total=0
                    
                        
                        try:
                            projection=employee_projection_models.EmployeeProjection.objects.get(designation__id=designation.id,branch__id=request.user.branch.id)
                        except:
                            projection=None
                        if projection:
                            Authorization=projection.manpower
                        sub_total_Authorization =Authorization
                        employee_list=employee_models.Employees.objects.filter(designation__id=designation.id,emplyment_status='running',branch__id=request.user.branch.id)
                        bank_salary_list=[]
                        
                        for employee in employee_list:
                            sub_total +=1
                            salary_report=[]
                          
                            if foop ==1:
                                salary_report.append(employee.department.name_en)
                               
                            # elif foop==2:
                            #     print(employee.department.name_en)
                            #     salary_report.append(employee.department.name_en)
                            else:
                                salary_report.append('A')
                            foop=0
                            salary_report.append(employee.name_en)
                            salary_report.append(len(employee_list))
                            salary_report.append(Authorization)
                            salary_report.append(employee.designation)
                            salary_report.append(len(employee_list)-Authorization)
                            salary_report.append(employee.joining_date)
                            salary_report.append(employee.gross_salary)
                            salary_report.append(sub_total_Authorization)
                            bank_salary_list.append(salary_report)
                        if employee_list:
                            bank_salary_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(bank_salary_list)
               
                context = {'company_info':company_info,'bank_salary_list':bank_salary_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                return render(request, 'report_app/employee_report/projection_index.html', context)   
            context = {'form': form,'user_permission_list':user_permission_list}
            return render(request, 'report_app/employee_report/projection_index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
