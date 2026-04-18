from calendar import monthrange
import datetime
from django.shortcuts import render
from attendance_app.models import attendance_log_models,working_shift_setup_models
from hr_app.models import employee_models, designation_models,department_models,holiday_setup_models
from ..forms import attendance_report_forms, global_forms,attendance_summary_report_forms,ot_summary_report_forms
# from hr_app.views import global_function
from report_app.views import global_function
from mother_organization_app.models import branch_models,sister_organization_models
from django.contrib.auth.decorators import login_required
from permission_app.views import permission_function




@login_required
def ot_summary_reports_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_summary_reports' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = ot_summary_report_forms.SuperUserOTSummaryReportForm(request.POST)
                date_form = global_forms.DateWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    from_date=date_form.cleaned_data['from_date']
                    to_date=date_form.cleaned_data['to_date']
                    # work_place=date_form.cleaned_data['Work_place']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    department_temp=[]
                    total_ot=0
                    for department in department_list:
                        department_ot=[]
                        sub_total_ot=0
                        department_ot.append(department.name_en)
             
                        employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id)
                        for employee in employee_list:
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            if employee.over_time == 'Eligible':
                                sub_total_ot+=employee_context['total_OT']
                        total_ot+=sub_total_ot
                        department_ot.append(int(sub_total_ot))
                        department_temp.append(department_ot)
                    # print(department_temp)
                    context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,'total_ot':total_ot,'from_date':from_date,'to_date':to_date}
                    return render(request, 'report_app/ot_summary_report/index.html',context) 
            elif request.user.user_type=='Mother_Organization_admin':
                form = ot_summary_report_forms.MotherUserOTSummaryReportForm(request.POST)
                date_form = global_forms.DateWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    from_date=date_form.cleaned_data['from_date']
                    to_date=date_form.cleaned_data['to_date']
                    # work_place=date_form.cleaned_data['Work_place']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    department_temp=[]
                    total_ot=0
                    for department in department_list:
                        department_ot=[]
                        sub_total_ot=0
                        department_ot.append(department.name_en)
                
                        employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id)
                        for employee in employee_list:
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            if employee.over_time == 'Eligible':
                                sub_total_ot+=employee_context['total_OT']
                        total_ot+=sub_total_ot
                        department_ot.append(int(sub_total_ot))
                        department_temp.append(department_ot)
                    # print(department_temp)
                    context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,'total_ot':total_ot,'from_date':from_date,'to_date':to_date}
                    return render(request, 'report_app/ot_summary_report/index.html',context) 
            elif request.user.user_type=='Sister_Organization_admin':
                form = ot_summary_report_forms.SisterUserOTSummaryReportForm(request.POST)
                date_form = global_forms.DateWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    from_date=date_form.cleaned_data['from_date']
                    to_date=date_form.cleaned_data['to_date']
              
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    department_temp=[]
                    total_ot=0
                    for department in department_list:
                        department_ot=[]
                        sub_total_ot=0
                        department_ot.append(department.name_en)
                        employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id)
                        for employee in employee_list:
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            if employee.over_time == 'Eligible':
                                sub_total_ot+=employee_context['total_OT']
                        total_ot+=sub_total_ot
                        department_ot.append(int(sub_total_ot))
                        department_temp.append(department_ot)
                    # print(department_temp)
                    context = {'form': form,'date_form':date_form,'department_temp':department_temp,'company_info':company_info,'total_ot':total_ot,'from_date':from_date,'to_date':to_date}
                    return render(request, 'report_app/ot_summary_report/index.html',context)
            elif request.user.user_type == 'Branch':
                # date_form=ot_summary_report_forms.DateWiseForm(request.POST)
                date_form = global_forms.DateWiseForm(request.POST)

                if date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    from_date=date_form.cleaned_data['from_date']
                    to_date=date_form.cleaned_data['to_date']
                    # work_place=date_form.cleaned_data['Work_place']
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    department_list=department_models.Departments.objects.filter(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    # department_list=department_models.Departments.objects.filter(id=222)
                    department_temp=[]
                    total_ot=0
                    grand_total_manpower=0
                    for department in department_list:
                        department_ot=[]
                        sub_total_ot=0
                        total_manpower=0
                        department_ot.append(department.name_en)
                
                        # employee_list=employee_models.Employees.objects.filter(department__id=department.id,branch__id=branch_id.id)
                        employee_list = employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department.id,)
                        all_leftee  = employee_models.LefteeSheet.objects.filter(leftee_date__lte=from_date,branch=branch_id,department__id=department.id,).values_list('employee', flat=True)
                        all_new_join = employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__gte = to_date,department__id=department.id, ).values_list('id',flat=True)
                        employee_list = employee_list.exclude(id__in = list(all_leftee)).exclude(id__in=list(all_new_join))
                        for employee in employee_list:
                            employee_context=global_function.partial_single_employee_attendance_parameters(employee, from_date,to_date, from_date.year)
                            if employee.over_time == 'Eligible':
                                sub_total_ot+=round(employee_context['total_OT'],2)
                                if employee_context['total_OT'] >0:
                                    total_manpower+=1
                        total_ot+=round(sub_total_ot,2)
                        grand_total_manpower+=total_manpower
                        department_ot.append(round(sub_total_ot,2))
                        department_ot.append(total_manpower)
                        department_temp.append(department_ot)
                    # print(department_temp)
                    context = {'date_form':date_form,'department_temp':department_temp,'company_info':company_info,'total_ot':total_ot,'from_date':from_date,'to_date':to_date,'user_permission_list':user_permission_list,'grand_total_manpower':grand_total_manpower}
                    return render(request, 'report_app/ot_summary_report/index.html',context)  

                       
        else:                       
            if request.user.is_superuser==True:
                form = ot_summary_report_forms.SuperUserOTSummaryReportForm()
                date_form = global_forms.DateWiseForm()
                # print(date_form)
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = ot_summary_report_forms.MotherUserOTSummaryReportForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form = global_forms.DateWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = ot_summary_report_forms.SisterUserOTSummaryReportForm()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form = global_forms.DateWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                date_form = global_forms.DateWiseForm()
                context = {'date_form':date_form}
        if request.user.user_type == 'Branch':
            context = {'date_form':date_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'report_app/ot_summary_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')