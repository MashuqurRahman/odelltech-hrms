import pandas 
from django.shortcuts import render
from ..forms import attedance_general_report_forms, global_forms,eid_bonus_report_forms,intime_outtime_missing_report_forms,absent_report_forms,bank_salary_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models
from attendance_app.models import attendance_log_models
from . import global_function
from hr_app.models import holiday_setup_models, leave_models, department_models
from payroll_app.models import payroll_models,bonus_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.urls import reverse

from permission_app.views import permission_function

from django.contrib import messages
from django.http import HttpResponseRedirect
import math


@login_required
def eid_bonus_bank_salary_report(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'bank_salary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                search_form= eid_bonus_report_forms.SuperUserEidBonusReportForm(request.POST)
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
                if form.is_valid() and search_form.is_valid():
                    mother_organization_id = search_form.cleaned_data['mother_organization']
                    sister_organization_id = search_form.cleaned_data['sister_organization']
                    branch_id = search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grant_total=0
                    for department in department_list:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,employee__department__id=department.id)
                        eid_bank_list=[]
                        sub_total=0
                        for employee in eid_bonus_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            total_payable=math.floor(employee.amount)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.employee.department)
                            salary_report.append(employee.employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
                            eid_bank_list.append(salary_report)
                        if eid_bonus_list:
                            eid_bank_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(eid_bank_list)
                    context = {'form': form,'search_form':search_form,'company_info':company_info,'eid_bank_list':eid_bank_list,'department_temp':department_temp,'grant_total':grant_total}
                    return render(request, 'report_app/eid_bonus_bank_sheet/index.html', context)  
            elif request.user.user_type=='Mother_Organization_admin':
                search_form= eid_bonus_report_forms.MotherUserEidBonusReportForm(request.POST)
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
  

                if form.is_valid() and search_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = search_form.cleaned_data['sister_organization']
                    branch_id = search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grant_total=0
                    for department in department_list:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,employee__department__id=department.id)
                        eid_bank_list=[]
                        sub_total=0
                        for employee in eid_bonus_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            total_payable=math.floor(employee.amount)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.employee.department)
                            salary_report.append(employee.employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
                            eid_bank_list.append(salary_report)
                        if eid_bonus_list:
                            eid_bank_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(eid_bank_list)
                    context = {'form': form,'search_form':search_form,'company_info':company_info,'eid_bank_list':eid_bank_list,'department_temp':department_temp,'grant_total':grant_total}
                    return render(request, 'report_app/eid_bonus_bank_sheet/index.html', context) 
            elif request.user.user_type=='Sister_Organization_admin':
                search_form= eid_bonus_report_forms.SisterUserEidBonusReportForm(request.POST)
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)

                if form.is_valid() and search_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grant_total=0
                    for department in department_list:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,employee__department__id=department.id)
                        eid_bank_list=[]
                        sub_total=0
                        for employee in eid_bonus_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            
                            total_payable=math.floor(employee.amount)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.employee.department)
                            salary_report.append(employee.employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
                            eid_bank_list.append(salary_report)
                        if eid_bonus_list:
                            eid_bank_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(eid_bank_list)
                    context = {'form': form,'search_form':search_form,'company_info':company_info,'eid_bank_list':eid_bank_list,'department_temp':department_temp,'grant_total':grant_total}
                    return render(request, 'report_app/eid_bonus_bank_sheet/index.html', context) 
            elif request.user.user_type == 'Branch':
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    cateroty=form.cleaned_data['category']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grant_total=0
                    for department in department_list:
                        if cateroty:
                            eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,employee__department__id=department.id,day=cateroty).order_by('employee__employee_code')
                        else:
                            eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,employee__department__id=department.id).order_by('employee__employee_code')
                        eid_bank_list=[]
                        sub_total=0
                        for employee in eid_bonus_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            total_payable=math.floor(employee.amount)
                            if total_payable < 0:
                                total_payable =0
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.employee.department)
                            salary_report.append(employee.employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
                            eid_bank_list.append(salary_report)
                        if eid_bonus_list:
                            eid_bank_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(eid_bank_list)
                    context = {'form': form,'company_info':company_info,'eid_bank_list':eid_bank_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                    return render(request, 'report_app/eid_bonus_bank_sheet/index.html', context)    
        else:
            if request.user.is_superuser==True:
                search_form = eid_bonus_report_forms.SuperUserEidBonusReportForm()
                form = eid_bonus_report_forms.EidBonusReportForm()
                context = {'form': form,'search_form':search_form }
                return render(request, 'report_app/eid_bonus_bank_sheet/index.html', context)
            elif request.user.user_type=='Mother_Organization_admin':
                search_form= eid_bonus_report_forms.MotherUserEidBonusReportForm()
                form = eid_bonus_report_forms.EidBonusReportForm()
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                context = {'form': form,'search_form':search_form}
                return render(request, 'report_app/eid_bonus_bank_sheet/index.html', context)
            elif request.user.user_type=='Sister_Organization_admin':
                search_form= eid_bonus_report_forms.SisterUserEidBonusReportForm()
                form = eid_bonus_report_forms.EidBonusReportForm()
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                context = {'form': form,'search_form':search_form,}
                return render(request, 'report_app/eid_bonus_bank_sheet/index.html', context)
            elif request.user.user_type == 'Branch':
                form = eid_bonus_report_forms.EidBonusReportForm()
                context = {'form': form,'user_permission_list':user_permission_list}
                return render(request, 'report_app/eid_bonus_bank_sheet/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')

@login_required
def eid_bonus_final_bank_salary_report(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'bank_salary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                search_form= eid_bonus_report_forms.SuperUserEidBonusReportForm(request.POST)
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
                if form.is_valid() and search_form.is_valid():
                    mother_organization_id = search_form.cleaned_data['mother_organization']
                    sister_organization_id = search_form.cleaned_data['sister_organization']
                    branch_id = search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grant_total=0
                    for department in department_list:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,employee__department__id=department.id)
                        eid_bank_list=[]
                        sub_total=0
                        for employee in eid_bonus_list:
                            salary_report=[]
                            salary_report.append(employee.employee.department.name_en)
                            total_payable=math.floor(employee.amount)
                            sub_total+=total_payable
                            salary_report.append(sub_total)
                            salary_report.append(total_payable)
                            salary_report.append(employee.employee.name_en)
                            salary_report.append(employee.employee.employee_code)
                            salary_report.append(employee.employee.department)
                            salary_report.append(employee.employee.designation)
                            salary_report.append(employee.employee.rocket_number)
                            salary_report.append(employee.employee.bank_ac)
                            eid_bank_list.append(salary_report)
                        if eid_bonus_list:
                            eid_bank_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(eid_bank_list)
                    context = {'form': form,'search_form':search_form,'company_info':company_info,'eid_bank_list':eid_bank_list,'department_temp':department_temp,'grant_total':grant_total}
                    return render(request, 'report_app/eid_bonus_bank_sheet/final_bank_sheet.html', context)  
            elif request.user.user_type=='Mother_Organization_admin':
                search_form= eid_bonus_report_forms.MotherUserEidBonusReportForm(request.POST)
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
  

                if form.is_valid() and search_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = search_form.cleaned_data['sister_organization']
                    branch_id = search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    cateroty=form.cleaned_data['category']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grant_total=0

                    if cateroty:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,day=cateroty).order_by('employee__employee_code')
                    else:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name).order_by('employee__employee_code')
                    eid_bank_list=[]
                    sub_total=0
                    for employee in eid_bonus_list:
                        salary_report=[]
                        salary_report.append(employee.employee.department.name_en)
                        total_payable=math.floor(employee.amount)
                        sub_total+=total_payable
                        salary_report.append(sub_total)
                        salary_report.append(total_payable)
                        salary_report.append(employee.employee.name_en)
                        salary_report.append(employee.employee.employee_code)
                        salary_report.append(employee.employee.department)
                        salary_report.append(employee.employee.designation)
                        salary_report.append(employee.employee.rocket_number)
                        salary_report.append(employee.employee.bank_ac)
                        eid_bank_list.append(salary_report)
                    if eid_bonus_list:
                        eid_bank_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(eid_bank_list)
                    context = {'form': form,'search_form':search_form,'company_info':company_info,'eid_bank_list':eid_bank_list,'department_temp':department_temp,'grant_total':grant_total}
                    return render(request, 'report_app/eid_bonus_bank_sheet/final_bank_sheet.html', context) 
                else:
                    context = {'form': form,'search_form':search_form}
                    return render(request, 'report_app/eid_bonus_bank_sheet/final_bank_sheet.html', context)
            elif request.user.user_type=='Sister_Organization_admin':
                search_form= eid_bonus_report_forms.SisterUserEidBonusReportForm(request.POST)
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)

                if form.is_valid() and search_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = search_form.cleaned_data['branch']
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grant_total=0
                
                    eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name)
                    eid_bank_list=[]
                    sub_total=0
                    for employee in eid_bonus_list:
                        salary_report=[]
                        salary_report.append(employee.employee.department.name_en)
                        
                        total_payable=math.floor(employee.amount)
                        sub_total+=total_payable
                        salary_report.append(sub_total)
                        salary_report.append(total_payable)
                        salary_report.append(employee.employee.name_en)
                        salary_report.append(employee.employee.employee_code)
                        salary_report.append(employee.employee.department)
                        salary_report.append(employee.employee.designation)
                        salary_report.append(employee.employee.rocket_number)
                        salary_report.append(employee.employee.bank_ac)
                        eid_bank_list.append(salary_report)
                    if eid_bonus_list:
                        eid_bank_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(eid_bank_list)
                    context = {'form': form,'search_form':search_form,'company_info':company_info,'eid_bank_list':eid_bank_list,'department_temp':department_temp,'grant_total':grant_total}
                    return render(request, 'report_app/eid_bonus_bank_sheet/final_bank_sheet.html', context) 
            elif request.user.user_type == 'Branch':
                form = eid_bonus_report_forms.EidBonusReportForm(request.POST)
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    year = int(form.cleaned_data['year'])
                    eid_name=form.cleaned_data['eid_name']
                    cateroty=form.cleaned_data['category']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grant_total=0
                    if cateroty:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name,day=cateroty).order_by('employee__employee_code')
                    else:
                        eid_bonus_list=bonus_models.Bonus.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,year=year,bonus_type='eid_bouns',eid_name=eid_name).order_by('employee__employee_code')
                    eid_bank_list=[]
                    sub_total=0
                    for employee in eid_bonus_list:
                        salary_report=[]
                        salary_report.append(employee.employee.department.name_en)
                        total_payable=math.floor(employee.amount)
                        if total_payable < 0:
                            total_payable =0
                        sub_total+=total_payable
                        salary_report.append(sub_total)
                        salary_report.append(total_payable)
                        salary_report.append(employee.employee.name_en)
                        salary_report.append(employee.employee.employee_code)
                        salary_report.append(employee.employee.department)
                        salary_report.append(employee.employee.designation)
                        salary_report.append(employee.employee.rocket_number)
                        salary_report.append(employee.employee.bank_ac)
                        eid_bank_list.append(salary_report)
                    if eid_bonus_list:
                        eid_bank_list.append(sub_total)
                        grant_total+=sub_total
                        department_temp.append(eid_bank_list)
                    context = {'form': form,'company_info':company_info,'eid_bank_list':eid_bank_list,'department_temp':department_temp,'grant_total':grant_total,'user_permission_list':user_permission_list}
                    return render(request, 'report_app/eid_bonus_bank_sheet/final_bank_sheet.html', context)    
        else:
            if request.user.is_superuser==True:
                search_form = eid_bonus_report_forms.SuperUserEidBonusReportForm()
                form = eid_bonus_report_forms.EidBonusReportForm()
                context = {'form': form,'search_form':search_form }
                return render(request, 'report_app/eid_bonus_bank_sheet/final_bank_sheet.html', context)
            elif request.user.user_type=='Mother_Organization_admin':
                print('sddsvd')
                search_form= eid_bonus_report_forms.MotherUserEidBonusReportForm()
                form = eid_bonus_report_forms.EidBonusReportForm()
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                context = {'form': form,'search_form':search_form}
                return render(request, 'report_app/eid_bonus_bank_sheet/final_bank_sheet.html', context)
            elif request.user.user_type=='Sister_Organization_admin':
                search_form= eid_bonus_report_forms.SisterUserEidBonusReportForm()
                form = eid_bonus_report_forms.EidBonusReportForm()
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                context = {'form': form,'search_form':search_form,}
                return render(request, 'report_app/eid_bonus_bank_sheet/final_bank_sheet.html', context)
            elif request.user.user_type == 'Branch':
                form = eid_bonus_report_forms.EidBonusReportForm()
                context = {'form': form,'user_permission_list':user_permission_list}
                return render(request, 'report_app/eid_bonus_bank_sheet/final_bank_sheet.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')