from calendar import monthrange
import datetime
from django.shortcuts import render
from attendance_app.models import attendance_log_models,working_shift_setup_models
from hr_app.models import employee_models, designation_models,department_models,working_place_models
from ..forms import  global_forms,ot_holder_employee_report_forms,ot_summary_report_forms
# from hr_app.views import global_function
from report_app.views import global_function
from mother_organization_app.models import branch_models,sister_organization_models
from django.contrib.auth.decorators import login_required
from permission_app.views import permission_function
from datetime import datetime
from datetime import timedelta
from django.contrib import messages



@login_required
def ot_holder_employee_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_summary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = ot_holder_employee_report_forms.SuperUserSearchForms(request.POST)
                date_form = ot_holder_employee_report_forms.DateWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    department = form.cleaned_data['department']
                    # print(department_id)
                    date=date_form.cleaned_data['date']
                    work_place=date_form.cleaned_data['Work_place']
                    form_time=date_form.cleaned_data['from_time']
                    print('form_time',form_time)
                    to_time=date_form.cleaned_data['to_time']
                    print('to_time',to_time)
                    filter_time = datetime.strptime('00:00:00', '%H:%M:%S')
                    filter_time=filter_time.time()
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    # shift_time=working_shift_setup_models.WorkingShiftSetup.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    # print(shift_time.start_time < form_time)
                    # if form_time < shift_time.end_time and shift_time.start_time < form_time:
                    #     messages.error(request, 'error: invalid Time Input !!')
                    #     context = {'form': form,'date_form':date_form}
                    #     return render(request, 'report_app/ot_holder/index.html', context)    
                    # else:
                    if work_place == None:
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        department_temp=[]
                        for department in department_list:
                            if work_place:
                                employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id).filter(work_place__icontains=work_place)
                            else:
                                employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id)
                                employee_info=[]
                                
                            for employee in employee_list:
                                if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                    # print(employee)
                                    employee_temp=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                                    except:
                                        log_list=None
                                    if log_list:
                                        #print(log_list.out_time)
                                        if log_list.out_time.time()>form_time and log_list.out_time.time()<to_time:
                                            # print(employee)
                                            employee_temp.append(employee.name_en)
                                            employee_temp.append(employee.department.name_en)
                                            employee_temp.append(employee.employee_code)
                                            employee_temp.append(employee.working_place)
                                            employee_temp.append(log_list.out_time.time())
                                            department_temp.append(employee_temp)

                    
                        #print(department_temp)
                        context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,}
                        return render(request, 'report_app/ot_holder/index.html',context) 
                    elif work_place != None:
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,id=department.id)
                        department_temp=[]
                        for department in department_list:
                            if work_place:
                                employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id).filter(work_place__icontains=work_place)
                            else:
                                employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id)
                                employee_info=[]
                                
                            for employee in employee_list:
                                if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                    # print(employee)
                                    employee_temp=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                                    except:
                                        log_list=None
                                    if log_list:
                                        #print(log_list.out_time)
                                        if log_list.out_time.time()>form_time and log_list.out_time.time()<to_time:
                                            # print(employee)
                                            employee_temp.append(employee.name_en)
                                            employee_temp.append(employee.department.name_en)
                                            employee_temp.append(employee.employee_code)
                                            employee_temp.append(employee.working_place)
                                            employee_temp.append(log_list.out_time.time())
                                            department_temp.append(employee_temp)

                    
                        #print(department_temp)
                        context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,}
                        return render(request, 'report_app/ot_holder/index.html',context) 
            elif request.user.user_type=='Mother_Organization_admin':
                form = ot_holder_employee_report_forms.MotherAdminSearchForms(request.POST)
                date_form = ot_holder_employee_report_forms.DateWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    department = form.cleaned_data['department']
                    # print(department_id)
                    date=date_form.cleaned_data['date']
                    work_place=form.cleaned_data['work_place']
                    # work_place=None
                    form_time=date_form.cleaned_data['from_time']
                    # print('form_time',form_time)
                    to_time=date_form.cleaned_data['to_time']
                    # print('to_time',to_time)
                    filter_time = datetime.strptime('00:00:00', '%H:%M:%S')
                    filter_time=filter_time.time()
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    # shift_time=working_shift_setup_models.WorkingShiftSetup.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    # print(shift_time.start_time < form_time)
                    if department == None and work_place == None :
                        department_temp=[]
                        work_place_list=working_place_models.WorkingPlace.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        for work_place in work_place_list:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place__id=work_place.id)
                            employee_info=[]
                                
                            for employee in employee_list:
                                if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                    # print(employee)
                                    employee_temp=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                                    except:
                                        log_list=None
                                    if log_list:
                                        #print(log_list.out_time)
                                        if log_list.out_time.time()>form_time and log_list.out_time.time()<to_time:
                                            # print(employee)
                                            employee_temp.append(employee.name_en)
                                            employee_temp.append(employee.department.name_en)
                                            employee_temp.append(employee.employee_code)
                                            employee_temp.append(employee.working_place)
                                            employee_temp.append(log_list.out_time.time())
                                            department_temp.append(employee_temp)

                        #print(department_temp)
                        context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,}
                        return render(request, 'report_app/ot_holder/index.html',context) 
                    elif department != None and work_place ==None:
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,id=department.id)
                        department_temp=[]
                        for department in department_list:
                            employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id)
                            employee_info=[]
                            for employee in employee_list:
                                if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                    employee_temp=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                                    except:
                                        log_list=None
                                    if log_list:
                                        if log_list.out_time.time()>form_time and log_list.out_time.time()<to_time:
                                            employee_temp.append(employee.name_en)
                                            employee_temp.append(employee.department.name_en)
                                            employee_temp.append(employee.employee_code)
                                            employee_temp.append(employee.working_place)
                                            employee_temp.append(log_list.out_time.time())
                                            department_temp.append(employee_temp)
                        context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,}
                        return render(request, 'report_app/ot_holder/index.html',context)    
                    elif department == None and work_place !=None:
                        # department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,id=department.id)
                        department_temp=[]
                        # for department in department_list:
                        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place__id=work_place.id)
                        employee_info=[]
                        for employee in employee_list:
                            if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                employee_temp=[]
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                                except:
                                    log_list=None
                                if log_list:
                                    if log_list.out_time.time()>form_time and log_list.out_time.time()<to_time:
                                        employee_temp.append(employee.name_en)
                                        employee_temp.append(employee.department.name_en)
                                        employee_temp.append(employee.employee_code)
                                        employee_temp.append(employee.working_place)
                                        employee_temp.append(log_list.out_time.time())
                                        department_temp.append(employee_temp)
                        context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,}
                        return render(request, 'report_app/ot_holder/index.html',context)   
            elif request.user.user_type=='Sister_Organization_admin':
                form = ot_holder_employee_report_forms.SisterAdminSearchForms(request.POST)
                date_form = ot_holder_employee_report_forms.DateWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    department = form.cleaned_data['department']
                    # print(department_id)
                    date=date_form.cleaned_data['date']
                    work_place=date_form.cleaned_data['Work_place']
                    form_time=date_form.cleaned_data['from_time']
                    # print('form_time',form_time)
                    to_time=date_form.cleaned_data['to_time']
                    # print('to_time',to_time)
                    filter_time = datetime.strptime('00:00:00', '%H:%M:%S')
                    filter_time=filter_time.time()
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    shift_time=working_shift_setup_models.WorkingShiftSetup.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    print(shift_time.start_time < form_time)
                    if form_time < shift_time.end_time and shift_time.start_time < form_time:
                        messages.error(request, 'error: invalid Time Input !!')
                        context = {'form': form,'date_form':date_form}
                        return render(request, 'report_app/ot_holder/index.html', context)    
                    else:
                        if department == None:
                            department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                            department_temp=[]
                            for department in department_list:
                                if work_place:
                                    employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id).filter(work_place__icontains=work_place)
                                else:
                                    employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id)
                                    employee_info=[]
                                    
                                for employee in employee_list:
                                    if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                        # print(employee)
                                        employee_temp=[]
                                        try:
                                            log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                                        except:
                                            log_list=None
                                        if log_list:
                                            #print(log_list.out_time)
                                            if log_list.out_time.time()>form_time and log_list.out_time.time()<to_time:
                                                # print(employee)
                                                employee_temp.append(employee.name_en)
                                                employee_temp.append(employee.department.name_en)
                                                employee_temp.append(employee.employee_code)
                                                employee_temp.append(employee.working_place)
                                                employee_temp.append(log_list.out_time.time())
                                                department_temp.append(employee_temp)
 
                        
                            #print(department_temp)
                            context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,}
                            return render(request, 'report_app/ot_holder/index.html',context) 
                        elif department != None:
                            department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,id=department.id)
                            department_temp=[]
                            for department in department_list:
                                if work_place:
                                    employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id).filter(work_place__icontains=work_place)
                                else:
                                    employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id)
                                    employee_info=[]
                                    
                                for employee in employee_list:
                                    if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                        # print(employee)
                                        employee_temp=[]
                                        try:
                                            log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                                        except:
                                            log_list=None
                                        if log_list:
                                            #print(log_list.out_time)
                                            if log_list.out_time.time()>form_time and log_list.out_time.time()<to_time:
                                                # print(employee)
                                                employee_temp.append(employee.name_en)
                                                employee_temp.append(employee.department.name_en)
                                                employee_temp.append(employee.employee_code)
                                                employee_temp.append(employee.working_place)
                                                employee_temp.append(log_list.out_time.time())
                                                department_temp.append(employee_temp)
 
                        
                            #print(department_temp)
                            context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,}
                            return render(request, 'report_app/ot_holder/index.html',context)  
            elif request.user.user_type == 'Branch':   
                form = ot_holder_employee_report_forms.BranchAdminSearchForms(request.POST)
                date_form = ot_holder_employee_report_forms.DateWiseForm(request.POST)
                form.fields['work_place'].queryset =working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                form.fields['department'].queryset =department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    work_place = form.cleaned_data['work_place']
                    department = form.cleaned_data['department']
                    date=date_form.cleaned_data['date']
                    form_time=date_form.cleaned_data['from_time']
                    to_time=date_form.cleaned_data['to_time']
                    filter_time = datetime.strptime('00:00:00', '%H:%M:%S')
                    filter_time=filter_time.time()
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    # shift_time=working_shift_setup_models.WorkingShiftSetup.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    # print(shift_time.start_time < form_time)
                    # if form_time < shift_time.end_time and shift_time.start_time < form_time:
                    #     messages.error(request, 'error: invalid Time Input !!')
                    #     context = {'form': form,'date_form':date_form}
                    #     return render(request, 'report_app/ot_holder/index.html', context)    
                    # else:
                    if department == None and work_place == None :
                        department_temp=[]
                        work_place_list=working_place_models.WorkingPlace.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        for work_place in work_place_list:
                            employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place__id=work_place.id)
                            employee_info=[]
                                
                            for employee in employee_list:
                                if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                    # print(employee)
                                    employee_temp=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                                    except:
                                        log_list=None
                                    if log_list:
                                        #print(log_list.out_time)
                                        if log_list.out_time.time()>form_time and log_list.out_time.time()<to_time:
                                            # print(employee)
                                            employee_temp.append(employee.name_en)
                                            employee_temp.append(employee.department.name_en)
                                            employee_temp.append(employee.employee_code)
                                            employee_temp.append(employee.working_place)
                                            employee_temp.append(log_list.out_time.time())
                                            department_temp.append(employee_temp)

                        #print(department_temp)
                        context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,}
                        return render(request, 'report_app/ot_holder/index.html',context) 
                    elif department != None and work_place ==None:
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,id=department.id)
                        department_temp=[]
                        for department in department_list:
                            employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id)
                            employee_info=[]
                            for employee in employee_list:
                                if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                    employee_temp=[]
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                                    except:
                                        log_list=None
                                    if log_list:
                                        if log_list.out_time.time()>form_time and log_list.out_time.time()<to_time:
                                            employee_temp.append(employee.name_en)
                                            employee_temp.append(employee.department.name_en)
                                            employee_temp.append(employee.employee_code)
                                            employee_temp.append(employee.working_place)
                                            employee_temp.append(log_list.out_time.time())
                                            department_temp.append(employee_temp)
                        context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,}
                        return render(request, 'report_app/ot_holder/index.html',context)    
                    elif department == None and work_place !=None:
                        # department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id,id=department.id)
                        department_temp=[]
                        # for department in department_list:
                        employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place__id=work_place.id)
                        employee_info=[]
                        for employee in employee_list:
                            if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                employee_temp=[]
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted = False)
                                except:
                                    log_list=None
                                if log_list:
                                    if log_list.out_time.time()>form_time and log_list.out_time.time()<to_time:
                                        employee_temp.append(employee.name_en)
                                        employee_temp.append(employee.department.name_en)
                                        employee_temp.append(employee.employee_code)
                                        employee_temp.append(employee.working_place)
                                        employee_temp.append(log_list.out_time.time())
                                        department_temp.append(employee_temp)
                        context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,}
                        return render(request, 'report_app/ot_holder/index.html',context)             
        else:                      
            if request.user.is_superuser==True:
                form = ot_holder_employee_report_forms.SuperUserSearchForms()
                date_form = ot_holder_employee_report_forms.DateWiseForm()
                # print(date_form)
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = ot_holder_employee_report_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=ot_holder_employee_report_forms.DateWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = ot_holder_employee_report_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=ot_holder_employee_report_forms.DateWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                form = ot_holder_employee_report_forms.BranchAdminSearchForms()
                form.fields['work_place'].queryset =working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                form.fields['department'].queryset =department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=ot_holder_employee_report_forms.DateWiseForm()
                context = {'date_form':date_form}
        if request.user.user_type == 'Branch':
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'report_app/ot_holder/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')