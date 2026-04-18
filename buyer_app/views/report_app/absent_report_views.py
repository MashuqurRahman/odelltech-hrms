import pandas 
from django.shortcuts import render
from report_app.forms import attedance_general_report_forms, global_forms,eid_bonus_report_forms,intime_outtime_missing_report_forms,absent_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models
from attendance_app.models import attendance_log_models
# from . import global_function
from buyer_app.views.report_app import global_function
from hr_app.models import holiday_setup_models, leave_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.urls import reverse

from permission_app.views import permission_function

from django.contrib import messages
from django.http import HttpResponseRedirect



@login_required
def absent_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'absent_Report' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms(request.POST)
                date_form=absent_report_forms.AbsentReportForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    
                    sister_organization_id = form.cleaned_data['sister_organization']
                   
                    branch_id = form.cleaned_data['branch']
                   
                    date=date_form.cleaned_data['date']
                   
                    work_place=date_form.cleaned_data['Work_place']
                    
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,emplyment_status='running').filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,emplyment_status='running')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                            except:
                                log_list=None
                            
                            if log_list == None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                all_absent_list.append(absent_report)
                            elif log_list != None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report_list=global_function.day_of_status(log_list)
                                if absent_report_list=='A':
                                    all_absent_list.append(absent_report)              
                        
                        #messages.success(request, 'Success: Mercy Time created!!')
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'all_absent_list':all_absent_list}
                        return render(request, 'buyer_app/report_app/absent_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id,emplyment_status='running').filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id,emplyment_status='running')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                            except:
                                log_list=None
                            
                            if log_list == None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                all_absent_list.append(absent_report)
                            elif log_list != None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report_list=global_function.day_of_status(log_list)
                                if absent_report_list=='A':
                                    all_absent_list.append(absent_report)              
                       
                        context = {'form': form,'date_form':date_form,'all_absent_list':all_absent_list,'company_info':company_info,}
                        return render(request, 'buyer_app/report_app/absent_report/index.html', context)   
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms(request.POST)
                date_form=absent_report_forms.AbsentReportForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                 
                    sister_organization_id = form.cleaned_data['sister_organization']
                 
                    branch_id = form.cleaned_data['branch']
              
                    date=date_form.cleaned_data['date']
                    work_place=date_form.cleaned_data['Work_place']
                    
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,emplyment_status='running').filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,emplyment_status='running')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                            except:
                                log_list=None
                           
                            if log_list == None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                all_absent_list.append(absent_report)
                            elif log_list != None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report_list=global_function.day_of_status(log_list)
                                if absent_report_list=='A':
                                    all_absent_list.append(absent_report)              
                        #messages.success(request, 'Success: Mercy Time created!!')
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'all_absent_list':all_absent_list}
                        return render(request, 'buyer_app/report_app/absent_report/index.html', context)    
                    if department_id != None and designation_id != None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id,emplyment_status='running').filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id,emplyment_status='running')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                           
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                            except:
                                log_list=None
                            
                            if log_list == None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                all_absent_list.append(absent_report)
                            elif log_list != None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report_list=global_function.day_of_status(log_list)
                                if absent_report_list=='A':
                                    all_absent_list.append(absent_report)              
                        
                        context = {'form': form,'date_form':date_form,'all_absent_list':all_absent_list,'company_info':company_info,}
                        return render(request, 'buyer_app/report_app/absent_report/index.html', context) 
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms(request.POST)
                date_form=absent_report_forms.AbsentReportForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    
                    sister_organization_id = request.user.sister_organization
                   
                    branch_id = form.cleaned_data['branch']
                   
                    date=date_form.cleaned_data['date']
                    work_place=date_form.cleaned_data['Work_place']
                    
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,emplyment_status='running').filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,emplyment_status='running')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                           
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                            except:
                                log_list=None
                            
                            if log_list == None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                all_absent_list.append(absent_report)
                            elif log_list != None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report_list=global_function.day_of_status(log_list)
                                if absent_report_list=='A':
                                    all_absent_list.append(absent_report)              
                        
                        #messages.success(request, 'Success: Mercy Time created!!')
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'all_absent_list':all_absent_list}
                        return render(request, 'buyer_app/report_app/absent_report/index.html', context)    
                    if department_id != None and designation_id != None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id,emplyment_status='running').filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id,emplyment_status='running')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                           
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                            except:
                                log_list=None
                            
                            if log_list == None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                all_absent_list.append(absent_report)
                            elif log_list != None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report_list=global_function.day_of_status(log_list)
                                if absent_report_list=='A':
                                    all_absent_list.append(absent_report)              
                        
                        context = {'form': form,'date_form':date_form,'all_absent_list':all_absent_list,'company_info':company_info,}
                        return render(request, 'buyer_app/report_app/absent_report/index.html', context) 
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms(request.POST)
                date_form=absent_report_forms.AbsentReportForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    
                    sister_organization_id = request.user.sister_organization
                   
                    branch_id = request.user.branch
                    
                    date=date_form.cleaned_data['date']
                    work_place=date_form.cleaned_data['Work_place']
                    
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,emplyment_status='running').filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,emplyment_status='running')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                            except:
                                log_list=None
                          
                            if log_list == None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                all_absent_list.append(absent_report)
                            elif log_list != None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report_list=global_function.day_of_status(log_list)
                                if absent_report_list=='A':
                                    all_absent_list.append(absent_report)              
                        
                        #messages.success(request, 'Success: Mercy Time created!!')
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'all_absent_list':all_absent_list}
                        return render(request, 'buyer_app/report_app/absent_report/index.html', context)    
                    if department_id != None and designation_id != None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id,emplyment_status='running').filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id,emplyment_status='running')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                            except:
                                log_list=None
                           
                            if log_list == None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                all_absent_list.append(absent_report)
                            elif log_list != None:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report_list=global_function.day_of_status(log_list)
                                if absent_report_list=='A':
                                    all_absent_list.append(absent_report)              
                        
                        context = {'form': form,'date_form':date_form,'all_absent_list':all_absent_list,'company_info':company_info,'user_permission_list':user_permission_list}
                        return render(request, 'buyer_app/report_app/absent_report/index.html', context)  
        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms()
                date_form=absent_report_forms.AbsentReportForm()
               
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=absent_report_forms.AbsentReportForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=absent_report_forms.AbsentReportForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=absent_report_forms.AbsentReportForm()
                context = {'form': form,'date_form':date_form}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'buyer_app/report_app/absent_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html')