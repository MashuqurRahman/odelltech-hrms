from calendar import monthrange
import datetime
from django.shortcuts import render
from attendance_app.models import attendance_log_models,working_shift_setup_models
from hr_app.models import employee_models, designation_models,department_models,working_place_models,leave_models
from ..forms import attendance_report_forms, global_forms,attendance_summary_report_forms
# from hr_app.views import global_function
from report_app.views import global_function
from mother_organization_app.models import branch_models,sister_organization_models
from django.contrib.auth.decorators import login_required
from permission_app.views import permission_function
from datetime import datetime,timedelta
from datetime import date
from django.db.models import F,Q


@login_required
def attendance_summary_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_summary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = attendance_summary_report_forms.SuperUserAttendanceSummaryReportForm(request.POST)
                date_form=attendance_summary_report_forms.DateWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    # print(department_list)
                    working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch_id.id).order_by('id')
                    department_temp=[]
                    subtotal=[]
                    grand_total_present=0
                    total_male=0
                    total_female=0
                    grand_total_absent=0
                    grand_total_employee=0
                    for work in working_place:
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        designation_temp=[]
                        #designation_temp.append(department.name_en)
                        #department_temp.append(department.name_en)
                        subtotal_present=0
                        subtotal_absent=0
                        subtotal_employee=0
                        for department in department_list:
                            employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                            d_total_present=0
                            d_total_absent=0
                            d_total_employee=0
                            employee_temp=[]
                            for employee in employee_list:
                                # print(employee.id)
                                if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                                    d_total_employee+=1
                                    grand_total_employee+=1
                                    subtotal_employee+=1
                                    if employee.gender=='male':
                                        total_male+=1
                                    elif employee.gender=='female':
                                        total_female+=1
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                                    except:
                                        log_list=None
                                    if log_list:
                                        report_list=global_function.day_of_status(log_list)
                                        # print(report_list)
                                        if report_list=='P' or report_list=='L' :
                                            d_total_present+=1
                                            grand_total_present+=1
                                            subtotal_present+=1
                                            
                                        else:
                                            d_total_absent+=1
                                            grand_total_absent+=1
                                            subtotal_absent+=1
                                    else:
                                        d_total_absent+=1
                                        grand_total_absent+=1
                                        subtotal_absent+=1
                            employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                            if  len(employee_list) !=0:
                                employee_temp.append(work)
                                employee_temp.append(department.name_en)
                                
                                employee_temp.append(d_total_employee)
                                employee_temp.append(d_total_present)
                                employee_temp.append(d_total_absent)
                                employee_temp.append(subtotal_present)
                                employee_temp.append(subtotal_absent)
                                employee_temp.append(subtotal_employee)

                                designation_temp.append(employee_temp)
                        department_temp.append(designation_temp)
                    print(department_temp)
                    context = {'form': form,'date_form':date_form,'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male}
                    return render(request, 'report_app/absent_summary_report/index.html', context) 
            elif request.user.user_type=='Mother_Organization_admin':
                form = attendance_summary_report_forms.MotherUserAttendanceSummaryReportForm(request.POST)
                date_form=attendance_summary_report_forms.DateWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    # print(department_list)
                    department_temp=[]
                    subtotal=[]
                    grand_total_present=0
                    total_male=0
                    total_female=0
                    grand_total_absent=0
                    grand_total_employee=0
                    for department in department_list:
                        designation_list=designation_models.Designations.objects.filter(department__id=department.id)
                        # print('department',department)
                        designation_temp=[]
                        #designation_temp.append(department.name_en)
                        #department_temp.append(department.name_en)
                        subtotal_present=0
                        subtotal_absent=0
                        subtotal_employee=0
                        for designation in designation_list:
                            employee_list=employee_models.Employees.objects.filter(designation__id=designation.id,branch__id=branch_id.id)
                            d_total_present=0
                            d_total_absent=0
                            d_total_employee=0
                            employee_temp=[]
                            for employee in employee_list:
                                # print(employee.id)
                                if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                                    d_total_employee+=1
                                    grand_total_employee+=1
                                    subtotal_employee+=1
                                    if employee.gender=='male':
                                        total_male+=1
                                    elif employee.gender=='female':
                                        total_female+=1
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                                    except:
                                        log_list=None
                                    if log_list:
                                        report_list=global_function.day_of_status(log_list)
                                        # print(report_list)
                                        if report_list=='P' or report_list=='L' :
                                            d_total_present+=1
                                            grand_total_present+=1
                                            subtotal_present+=1
                                            
                                        else:
                                            d_total_absent+=1
                                            grand_total_absent+=1
                                            subtotal_absent+=1
                                    else:
                                        d_total_absent+=1
                                        grand_total_absent+=1
                                        subtotal_absent+=1

                            employee_temp.append(department.name_en)
                            employee_temp.append(designation.name_en)
                            employee_temp.append(d_total_employee)
                            employee_temp.append(d_total_present)
                            employee_temp.append(d_total_absent)
                            employee_temp.append(subtotal_present)
                            employee_temp.append(subtotal_absent)
                            employee_temp.append(subtotal_employee)

                            designation_temp.append(employee_temp)
                        department_temp.append(designation_temp)
                    #print(department_temp)
                    context = {'form': form,'date_form':date_form,'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male}
                    return render(request, 'report_app/absent_summary_report/index.html', context)           
            elif request.user.user_type=='Sister_Organization_admin':
                form = attendance_summary_report_forms.SisterUserAttendanceSummaryReportForm(request.POST)
                date_form=attendance_summary_report_forms.DateWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    date=date_form.cleaned_data['date']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    # print(department_list)
                    department_temp=[]
                    subtotal=[]
                    grand_total_present=0
                    total_male=0
                    total_female=0
                    grand_total_absent=0
                    grand_total_employee=0
                    for department in department_list:
                        designation_list=designation_models.Designations.objects.filter(department__id=department.id)
                        # print('department',department)
                        designation_temp=[]
                        #designation_temp.append(department.name_en)
                        #department_temp.append(department.name_en)
                        subtotal_present=0
                        subtotal_absent=0
                        subtotal_employee=0
                        for designation in designation_list:
                            employee_list=employee_models.Employees.objects.filter(designation__id=designation.id,branch__id=branch_id.id)
                            d_total_present=0
                            d_total_absent=0
                            d_total_employee=0
                            employee_temp=[]
                            for employee in employee_list:
                                # print(employee.id)
                                if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                                    d_total_employee+=1
                                    grand_total_employee+=1
                                    subtotal_employee+=1
                                    if employee.gender=='male':
                                        total_male+=1
                                    elif employee.gender=='female':
                                        total_female+=1
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                                    except:
                                        log_list=None
                                    if log_list:
                                        report_list=global_function.day_of_status(log_list)
                                        # print(report_list)
                                        if report_list=='P' or report_list=='L' :
                                            d_total_present+=1
                                            grand_total_present+=1
                                            subtotal_present+=1
                                            
                                        else:
                                            d_total_absent+=1
                                            grand_total_absent+=1
                                            subtotal_absent+=1
                                    else:
                                        d_total_absent+=1
                                        grand_total_absent+=1
                                        subtotal_absent+=1

                            employee_temp.append(department.name_en)
                            employee_temp.append(designation.name_en)
                            employee_temp.append(d_total_employee)
                            employee_temp.append(d_total_present)
                            employee_temp.append(d_total_absent)
                            employee_temp.append(subtotal_present)
                            employee_temp.append(subtotal_absent)
                            employee_temp.append(subtotal_employee)

                            designation_temp.append(employee_temp)
                        department_temp.append(designation_temp)
                    #print(department_temp)
                    context = {'date':date,'form': form,'date_form':date_form,'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male}
                    return render(request, 'report_app/absent_summary_report/index.html', context)   
            elif request.user.user_type == 'Branch':
                date_form=attendance_summary_report_forms.DateWiseForm(request.POST)

                if date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    date=date_form.cleaned_data['date']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch_id.id).order_by('id')
                    department_temp=[]
                    subtotal=[]
                    grand_total_present=0
                    total_male=0
                    total_female=0
                    grand_total_absent=0
                    grand_total_employee=0
                    for work in working_place:
                        department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                        designation_temp=[]
                        #designation_temp.append(department.name_en)
                        #department_temp.append(department.name_en)
                        subtotal_present=0
                        subtotal_absent=0
                        subtotal_employee=0
                        for department in department_list:
                            employee_list = employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,employee__department__id=department.id,branch__id=branch_id.id,employee__working_place__id=work.id) & Q(to_date__lte =date,employee__department__id=department.id,branch__id=branch_id.id,employee__working_place__id=work.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,employee__department__id=department.id,branch__id=branch_id.id,employee__working_place__id=work.id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id,joining_date__gte = date,).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                            d_total_present=0
                            d_total_absent=0
                            d_total_employee=0
                            employee_temp=[]
                            for employee in employee_list:
                                # print(employee.id)
                                if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                                    d_total_employee+=1
                                    grand_total_employee+=1
                                    subtotal_employee+=1
                                    if employee.gender=='male':
                                        total_male+=1
                                    elif employee.gender=='female':
                                        total_female+=1
                                    try:
                                        log_list = attendance_log_models.AttendanceLogs.objects.get(date=date,employee__id=employee.id,log_deleted=False)
                                    except:
                                        log_list=None
                                    if log_list:
                                        report_list=global_function.day_of_status(log_list)
                                        # print(report_list)
                                        if report_list=='P' or report_list=='L' :
                                            d_total_present+=1
                                            grand_total_present+=1
                                            subtotal_present+=1
                                            
                                        else:
                                            d_total_absent+=1
                                            grand_total_absent+=1
                                            subtotal_absent+=1
                                    else:
                                        d_total_absent+=1
                                        grand_total_absent+=1
                                        subtotal_absent+=1
                            employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                            if  len(employee_list) !=0:
                                employee_temp.append(work)
                                employee_temp.append(department.name_en)
                                
                                employee_temp.append(d_total_employee)
                                employee_temp.append(d_total_present)
                                employee_temp.append(d_total_absent)
                                employee_temp.append(subtotal_present)
                                employee_temp.append(subtotal_absent)
                                employee_temp.append(subtotal_employee)

                                designation_temp.append(employee_temp)
                        department_temp.append(designation_temp)
                    context = {'date':date,'date_form':date_form,'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male}
                    return render(request, 'report_app/absent_summary_report/index.html', context)   
                       
        else:                       
            if request.user.is_superuser==True:
                form = attendance_summary_report_forms.SuperUserAttendanceSummaryReportForm()
                date_form=attendance_summary_report_forms.DateWiseForm()
                # print(date_form)
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = attendance_summary_report_forms.MotherUserAttendanceSummaryReportForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=attendance_summary_report_forms.DateWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = attendance_summary_report_forms.SisterUserAttendanceSummaryReportForm()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=attendance_summary_report_forms.DateWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                date_form = attendance_summary_report_forms.DateWiseForm()
                context = {'date_form':date_form}
        if request.user.user_type == 'Branch':
            context = {'date_form':date_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'report_app/absent_summary_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')





@login_required
def today_attendance_summary_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if request.method == "POST":
        if request.user.is_superuser==True:
            form = attendance_summary_report_forms.SuperUserTodayAttendanceSummaryReportForm(request.POST)
            if form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization']
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']
                current_date= datetime.today().date()
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch_id.id).order_by('id')
                department_temp=[]
                subtotal=[]
                grand_total_present=0
                total_male=0
                total_female=0
                grand_total_absent=0
                grand_total_employee=0
                for work in working_place:
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    designation_temp=[]
                    subtotal_present=0
                    subtotal_absent=0
                    subtotal_employee=0
                    for department in department_list:
                        employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                        d_total_present=0
                        d_total_absent=0
                        d_total_employee=0
                        employee_temp=[]
                        for employee in employee_list:
                            if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                                d_total_employee+=1
                                grand_total_employee+=1
                                subtotal_employee+=1
                                if employee.gender=='male':
                                    total_male+=1
                                elif employee.gender=='female':
                                    total_female+=1
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=current_date,employee__id=employee.id,log_deleted=False)
                                except:
                                    log_list=None
                                if log_list:
                                    d_total_present+=1
                                    grand_total_present+=1
                                    subtotal_present+=1
                                else:
                                    d_total_absent+=1
                                    grand_total_absent+=1
                                    subtotal_absent+=1
                        employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                        if  len(employee_list) !=0:
                            employee_temp.append(work)
                            employee_temp.append(department.name_en)
                            
                            employee_temp.append(d_total_employee)
                            employee_temp.append(d_total_present)
                            employee_temp.append(d_total_absent)
                            employee_temp.append(subtotal_present)
                            employee_temp.append(subtotal_absent)
                            employee_temp.append(subtotal_employee)
                            designation_temp.append(employee_temp)
                    department_temp.append(designation_temp)
                context = {'form': form,'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male,'current_date':current_date}
                return render(request, 'report_app/today_attendance_report/summary_index.html', context) 
        elif request.user.user_type=='Mother_Organization_admin':
            form = attendance_summary_report_forms.MotherUserTodayAttendanceSummaryReportForm(request.POST)
            if form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']
                current_date= datetime.today().date()
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch_id.id).order_by('id')
                department_temp=[]
                subtotal=[]
                grand_total_present=0
                total_male=0
                total_female=0
                grand_total_absent=0
                grand_total_employee=0
                for work in working_place:
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    designation_temp=[]
                    subtotal_present=0
                    subtotal_absent=0
                    subtotal_employee=0
                    for department in department_list:
                        employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                        d_total_present=0
                        d_total_absent=0
                        d_total_employee=0
                        employee_temp=[]
                        for employee in employee_list:
                            if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                                d_total_employee+=1
                                grand_total_employee+=1
                                subtotal_employee+=1
                                if employee.gender=='male':
                                    total_male+=1
                                elif employee.gender=='female':
                                    total_female+=1
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=current_date,employee__id=employee.id,log_deleted=False)
                                except:
                                    log_list=None
                                if log_list:
                                    d_total_present+=1
                                    grand_total_present+=1
                                    subtotal_present+=1
                                else:
                                    d_total_absent+=1
                                    grand_total_absent+=1
                                    subtotal_absent+=1
                        employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                        if  len(employee_list) !=0:
                            employee_temp.append(work)
                            employee_temp.append(department.name_en)
                            
                            employee_temp.append(d_total_employee)
                            employee_temp.append(d_total_present)
                            employee_temp.append(d_total_absent)
                            employee_temp.append(subtotal_present)
                            employee_temp.append(subtotal_absent)
                            employee_temp.append(subtotal_employee)
                            designation_temp.append(employee_temp)
                    department_temp.append(designation_temp)
                context = {'form': form,'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male,'current_date':current_date}
                return render(request, 'report_app/today_attendance_report/summary_index.html', context)           
        elif request.user.user_type=='Sister_Organization_admin':
            form = attendance_summary_report_forms.SisterUserTodayAttendanceSummaryReportForm(request.POST)
            if form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = request.user.sister_organization
                branch_id = form.cleaned_data['branch']
                current_date= datetime.today().date()
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch_id.id).order_by('id')
                department_temp=[]
                subtotal=[]
                grand_total_present=0
                total_male=0
                total_female=0
                grand_total_absent=0
                grand_total_employee=0
                for work in working_place:
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    designation_temp=[]
                    subtotal_present=0
                    subtotal_absent=0
                    subtotal_employee=0
                    for department in department_list:
                        employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                        d_total_present=0
                        d_total_absent=0
                        d_total_employee=0
                        employee_temp=[]
                        for employee in employee_list:
                            if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                                d_total_employee+=1
                                grand_total_employee+=1
                                subtotal_employee+=1
                                if employee.gender=='male':
                                    total_male+=1
                                elif employee.gender=='female':
                                    total_female+=1
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=current_date,employee__id=employee.id,log_deleted=False)
                                except:
                                    log_list=None
                                if log_list:
                                    d_total_present+=1
                                    grand_total_present+=1
                                    subtotal_present+=1
                                else:
                                    d_total_absent+=1
                                    grand_total_absent+=1
                                    subtotal_absent+=1
                        employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                        if  len(employee_list) !=0:
                            employee_temp.append(work)
                            employee_temp.append(department.name_en)
                            
                            employee_temp.append(d_total_employee)
                            employee_temp.append(d_total_present)
                            employee_temp.append(d_total_absent)
                            employee_temp.append(subtotal_present)
                            employee_temp.append(subtotal_absent)
                            employee_temp.append(subtotal_employee)
                            designation_temp.append(employee_temp)
                    department_temp.append(designation_temp)
                context = {'form': form,'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male,'current_date':current_date}
                return render(request, 'report_app/today_attendance_report/summary_index.html', context)  
    else:                       
        if request.user.is_superuser==True:
            form = attendance_summary_report_forms.SuperUserAttendanceSummaryReportForm()
            context = {'form': form,}
        elif request.user.user_type=='Mother_Organization_admin':
            form = attendance_summary_report_forms.MotherUserAttendanceSummaryReportForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
            context = {'form': form}
        elif request.user.user_type=='Sister_Organization_admin':
            form = attendance_summary_report_forms.SisterUserAttendanceSummaryReportForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
            context = {'form': form}
        elif request.user.user_type == 'Branch':
            mother_organization_id = request.user.mother_organization
            sister_organization_id = request.user.sister_organization
            branch_id = request.user.branch
            current_date= datetime.today().date()
            company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
            department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
            working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch_id.id).order_by('id')
            department_temp=[]
            subtotal=[]
            grand_total_present=0
            total_male=0
            total_female=0
            grand_total_absent=0
            grand_total_employee=0
            for work in working_place:
                department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                designation_temp=[]
                subtotal_present=0
                subtotal_absent=0
                subtotal_employee=0
                for department in department_list:
                    employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                    d_total_present=0
                    d_total_absent=0
                    d_total_employee=0
                    employee_temp=[]
                    for employee in employee_list:
                        if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                            d_total_employee+=1
                            grand_total_employee+=1
                            subtotal_employee+=1
                            if employee.gender=='male':
                                total_male+=1
                            elif employee.gender=='female':
                                total_female+=1
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=current_date,employee__id=employee.id,log_deleted=False)
                            except:
                                log_list=None
                            if log_list:
                                d_total_present+=1
                                grand_total_present+=1
                                subtotal_present+=1
                            else:
                                d_total_absent+=1
                                grand_total_absent+=1
                                subtotal_absent+=1
                    employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id,working_place__id=work.id)
                    if  len(employee_list) !=0:
                        employee_temp.append(work)
                        employee_temp.append(department.name_en)
                        
                        employee_temp.append(d_total_employee)
                        employee_temp.append(d_total_present)
                        employee_temp.append(d_total_absent)
                        employee_temp.append(subtotal_present)
                        employee_temp.append(subtotal_absent)
                        employee_temp.append(subtotal_employee)
                        designation_temp.append(employee_temp)
                department_temp.append(designation_temp)
            context = {'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male,'user_permission_list':user_permission_list,'current_date':current_date}
            return render(request, 'report_app/today_attendance_report/summary_index.html', context)  
        else:
            return render(request, 'permission_app/permission_denied/index.html')
    if request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
        context = {'form': form,}
    return render(request, 'report_app/today_attendance_report/summary_index.html', context)




@login_required
def today_attendance_summary_department_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if request.method == "POST":
        if request.user.is_superuser==True:
            form = attendance_summary_report_forms.SuperUserTodayAttendanceSummaryReportForm(request.POST)
            if form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization']
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']
                current_date = datetime.today().date()
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                # print(department_list)
                department_temp=[]
                subtotal=[]
                grand_total_present=0
                total_male=0
                total_female=0
                grand_total_absent=0
                grand_total_employee=0
                for department in department_list:
                    designation_list=designation_models.Designations.objects.filter(department__id=department.id)
                    designation_temp=[]
                    subtotal_present=0
                    subtotal_absent=0
                    subtotal_employee=0
                    for designation in designation_list:
                        employee_list=employee_models.Employees.objects.filter(designation__id=designation.id,branch__id=branch_id.id)
                        d_total_present=0
                        d_total_absent=0
                        d_total_employee=0
                        employee_temp=[]
                        for employee in employee_list:
                            if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                                d_total_employee+=1
                                grand_total_employee+=1
                                subtotal_employee+=1
                                if employee.gender=='male':
                                    total_male+=1
                                elif employee.gender=='female':
                                    total_female+=1
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=current_date,employee__id=employee.id,log_deleted=False)
                                except:
                                    log_list=None
                                if log_list:
                                    report_list=global_function.day_of_status(log_list)
                                    d_total_present+=1
                                    grand_total_present+=1
                                    subtotal_present+=1
                                else:
                                    d_total_absent+=1
                                    grand_total_absent+=1
                                    subtotal_absent+=1

                        employee_temp.append(department.name_en)
                        employee_temp.append(designation.name_en)
                        employee_temp.append(d_total_employee)
                        employee_temp.append(d_total_present)
                        employee_temp.append(d_total_absent)
                        employee_temp.append(subtotal_present)
                        employee_temp.append(subtotal_absent)
                        employee_temp.append(subtotal_employee)

                        designation_temp.append(employee_temp)
                    department_temp.append(designation_temp)
                context = {'form': form,'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male,'current_date':current_date}
                return render(request, 'report_app/today_attendance_report/index.html', context) 
        elif request.user.user_type=='Mother_Organization_admin':
            form = attendance_summary_report_forms.MotherUserTodayAttendanceSummaryReportForm(request.POST)
            if form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']
                current_date = datetime.today().date()
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                department_temp=[]
                subtotal=[]
                grand_total_present=0
                total_male=0
                total_female=0
                grand_total_absent=0
                grand_total_employee=0
                for department in department_list:
                    designation_list=designation_models.Designations.objects.filter(department__id=department.id)
                    designation_temp=[]
                    subtotal_present=0
                    subtotal_absent=0
                    subtotal_employee=0
                    for designation in designation_list:
                        employee_list=employee_models.Employees.objects.filter(designation__id=designation.id,branch__id=branch_id.id)
                        d_total_present=0
                        d_total_absent=0
                        d_total_employee=0
                        employee_temp=[]
                        for employee in employee_list:
                            if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                                d_total_employee+=1
                                grand_total_employee+=1
                                subtotal_employee+=1
                                if employee.gender=='male':
                                    total_male+=1
                                elif employee.gender=='female':
                                    total_female+=1
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=current_date,employee__id=employee.id,log_deleted=False)
                                except:
                                    log_list=None
                                if log_list:
                                    report_list=global_function.day_of_status(log_list)
                                    d_total_present+=1
                                    grand_total_present+=1
                                    subtotal_present+=1
                                else:
                                    d_total_absent+=1
                                    grand_total_absent+=1
                                    subtotal_absent+=1

                        employee_temp.append(department.name_en)
                        employee_temp.append(designation.name_en)
                        employee_temp.append(d_total_employee)
                        employee_temp.append(d_total_present)
                        employee_temp.append(d_total_absent)
                        employee_temp.append(subtotal_present)
                        employee_temp.append(subtotal_absent)
                        employee_temp.append(subtotal_employee)

                        designation_temp.append(employee_temp)
                    department_temp.append(designation_temp)
                context = {'form': form,'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male,'current_date':current_date}
                return render(request, 'report_app/today_attendance_report/index.html', context)           
        elif request.user.user_type=='Sister_Organization_admin':
            form = attendance_summary_report_forms.SisterUserTodayAttendanceSummaryReportForm(request.POST)
            if form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = request.user.sister_organization
                branch_id = form.cleaned_data['branch']
                current_date = datetime.today().date()
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                # print(department_list)
                department_temp=[]
                subtotal=[]
                grand_total_present=0
                total_male=0
                total_female=0
                grand_total_absent=0
                grand_total_employee=0
                for department in department_list:
                    designation_list=designation_models.Designations.objects.filter(department__id=department.id)
                    designation_temp=[]
                    subtotal_present=0
                    subtotal_absent=0
                    subtotal_employee=0
                    for designation in designation_list:
                        employee_list=employee_models.Employees.objects.filter(designation__id=designation.id,branch__id=branch_id.id)
                        d_total_present=0
                        d_total_absent=0
                        d_total_employee=0
                        employee_temp=[]
                        for employee in employee_list:
                            if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                                d_total_employee+=1
                                grand_total_employee+=1
                                subtotal_employee+=1
                                if employee.gender=='male':
                                    total_male+=1
                                elif employee.gender=='female':
                                    total_female+=1
                                try:
                                    log_list = attendance_log_models.AttendanceLogs.objects.get(date=current_date,employee__id=employee.id,log_deleted=False)
                                except:
                                    log_list=None
                                if log_list:
                                    report_list=global_function.day_of_status(log_list)
                                    d_total_present+=1
                                    grand_total_present+=1
                                    subtotal_present+=1
                                else:
                                    d_total_absent+=1
                                    grand_total_absent+=1
                                    subtotal_absent+=1

                        employee_temp.append(department.name_en)
                        employee_temp.append(designation.name_en)
                        employee_temp.append(d_total_employee)
                        employee_temp.append(d_total_present)
                        employee_temp.append(d_total_absent)
                        employee_temp.append(subtotal_present)
                        employee_temp.append(subtotal_absent)
                        employee_temp.append(subtotal_employee)

                        designation_temp.append(employee_temp)
                    department_temp.append(designation_temp)
                context = {'form': form,'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male,'current_date':current_date}
                return render(request, 'report_app/today_attendance_report/index.html', context)  
    else:                       
        if request.user.is_superuser==True:
            form = attendance_summary_report_forms.SuperUserAttendanceSummaryReportForm()
            context = {'form': form,}
        elif request.user.user_type=='Mother_Organization_admin':
            form = attendance_summary_report_forms.MotherUserAttendanceSummaryReportForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
            context = {'form': form}
        elif request.user.user_type=='Sister_Organization_admin':
            form = attendance_summary_report_forms.SisterUserAttendanceSummaryReportForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
            context = {'form': form}
        elif request.user.user_type == 'Branch':
            mother_organization_id = request.user.mother_organization
            sister_organization_id = request.user.sister_organization
            branch_id = request.user.branch
            current_date= datetime.today().date()
            company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
            department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
            # print(department_list)
            department_temp=[]
            subtotal=[]
            grand_total_present=0
            total_male=0
            total_female=0
            grand_total_absent=0
            grand_total_employee=0
            for department in department_list:
                designation_list=designation_models.Designations.objects.filter(department__id=department.id)
                designation_temp=[]
                subtotal_present=0
                subtotal_absent=0
                subtotal_employee=0
                for designation in designation_list:
                    employee_list=employee_models.Employees.objects.filter(designation__id=designation.id,branch__id=branch_id.id)
                    d_total_present=0
                    d_total_absent=0
                    d_total_employee=0
                    employee_temp=[]
                    for employee in employee_list:
                        if employee.emplyment_status=='running' or employee.emplyment_status=='provision': 

                            d_total_employee+=1
                            grand_total_employee+=1
                            subtotal_employee+=1
                            if employee.gender=='male':
                                total_male+=1
                            elif employee.gender=='female':
                                total_female+=1
                            try:
                                log_list = attendance_log_models.AttendanceLogs.objects.get(date=current_date,employee__id=employee.id,log_deleted=False)
                            except:
                                log_list=None
                            if log_list:
                                report_list=global_function.day_of_status(log_list)
                                d_total_present+=1
                                grand_total_present+=1
                                subtotal_present+=1
                            else:
                                d_total_absent+=1
                                grand_total_absent+=1
                                subtotal_absent+=1

                    employee_temp.append(department.name_en)
                    employee_temp.append(designation.name_en)
                    employee_temp.append(d_total_employee)
                    employee_temp.append(d_total_present)
                    employee_temp.append(d_total_absent)
                    employee_temp.append(subtotal_present)
                    employee_temp.append(subtotal_absent)
                    employee_temp.append(subtotal_employee)

                    designation_temp.append(employee_temp)
                department_temp.append(designation_temp)
            context = {'department_temp':department_temp,'grand_total_employee':grand_total_employee,'grand_total_present':grand_total_present,'grand_total_absent':grand_total_absent,'company_info':company_info,'total_female':total_female,'total_male':total_male,'user_permission_list':user_permission_list,'current_date':current_date}
            return render(request, 'report_app/today_attendance_report/index.html', context)  
        else:
            return render(request, 'permission_app/permission_denied/index.html')
    if request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
        context = {'form': form,}
    return render(request, 'report_app/today_attendance_report/index.html', context)
