
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..forms import global_forms
from . import global_function
from hr_app.models import employee_models,working_place_models
from attendance_app.models import attendance_log_models
from hr_app.models import holiday_setup_models,department_models,leave_models
from django.contrib import messages
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views import permission_function
import pandas 
from datetime import datetime
from payroll_app.views import global_function as payroll_app_global_function
@login_required
def late_summary_report_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'late_summary_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminLateSummaryForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            date_wise_form = global_forms.DateWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminLateSummaryForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            date_wise_form = global_forms.DateWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminLateSummaryForms()
            date_wise_form = global_forms.DateWiseForm()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchlateSummaryForms()
            date_wise_form = global_forms.DateWiseForm()
            
        if request.method == 'POST':
            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminLateSummaryForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                date_wise_form = global_forms.DateWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminLateSummaryForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                date_wise_form = global_forms.DateWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminLateSummaryForms(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_wise_form = global_forms.DateWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchlateSummaryForms(request.POST)
                date_wise_form = global_forms.DateWiseForm(request.POST)
                
            if date_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                work_place = search_form.cleaned_data['work_place']
                emplyment_status = search_form.cleaned_data['emplyment_status']
                from_date = date_wise_form.cleaned_data['from_date']
                to_date = date_wise_form.cleaned_data['to_date']
                deduction_process=search_form.cleaned_data['deduction_process']
                if from_date > to_date:
                    context = {
                        'date_wise_form': date_wise_form,
                        'search_form': search_form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    messages.error(request, 'Please from date greater than to date!!')
                    return render(request, 'report_app/late_summary_report/index.html', context) 
                if branch:
                    holidays = holiday_setup_models.Holidays.objects.filter(branch__id = branch.id,date__gte=from_date, date__lte = to_date)
                    holidays_date = []
                    for holiday in holidays:
                        holidays_date.append(holiday.date)
                    
                    report_list = []
                    if work_place:
                        if emplyment_status == 'running':
                            employess = employee_models.Employees.objects.filter(branch__id=branch.id, working_place=work_place,emplyment_status = emplyment_status)
                        elif emplyment_status == 'resign':
                            employee_ID=employee_models.LefteeSheet.objects.filter(branch__id=branch.id,employee__working_place=work_place,month=from_date.month,employee_type=emplyment_status).values_list('employee',flat=True)|employee_models.LefteeSheet.objects.filter(branch__id=branch.id,employee__working_place=work_place,month=to_date.month,employee_type=emplyment_status).values_list('employee',flat=True)
                            employess = employee_models.Employees.objects.filter(branch__id=branch.id,id__in=list(employee_ID))
                        else:
                            employee_ID=employee_models.LefteeSheet.objects.filter(branch__id=branch.id,employee__working_place=work_place,month=from_date.month,employee_type=emplyment_status).values_list('employee',flat=True)|employee_models.LefteeSheet.objects.filter(branch__id=branch.id,employee__working_place=work_place,month=to_date.month,employee_type=emplyment_status).values_list('employee',flat=True)
                            employess = employee_models.Employees.objects.filter(branch__id=branch.id,id__in=list(employee_ID))
                    else:
                        if emplyment_status == 'running':
                            employess = employee_models.Employees.objects.filter(branch__id=branch.id,emplyment_status = emplyment_status)
                        elif emplyment_status == 'resign':
                            employee_ID=employee_models.LefteeSheet.objects.filter(branch__id=branch.id,month=from_date.month,employee_type=emplyment_status).values_list('employee',flat=True)|employee_models.LefteeSheet.objects.filter(branch__id=branch.id,month=to_date.month,employee_type=emplyment_status).values_list('employee',flat=True)
                            employess = employee_models.Employees.objects.filter(branch__id=branch.id,id__in=list(employee_ID))
                        else:
                            employee_ID=employee_models.LefteeSheet.objects.filter(branch__id=branch.id,month=from_date.month,employee_type=emplyment_status).values_list('employee',flat=True)|employee_models.LefteeSheet.objects.filter(branch__id=branch.id,month=to_date.month,employee_type=emplyment_status).values_list('employee',flat=True)
                            employess = employee_models.Employees.objects.filter(branch__id=branch.id,id__in=list(employee_ID))
                    for employee in employess:
                        user_dict = {}
                        if deduction_process == 'basic':
                            try:
                                total_salary=round(global_function.basic_calculation(employee))
                            except:
                                context = {
                                    'date_wise_form': date_wise_form,
                                    'search_form': search_form,
                                    'notification':notification,
                                    'user_permission_list': user_permission_list,
                                }
                                messages.error(request, f'Please Set Employee Designation Benefits {employee.designation.name_en}')
                                return render(request, 'report_app/late_summary_report/index.html', context) 
                            # print('employye',basic)
                        else:
                            total_salary=employee.gross_salary

                        one_day_salary=round(total_salary/30)
                        temp_salary=one_day_salary/8
                        one_munite_salary=temp_salary/60
                        employee_ID = employee.id
                        
                        late = 0

                        atttendances_list = attendance_log_models.AttendanceLogs.objects.filter(employee_id=employee_ID, date__range=(from_date,to_date), log_deleted = False)                    
                        leaves_date_list = []
                        leaves = leave_models.LeaveAplications.objects.filter(employee__id = employee.id, status='Approved', from_date__gte=from_date, to_date__lte=to_date).exclude(leave_type='UL')
                        for leave in leaves:
                            leave_from_date = leave.from_date
                            leave_to_date = leave.to_date
                            leaves_date_list += [d.strftime("%Y-%m-%d") for d in pandas.date_range(leave_from_date,leave_to_date)]
                        employee_leaves = []
                        for date in leaves_date_list:
                            employee_leaves.append(datetime.strptime(date, '%Y-%m-%d').date())
                        
                        late = global_function.day_wise_late_time(employee, atttendances_list, holidays_date, employee_leaves)
                        early_late=payroll_app_global_function.per_month_before_out_time_penalty(atttendances_list, holidays_date, employee_leaves)
                        per_early_late = early_late['hour']        
                        total_early_late = (round(per_early_late ) * 60) + int((per_early_late  - round(per_early_late )) * 100)
                                
                        # try:
                        mm,ss=divmod(late['total_second'], 60)
                        total_munite=mm+total_early_late
                        user_dict['total_pay'] = round((one_munite_salary*total_munite),2)
                        hh,mm = divmod(mm, 60)
                        hour = round(hh)
                        minute = round(mm)
                        if late['total_second'] !=0:
                            user_dict['code'] = employee.employee_code
                            user_dict['name'] = employee.name_en
                            user_dict['department'] = employee.department.name_en
                            user_dict['designation'] = employee.designation.name_en
                            user_dict['late_time'] = f'{hour}h {minute}m'
                            if total_early_late !=0:
                                hh,mm = divmod(total_early_late, 60)
                                user_dict['early_late'] = f'{hh}h {mm}m'
                                mm,ss=divmod(late['total_second'], 60)
                            else:
                                user_dict['early_late'] = f'{0}h {0}m'
                                mm,ss=divmod(late['total_second'], 60)
                            user_dict['gross'] = total_salary
                            user_dict['one_day_salary'] = one_day_salary
                            mm=mm+total_early_late
                           
                            hh,mm = divmod(mm, 60)
                            user_dict['total'] = f'{hh}h {mm}m'
                            report_list.append(user_dict)
                    
                    context = {
                        'report_list': report_list,
                        'date_wise_form': date_wise_form,
                        'search_form': search_form,
                        'from_date': from_date,
                        'to_date': to_date,
                        'branch':branch,
                        'sister_organization':sister_organization,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request, 'report_app/late_summary_report/index.html', context) 
        context = {
            'date_wise_form': date_wise_form,
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'report_app/late_summary_report/index.html', context)
    
    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 