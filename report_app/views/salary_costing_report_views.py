import pandas 
from django.shortcuts import render
from ..forms import attedance_general_report_forms, global_forms,eid_bonus_report_forms,intime_outtime_missing_report_forms,absent_report_forms,salary_costing_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models
from payroll_app.models import benefites_models,over_time_models
from attendance_app.models import attendance_log_models,working_shift_setup_models
from . import global_function
from hr_app.models import holiday_setup_models, leave_models, department_models, working_place_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.urls import reverse

from permission_app.views import permission_function

from django.contrib import messages
from django.http import HttpResponseRedirect

@login_required
def salary_costing_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'salary_costing_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms(request.POST)
                date_form=salary_costing_report_forms.PerdaySalaryCostingReportForm(request.POST)
                print('date',date_form)
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                   
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    print('dvd',date)
                    work_place=date_form.cleaned_data['Work_place']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id).filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id)
                      
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        print('employee_list',employee_list)
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                            except:
                                log_list=None
                            # print('log_list',log_list)
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                print('log_list',present)
                                if present == 1:
                                   
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                  
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)   
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id).filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id)
                      
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                    
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                  
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)  
                    elif department_id != None and designation_id == None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id).filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id)
                      
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                    
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)      
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms(request.POST)
                date_form=salary_costing_report_forms.PerdaySalaryCostingReportForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization.id
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    work_place=date_form.cleaned_data['Work_place']
                  
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id).filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                 
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)   
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id).filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id)
                      
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                    
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)  
                    elif department_id != None and designation_id == None:
                        
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,department__id=department_id.id).filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,department__id=department_id.id)
                      
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)

                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                   
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)     
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms(request.POST)
                date_form=salary_costing_report_forms.PerdaySalaryCostingReportForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization.id
                    sister_organization_id = request.user.sister_organization.id
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    work_place=date_form.cleaned_data['Work_place']
                    
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id).filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id)
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                    
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)   
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id).filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id)
                      
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                    
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)  
                    elif department_id != None and designation_id == None:
                        
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,department__id=department_id.id).filter(work_place__icontains=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,department__id=department_id.id)
                      
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id.id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)

                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                    
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)  
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':  
                form = global_forms.BranchAdminSearchForms(request.POST)
                date_form=salary_costing_report_forms.PerdaySalaryCostingReportForm(request.POST)
                date_form.fields['Work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization.id
                    sister_organization_id = request.user.sister_organization.id
                    branch_id = request.user.branch.id
                    date=date_form.cleaned_data['date']
                    work_place=date_form.cleaned_data['Work_place']
                    
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,working_place=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id)
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                    
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)   
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,department__id=department_id.id,designation__id=designation_id.id,working_place=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,department__id=department_id.id,designation__id=designation_id.id)
                      
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                    
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)  
                    elif department_id != None and designation_id == None:
                       
                        if work_place:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,department__id=department_id.id,working_place=work_place)
                        else:
                            employee_list=employee_models.Employees.objects.filter(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,department__id=department_id.id)
                      
                        try:
                            holiday=holiday_setup_models.Holidays.objects.get(mother_organization__id=mother_organization_id,sister_organization__id=sister_organization_id,branch__id=branch_id,date=date)
                        except:
                            holiday=None
                        salary_employee=[]
                        grand_total=0
                        
                        for employee in employee_list:
                            employee_salary_list=[]
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)

                            except:
                                log_list=None
                            if log_list:
                                present=global_function.per_day_present_costing(log_list,branch_id)
                                if present == 1:
                                    
                                    employee_salary_list.append(employee.name_en)
                                    employee_salary_list.append(employee.employee_code)
                                    employee_salary_list.append(employee.department)
                                    employee_salary_list.append(employee.designation)
                                    salary=(employee.gross_salary)/30
                                    salary=round(salary)
                                    employee_salary_list.append(salary)
                                    if employee.over_time=='Eligible':
                                        if employee.shift_name.overtime_counting_process== 'minute_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh
                                                mm=mm
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            employee_salary_list.append(over_time_hour)
                                            munite=int(munite)
                                        elif employee.shift_name.overtime_counting_process == 'hour_wise':
                                            over_time=global_function.per_day_over_time(log_list,holiday)
                                            mm,ss=divmod(over_time, 60)
                                            munite=mm
                                            hh,mm = divmod(mm, 60)
                                            if mm<employee.shift_name.overtime_counting_mintue:
                                                mm=0
                                            elif mm>=employee.shift_name.overtime_counting_mintue:
                                                hh=hh+1
                                                mm=0
                                            over_time_hour= str('{}:{}'.format(int(hh),int(mm)))
                                            hour=int(hh)
                                            munite=hour*60
                                            munite=int(munite)
                                            employee_salary_list.append(over_time_hour)
                                        over_time_calculation=over_time_models.OverTimeSetup.objects.get(branch__id=employee.branch.id)
                                        gross=employee.gross_salary
                                        salary=round(gross/30)
                                        basic=global_function.basic_calculation(employee)
                                        food=global_function.food_allowance(employee)
                                        conveyance=global_function.conveyance_allowance(employee)
                                        medical=global_function.medical_allowance(employee)
                                        gross_without_benefit=gross-food-conveyance-medical
                                        over_time_taka=global_function.over_time_taka(munite, basic, gross, gross_without_benefit, over_time_calculation)
                                        employee_salary_list.append(over_time_taka['overtime_payable'])
                                        employee_salary_list.append(over_time_taka['over_time_rate'])
                                        total=salary+over_time_taka['overtime_payable']
                                        grand_total+=total
                                        employee_salary_list.append(total)
                                        salary_employee.append(employee_salary_list)
                                    elif employee.over_time=='Ineligible':
                                        over_time_hour=0
                                        employee_salary_list.append(over_time_hour)
                                        overtime_payable=0
                                        employee_salary_list.append(overtime_payable)
                                        over_time_rate=0
                                        employee_salary_list.append(over_time_rate)
                                        grand_total+=salary
                                        employee_salary_list.append(salary)
                                        salary_employee.append(employee_salary_list)          
                        
                        context = {'form': form,'date_form':date_form,'salary_employee':salary_employee,'grand_total':grand_total}
                        return render(request, 'report_app/salary_costing/index.html', context)      
        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms()
                date_form=salary_costing_report_forms.PerdaySalaryCostingReportForm()
               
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
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = global_forms.BranchAdminSearchForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=salary_costing_report_forms.PerdaySalaryCostingReportForm()
                date_form.fields['Work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                context = {'form': form,'date_form':date_form}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'report_app/salary_costing/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')