import pandas 
from django.shortcuts import render
from ..forms import attedance_general_report_forms, global_forms,eid_bonus_report_forms,intime_outtime_missing_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models,working_place_models
from attendance_app.models import attendance_log_models
from . import global_function
from hr_app.models import holiday_setup_models, leave_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.urls import reverse

from permission_app.views import permission_function
import datetime
from django.contrib import messages
from django.http import HttpResponseRedirect
from datetime import date
import math
@login_required
def today_present_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'today_present_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    today=datetime.date.today()
                    work_place=form.cleaned_data['work_place']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None and work_place == None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch_id.id)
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
                            department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                            for department in department_list:
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=working,department__id=department.id,emplyment_status = 'running')
                                temp_list=[]
                                sub_total=0
                                for employee in employee_list:
                                    report_list=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                        status = global_function.day_of_status_today(log_list)
                                    except:
                                        log_list=None
                                    if log_list != None:
                                        report_list.append(employee.department)
                                        report_list.append(employee.working_place)
                                        report_list.append(employee.employee_code)
                                        report_list.append(employee.name_en)
                                        d_salary=(employee.gross_salary/30)
                                        report_list.append(math.floor(d_salary))
                                        report_list.append(employee.designation)
                                        report_list.append(log_list.in_time.time())
                                        report_list.append(log_list.shift)
                                        report_list.append(status)
                                        report_list.append(len(employee_list))
                                        temp_list.append( report_list)
                                        if employee_list:
                                            sub_total+=math.floor(d_salary)
                                            
                                if employee_list:
                                    temp_list.append(sub_total)
                                    grant_total+=sub_total
                                    department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context)  
                    elif department_id == None and designation_id == None and work_place != None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                        for department in department_list:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=work_place.id,department__id=department.id,emplyment_status = 'running')
                            temp_list=[]
                            sub_total=0
                            for employee in employee_list:
                                report_list=[]
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                    status = global_function.day_of_status_today(log_list)
                                except:
                                    log_list=None
                                if log_list != None:
                                    report_list.append(employee.department)
                                    report_list.append(employee.working_place)
                                    report_list.append(employee.employee_code)
                                    report_list.append(employee.name_en)
                                    d_salary=(employee.gross_salary/30)
                                    report_list.append(math.floor(d_salary))
                                    report_list.append(employee.designation)
                                    report_list.append(log_list.in_time.time())
                                    report_list.append(log_list.shift)
                                    report_list.append(status)
                                    report_list.append(len(employee_list))
                                    temp_list.append( report_list)
                                    if employee_list:
                                        sub_total+=math.floor(d_salary)
                            if employee_list:
                                temp_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context)    
                    elif department_id != None and designation_id == None and work_place==None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,emplyment_status = 'running')
                        temp_list=[]
                        sub_total=0
                        for employee in employee_list:
                            report_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                status = global_function.day_of_status_today(log_list)
                            except:
                                log_list=None
                            if log_list != None:
                                report_list.append(employee.department)
                                report_list.append(employee.working_place)
                                report_list.append(employee.employee_code)
                                report_list.append(employee.name_en)
                                d_salary=(employee.gross_salary/30)
                                report_list.append(math.floor(d_salary))
                                report_list.append(employee.designation)
                                report_list.append(log_list.in_time.time())
                                report_list.append(log_list.shift)
                                report_list.append(status)
                                report_list.append(len(employee_list))
                                temp_list.append( report_list)
                                if employee_list:
                                    sub_total+=math.floor(d_salary)
                                    
                        if employee_list:
                            temp_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context) 
                    elif department_id != None and designation_id != None and work_place==None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,designation__id=designation_id.id,emplyment_status = 'running')
                        temp_list=[]
                        sub_total=0
                        for employee in employee_list:
                            report_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                status = global_function.day_of_status_today(log_list)
                            except:
                                log_list=None
                            if log_list != None:
                                report_list.append(employee.department)
                                report_list.append(employee.working_place)
                                report_list.append(employee.employee_code)
                                report_list.append(employee.name_en)
                                d_salary=(employee.gross_salary/30)
                                report_list.append(math.floor(d_salary))
                                report_list.append(employee.designation)
                                report_list.append(log_list.in_time.time())
                                report_list.append(log_list.shift)
                                report_list.append(status)
                                report_list.append(len(employee_list))
                                temp_list.append( report_list)
                                if employee_list:
                                    sub_total+=math.floor(d_salary)
                                    
                        if employee_list:
                            temp_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context) 
            elif request.user.user_type=='Mother_Organization_admin':
                form=global_forms.MotherAdminSearchLineWiseForms(request.POST)
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    today=datetime.date.today()
                    work_place=form.cleaned_data['work_place']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None and work_place == None :
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch_id.id)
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
                            department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                            for department in department_list:
                                
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=working,department__id=department.id,emplyment_status = 'running')
                                temp_list=[]
                                sub_total=0
                                for employee in employee_list:
                                    report_list=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                        status = global_function.day_of_status_today(log_list)
                                    except:
                                        log_list=None
                                    if log_list != None:
                                        report_list.append(employee.department)
                                        report_list.append(employee.working_place)
                                        report_list.append(employee.employee_code)
                                        report_list.append(employee.name_en)
                                        d_salary=(employee.gross_salary/30)
                                        report_list.append(math.floor(d_salary))
                                        report_list.append(employee.designation)
                                        report_list.append(log_list.in_time.time())
                                        report_list.append(log_list.shift)
                                        report_list.append(status)
                                        report_list.append(len(employee_list))
                                        temp_list.append( report_list)
                                        if employee_list:
                                            sub_total+=math.floor(d_salary)
                                            
                                if employee_list:
                                    temp_list.append(sub_total)
                                    grant_total+=sub_total
                                    department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context)   
                    elif department_id != None and designation_id == None and work_place == None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,emplyment_status = 'running')
                        temp_list=[]
                        sub_total=0
                        for employee in employee_list:
                            report_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                status = global_function.day_of_status_today(log_list)
                            except:
                                log_list=None
                            if log_list != None:
                                report_list.append(employee.department)
                                report_list.append(employee.working_place)
                                report_list.append(employee.employee_code)
                                report_list.append(employee.name_en)
                                d_salary=(employee.gross_salary/30)
                                report_list.append(math.floor(d_salary))
                                report_list.append(employee.designation)
                                report_list.append(log_list.in_time.time())
                                report_list.append(log_list.shift)
                                report_list.append(status)
                                report_list.append(len(employee_list))
                                temp_list.append( report_list)
                                if employee_list:
                                    sub_total+=math.floor(d_salary)
                                    
                        if employee_list:
                            temp_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context) 
                    elif department_id != None and designation_id != None and work_place == None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,designation__id=designation_id.id,emplyment_status = 'running')
                        temp_list=[]
                        sub_total=0
                        for employee in employee_list:
                            report_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                status = global_function.day_of_status_today(log_list)
                            except:
                                log_list=None
                            if log_list != None:
                                report_list.append(employee.department)
                                report_list.append(employee.working_place)
                                report_list.append(employee.employee_code)
                                report_list.append(employee.name_en)
                                d_salary=(employee.gross_salary/30)
                                report_list.append(math.floor(d_salary))
                                report_list.append(employee.designation)
                                report_list.append(log_list.in_time.time())
                                report_list.append(log_list.shift)
                                report_list.append(status)
                                report_list.append(len(employee_list))
                                temp_list.append( report_list)
                                if employee_list:
                                    sub_total+=math.floor(d_salary)
                                    
                        if employee_list:
                            temp_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context) 
                    elif department_id == None and designation_id == None and work_place != None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                        for department in department_list:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=work_place.id,department__id=department.id,emplyment_status = 'running')
                            temp_list=[]
                            sub_total=0
                            for employee in employee_list:
                                report_list=[]
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                    status = global_function.day_of_status_today(log_list)
                                except:
                                    log_list=None
                                if log_list != None:
                                    report_list.append(employee.department)
                                    report_list.append(employee.working_place)
                                    report_list.append(employee.employee_code)
                                    report_list.append(employee.name_en)
                                    d_salary=(employee.gross_salary/30)
                                    report_list.append(math.floor(d_salary))
                                    report_list.append(employee.designation)
                                    report_list.append(log_list.in_time.time())
                                    report_list.append(log_list.shift)
                                    report_list.append(status)
                                    report_list.append(len(employee_list))
                                    temp_list.append( report_list)
                                    if employee_list:
                                        sub_total+=math.floor(d_salary)
                            if employee_list:
                                temp_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context)    
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    today=datetime.date.today()
                    work_place=form.cleaned_data['work_place']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None and work_place == None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch_id.id)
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
                            department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                            for department in department_list:
                                
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=working,department__id=department.id,emplyment_status = 'running')
                                temp_list=[]
                                sub_total=0
                                for employee in employee_list:
                                    report_list=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                        status = global_function.day_of_status_today(log_list)
                                    except:
                                        log_list=None
                                    if log_list != None:
                                        report_list.append(employee.department)
                                        report_list.append(employee.working_place)
                                        report_list.append(employee.employee_code)
                                        report_list.append(employee.name_en)
                                        d_salary=(employee.gross_salary/30)
                                        report_list.append(math.floor(d_salary))
                                        report_list.append(employee.designation)
                                        report_list.append(log_list.in_time.time())
                                        report_list.append(log_list.shift)
                                        report_list.append(status)
                                        report_list.append(len(employee_list))
                                        temp_list.append( report_list)
                                        if employee_list:
                                            sub_total+=math.floor(d_salary)
                                            
                                if employee_list:
                                    temp_list.append(sub_total)
                                    grant_total+=sub_total
                                    department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context)     
                    elif department_id == None and designation_id == None and work_place != None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                        for department in department_list:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=work_place.id,department__id=department.id,emplyment_status = 'running')
                            temp_list=[]
                            sub_total=0
                            for employee in employee_list:
                                report_list=[]
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                    status = global_function.day_of_status_today(log_list)
                                except:
                                    log_list=None
                                if log_list != None:
                                    report_list.append(employee.department)
                                    report_list.append(employee.working_place)
                                    report_list.append(employee.employee_code)
                                    report_list.append(employee.name_en)
                                    d_salary=(employee.gross_salary/30)
                                    report_list.append(math.floor(d_salary))
                                    report_list.append(employee.designation)
                                    report_list.append(log_list.in_time.time())
                                    report_list.append(log_list.shift)
                                    report_list.append(status)
                                    report_list.append(len(employee_list))
                                    temp_list.append( report_list)
                                    if employee_list:
                                        sub_total+=math.floor(d_salary)
                            if employee_list:
                                temp_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context)  
                    elif department_id != None and designation_id != None and work_place == None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,designation__id=designation_id.id,emplyment_status = 'running')
                        temp_list=[]
                        sub_total=0
                        for employee in employee_list:
                            report_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                status = global_function.day_of_status_today(log_list)
                            except:
                                log_list=None
                            if log_list != None:
                                report_list.append(employee.department)
                                report_list.append(employee.working_place)
                                report_list.append(employee.employee_code)
                                report_list.append(employee.name_en)
                                d_salary=(employee.gross_salary/30)
                                report_list.append(math.floor(d_salary))
                                report_list.append(employee.designation)
                                report_list.append(log_list.in_time.time())
                                report_list.append(log_list.shift)
                                report_list.append(status)
                                report_list.append(len(employee_list))
                                temp_list.append( report_list)
                                if employee_list:
                                    sub_total+=math.floor(d_salary)
                                    
                        if employee_list:
                            temp_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context) 
                    elif department_id != None and designation_id == None and work_place == None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                        department_temp=[]
                        grant_total=0
                        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,emplyment_status = 'running')
                        temp_list=[]
                        sub_total=0
                        for employee in employee_list:
                            report_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                status = global_function.day_of_status_today(log_list)
                            except:
                                log_list=None
                            if log_list != None:
                                report_list.append(employee.department)
                                report_list.append(employee.working_place)
                                report_list.append(employee.employee_code)
                                report_list.append(employee.name_en)
                                d_salary=(employee.gross_salary/30)
                                report_list.append(math.floor(d_salary))
                                report_list.append(employee.designation)
                                report_list.append(log_list.in_time.time())
                                report_list.append(log_list.shift)
                                report_list.append(status)
                                report_list.append(len(employee_list))
                                temp_list.append( report_list)
                                if employee_list:
                                    sub_total+=math.floor(d_salary)
                                    
                        if employee_list:
                            temp_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context) 
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    today=datetime.date.today()
                    work_place=form.cleaned_data['work_place']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None and work_place == None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                       
                        department_temp=[]
                        grant_total=0
                        working_place=working_place_models.WorkingPlace.objects.filter(branch__id=request.user.branch.id)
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
                            department_list=department_models.Departments.objects.filter(branch__id=request.user.branch.id)
                            for department in department_list:
                                
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=working,department__id=department.id,emplyment_status = 'running')
                                temp_list=[]
                                sub_total=0
                                for employee in employee_list:
                                    report_list=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                        status = global_function.day_of_status_today(log_list)
                                    except:
                                        log_list=None
                                    if log_list != None:
                                        report_list.append(employee.department)
                                        report_list.append(employee.working_place)
                                        report_list.append(employee.employee_code)
                                        report_list.append(employee.name_en)
                                        d_salary=(employee.gross_salary/30)
                                        report_list.append(math.floor(d_salary))
                                        report_list.append(employee.designation)
                                        report_list.append(log_list.in_time.time())
                                        report_list.append(log_list.shift)
                                        report_list.append(status)
                                        report_list.append(len(employee_list))
                                        temp_list.append( report_list)
                                        if employee_list:
                                            sub_total+=math.floor(d_salary)
                                            
                                if employee_list:
                                    temp_list.append(sub_total)
                                    grant_total+=sub_total
                                    department_temp.append(temp_list) 
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context)   
                    elif department_id == None and designation_id == None and work_place != None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                       
                        department_temp=[]
                        grant_total=0
                        working_place=working_place_models.WorkingPlace.objects.filter(id=work_place.id)
                        working_temp=[]
                        i=0
                        for working  in working_place:
                            i+=1
                            working_temp.append(working)
   
                        for working  in working_temp:
                            department_list=department_models.Departments.objects.filter(branch__id=request.user.branch.id)
                            for department in department_list:
                                
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=working,department__id=department.id,emplyment_status = 'running')
                                temp_list=[]
                                sub_total=0
                                for employee in employee_list:
                                    report_list=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                        status = global_function.day_of_status_today(log_list)
                                    except:
                                        log_list=None
                                    if log_list != None:
                                        report_list.append(employee.department)
                                        report_list.append(employee.working_place)
                                        report_list.append(employee.employee_code)
                                        report_list.append(employee.name_en)
                                        d_salary=(employee.gross_salary/30)
                                        report_list.append(math.floor(d_salary))
                                        report_list.append(employee.designation)
                                        report_list.append(log_list.in_time.time())
                                        report_list.append(log_list.shift)
                                        report_list.append(status)
                                        report_list.append(len(employee_list))
                                        temp_list.append( report_list)
                                        if employee_list:
                                            sub_total+=math.floor(d_salary)
                                            
                                if employee_list:
                                    temp_list.append(sub_total)
                                    grant_total+=sub_total
                                    department_temp.append(temp_list) 
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context)   
                    elif department_id != None and designation_id != None and work_place == None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                       
                        department_temp=[]
                        grant_total=0
                        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,designation__id=designation_id.id,emplyment_status = 'running')
                        temp_list=[]
                        sub_total=0
                        for employee in employee_list:
                            report_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                status = global_function.day_of_status_today(log_list)
                            except:
                                log_list=None
                            if log_list != None:
                                report_list.append(employee.department)
                                report_list.append(None)
                                report_list.append(employee.employee_code)
                                report_list.append(employee.name_en)
                                d_salary=(employee.gross_salary/30)
                                report_list.append(math.floor(d_salary))
                                report_list.append(employee.designation)
                                report_list.append(log_list.in_time.time())
                                report_list.append(log_list.shift)
                                report_list.append(status)
                                report_list.append(len(employee_list))
                                temp_list.append( report_list)
                                if employee_list:
                                    sub_total+=math.floor(d_salary)
                                    
                        if employee_list:
                            temp_list.append(sub_total)
                            grant_total+=sub_total
                            department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context)   
                    elif department_id != None and designation_id == None and work_place == None:
                        total_present=1
                        company_info=branch_models.Branches.objects.get(id=branch_id.id)
                       
                        department_temp=[]
                        grant_total=0
                        department_list=department_models.Departments.objects.filter(id=department_id.id)
                        for department in department_list:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department.id,emplyment_status = 'running')
                            temp_list=[]
                            sub_total=0
                            for employee in employee_list:
                                report_list=[]
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=today,employee__id=employee.id,log_deleted = False)
                                    status = global_function.day_of_status_today(log_list)
                                except:
                                    log_list=None
                                if log_list != None:
                                    report_list.append(employee.department)
                                    report_list.append(None)
                                    report_list.append(employee.employee_code)
                                    report_list.append(employee.name_en)
                                    d_salary=(employee.gross_salary/30)
                                    report_list.append(math.floor(d_salary))
                                    report_list.append(employee.designation)
                                    report_list.append(log_list.in_time.time())
                                    report_list.append(log_list.shift)
                                    report_list.append(status)
                                    report_list.append(len(employee_list))
                                    temp_list.append( report_list)
                                    if employee_list:
                                        sub_total+=math.floor(d_salary)
                                        
                            if employee_list:
                                temp_list.append(sub_total)
                                grant_total+=sub_total
                                department_temp.append(temp_list)
                        context = {'form': form,'company_info':company_info,'department_temp':department_temp,'grant_total':grant_total,'total_present':total_present,'today':today}
                        return render(request, 'report_app/today_present_report/index.html',context)   
        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchLineWiseForms()
                context = {'form': form,}
            elif request.user.user_type=='Mother_Organization_admin':
                form=global_forms.MotherAdminSearchLineWiseForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                context = {'form': form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchLineWiseForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                context = {'form': form,}
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchLineWiseForms()
                form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                context = {'form': form}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,}
        return render(request, 'report_app/today_present_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')