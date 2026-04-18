import pandas 
from django.shortcuts import render
from ..forms import attedance_general_report_forms, global_forms,eid_bonus_report_forms,intime_outtime_missing_report_forms,absent_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,holiday_setup_models
from attendance_app.models import attendance_log_models
from . import global_function
from hr_app.models import holiday_setup_models, leave_models, department_models,working_place_models
from mother_organization_app.models import branch_models, sister_organization_models
from django.urls import reverse

from permission_app.views import permission_function

from django.contrib import messages
from django.http import HttpResponseRedirect
from django.db.models import F,Q


@login_required
def absent_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'absent_Report' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms(request.POST)
                date_form=absent_report_forms.BranchAbsentReportForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    
                    sister_organization_id = form.cleaned_data['sister_organization']
                   
                    branch_id = form.cleaned_data['branch']
                   
                    from_date=date_form.cleaned_data['from_date']
                    to_date=date_form.cleaned_data['to_date']
                   
                    work_place=date_form.cleaned_data['Work_place']
                    
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=work_place)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id,employee__working_place=work_place) & Q(to_date__lte =date,branch__id=branch_id.id,employee__working_place=work_place)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id,employee__working_place=work_place).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date,working_place=work_place ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        else:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id) & Q(to_date__lte =date,branch__id=branch_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date, ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
            
                        active_employee =employee_list
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            absent=employee_context['total_absent']
                            if absent > 0:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report.append(absent)
                                all_absent_list.append(absent_report)
                     
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'all_absent_list':all_absent_list,'from_date':from_date,'to_date':to_date}
                        return render(request, 'report_app/absent_report/index.html', context)    
                    elif department_id != None and designation_id != None:
                        if work_place:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id) & Q(to_date__lte =date,branch__id=branch_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date, ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        else:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id) & Q(to_date__lte =date,branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id.id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date,department__id=department_id.id,designation__id=designation_id.id ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            absent=employee_context['total_absent']
                           
                            if absent > 0:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report.append(absent)
                                all_absent_list.append(absent_report)
           
                        
                        context = {'form': form,'date_form':date_form,'all_absent_list':all_absent_list,'company_info':company_info,'user_permission_list':user_permission_list,'from_date':from_date,'to_date':to_date}
                        return render(request, 'report_app/absent_report/index.html', context)   
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms(request.POST)
                date_form=absent_report_forms.BranchAbsentReportForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                 
                    sister_organization_id = form.cleaned_data['sister_organization']
                 
                    branch_id = form.cleaned_data['branch']
              
                    from_date=date_form.cleaned_data['from_date']
                    to_date=date_form.cleaned_data['to_date']
                    work_place=date_form.cleaned_data['Work_place']
                    
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=work_place)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id,employee__working_place=work_place) & Q(to_date__lte =date,branch__id=branch_id.id,employee__working_place=work_place)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id,employee__working_place=work_place).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date,working_place=work_place ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        else:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id) & Q(to_date__lte =date,branch__id=branch_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date, ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
            
                        active_employee =employee_list
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            absent=employee_context['total_absent']
                            if absent > 0:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report.append(absent)
                                all_absent_list.append(absent_report)
                     
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'all_absent_list':all_absent_list,'from_date':from_date,'to_date':to_date}
                        return render(request, 'report_app/absent_report/index.html', context)    
                    if department_id != None and designation_id != None:
                        if work_place:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id) & Q(to_date__lte =date,branch__id=branch_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date, ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        else:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id) & Q(to_date__lte =date,branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id.id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date,department__id=department_id.id,designation__id=designation_id.id ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            absent=employee_context['total_absent']
                           
                            if absent > 0:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report.append(absent)
                                all_absent_list.append(absent_report)
           
                        
                        context = {'form': form,'date_form':date_form,'all_absent_list':all_absent_list,'company_info':company_info,'user_permission_list':user_permission_list,'from_date':from_date,'to_date':to_date}
                        return render(request, 'report_app/absent_report/index.html', context) 
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms(request.POST)
                date_form=absent_report_forms.BranchAbsentReportForm(request.POST)
                date_form.fields['Work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    
                    sister_organization_id = request.user.sister_organization
                   
                    branch_id = form.cleaned_data['branch']
                    from_date=date_form.cleaned_data['from_date']
                    to_date=date_form.cleaned_data['to_date']
                    work_place=date_form.cleaned_data['Work_place']
                    date=to_date
                    
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=work_place)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id,employee__working_place=work_place) & Q(to_date__lte =date,branch__id=branch_id.id,employee__working_place=work_place)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id,employee__working_place=work_place).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date,working_place=work_place ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        else:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id) & Q(to_date__lte =date,branch__id=branch_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date, ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
            
                        active_employee =employee_list
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            absent=employee_context['total_absent']
                            if absent > 0:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report.append(absent)
                                all_absent_list.append(absent_report)
                     
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'all_absent_list':all_absent_list,'from_date':from_date,'to_date':to_date}
                        return render(request, 'report_app/absent_report/index.html', context)     
                    if department_id != None and designation_id != None:
                        if work_place:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id) & Q(to_date__lte =date,branch__id=branch_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date, ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        else:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id) & Q(to_date__lte =date,branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id.id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date,department__id=department_id.id,designation__id=designation_id.id ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            absent=employee_context['total_absent']
                           
                            if absent > 0:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report.append(absent)
                                all_absent_list.append(absent_report)
           
                        
                        context = {'form': form,'date_form':date_form,'all_absent_list':all_absent_list,'company_info':company_info,'user_permission_list':user_permission_list,'from_date':from_date,'to_date':to_date}
                        return render(request, 'report_app/absent_report/index.html', context) 
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=absent_report_forms.BranchAbsentReportForm(request.POST)
                date_form.fields['Work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    
                    sister_organization_id = request.user.sister_organization
                   
                    branch_id = request.user.branch
                    
                    from_date=date_form.cleaned_data['from_date']
                    to_date=date_form.cleaned_data['to_date']
                    work_place=date_form.cleaned_data['Work_place']
                    date=to_date
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        if work_place:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id,working_place=work_place)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id,employee__working_place=work_place) & Q(to_date__lte =date,branch__id=branch_id.id,employee__working_place=work_place)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id,employee__working_place=work_place).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date,working_place=work_place ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        else:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id) & Q(to_date__lte =date,branch__id=branch_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date, ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
            
                        active_employee =employee_list
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            absent=employee_context['total_absent']
                            if absent > 0:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report.append(absent)
                                all_absent_list.append(absent_report)
                     
                        context = {'form': form,'date_form':date_form,'company_info':company_info,'all_absent_list':all_absent_list,'from_date':from_date,'to_date':to_date}
                        return render(request, 'report_app/absent_report/index.html', context)    
                    if department_id != None and designation_id != None:
                        if work_place:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id) & Q(to_date__lte =date,branch__id=branch_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date, ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        else:
                            employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department_id.id,designation__id=designation_id.id)
                            leave_employee = leave_models.LeaveAplications.objects.filter(Q(from_date__gte=date,branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id) & Q(to_date__lte =date,branch__id=branch_id.id,employee__department__id=department_id.id,employee__designation__id=designation_id.id)).values_list("employee", flat=True)
                            all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=date,branch=branch_id,employee__department__id=department_id.id,employee__designation__id=designation_id.id).values_list('employee', flat=True)
                            all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = date,department__id=department_id.id,designation__id=designation_id.id ).values_list('id',flat=True)
                            employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join)).exclude(id__in=list(leave_employee))
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    
                        all_absent_list=[]
                        for employee in employee_list:
                            absent_report=[]
                            
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            absent=employee_context['total_absent']
                           
                            if absent > 0:
                                absent_report.append(employee.name_en)
                                absent_report.append(employee.employee_code)
                                absent_report.append(employee.department)
                                absent_report.append(employee.designation)
                                absent_report.append(employee.work_place)
                                absent_report.append(absent)
                                all_absent_list.append(absent_report)
           
                        
                        context = {'form': form,'date_form':date_form,'all_absent_list':all_absent_list,'company_info':company_info,'user_permission_list':user_permission_list,'from_date':from_date,'to_date':to_date}
                        return render(request, 'report_app/absent_report/index.html', context)  
        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms()
                date_form=absent_report_forms.BranchAbsentReportForm()
               
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=absent_report_forms.BranchAbsentReportForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=absent_report_forms.BranchAbsentReportForm()
                date_form.fields['Work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=absent_report_forms.BranchAbsentReportForm()
                date_form.fields['Work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                context = {'form': form,'date_form':date_form}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'report_app/absent_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')