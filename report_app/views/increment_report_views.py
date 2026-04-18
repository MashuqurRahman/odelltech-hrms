from django.shortcuts import render
from ..forms import global_forms,intime_outtime_missing_report_forms,increment_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from attendance_app.models import attendance_log_models
from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from permission_app.views import permission_function
from datetime import datetime,date
from permission_app.views import permission_function
from payroll_app.models import increment_models,payroll_models
from odell_hrm_project import global_function as global_custom_round
from django.db.models import OuterRef, Subquery
def increment_report_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'increment_Report' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = increment_report_forms.SuperUserIncrementReportForm(request.POST)
                month_form=global_forms.YearMonthStatusForm(request.POST)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year']
                    status=month_form.cleaned_data['status']
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grand_present_gross=0
                    grand_increment_total=0
                    grand_increment_gross_total=0
                    total_manpower=0
                    for department in department_list:
                        increment_list=[]
                        if status == 'regular':
                            if int(month) == 12:
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department.id,emplyment_status = 'running',joining_date__lte=date(2023, 12, 31)).exclude(grade=None)|employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,department__id=department.id,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(grade=None)
                            else:
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,department__id=department.id,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(grade=None)
                        else:
                            exclude_id=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch_id.id,employee__department__id=department.id).values_list('employee',flat=True)
                            latest_increments_employee_ids = increment_models.Increments.objects.filter(branch__id=branch_id.id,month=month,year__lt=year,status='approved',employee__grade=None,employee__department__id=department.id,id=Subquery(increment_models.Increments.objects.filter(employee=OuterRef('employee')).order_by('-year', '-month', '-created_date').values('id')[:1])).values_list('employee',flat=True)
                            emloyee_who_got_at_least_one_inc = increment_models.Increments.objects.filter(status='approved',employee__emplyment_status='running',employee__grade=None).values_list('employee',flat=True)

                            employee_ids=employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year,grade=None,department__id=department.id).values_list('id',flat=True).exclude(id__in=list(emloyee_who_got_at_least_one_inc))
                            new_list=list(employee_ids)+list(latest_increments_employee_ids)
                            employee_list=employee_models.Employees.objects.filter(id__in=list(new_list)).exclude(id__in=list(exclude_id))
                        sub_present_gross=0
                        sub_increment_total=0
                        increment_gross_total=0
                        if employee_list:
                            increment_list.append(department.name_en)
                            all_employee_list=[]
                            for employee in employee_list:
                                increment_amount=0
                                all_increment_list=[]
                                all_increment_list.append(employee.name_en)
                                all_increment_list.append(employee.employee_code)
                                all_increment_list.append(employee.joining_date)
                                gross=employee.gross_salary
                                sub_present_gross+=gross
                                all_increment_list.append(gross)
                                food=global_function.food_allowance(employee)
                                conveyance=global_function.conveyance_allowance(employee)
                                medical=global_function.medical_allowance(employee)
                                gross_without_benefit=gross-food-conveyance-medical
                                if employee.grade==None:
                                    increment_amount=global_custom_round.custom_round((gross_without_benefit/100)*3.5)
                                else:
                                    increment_amount=global_custom_round.custom_round((gross_without_benefit/100)*9)
                                gross=employee.gross_salary+increment_amount
                                total_manpower+=1
                                sub_increment_total+=increment_amount
                                all_increment_list.append(increment_amount)
                                increment_gross= gross+increment_amount
                                increment_gross_total+=increment_gross
                                all_increment_list.append(increment_gross)
                                all_increment_list.append(employee.grade)
                                all_increment_list.append(employee.designation)
                                increment_list.append(all_increment_list)
                            all_employee_list.append(increment_list)
                            all_employee_list.append(sub_present_gross)
                            all_employee_list.append(sub_increment_total)
                            all_employee_list.append(increment_gross_total)
                            department_temp.append(all_employee_list)
                            grand_present_gross+=sub_present_gross
                            grand_increment_total+=sub_increment_total
                            grand_increment_gross_total+=increment_gross_total
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    context = {'form':form,'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'total_manpower':total_manpower,'month':datetime(1900, int(month), 1).strftime('%B'),'year':year,'status':status}
                    return render(request, 'report_app/increment/index.html', context)  
            elif request.user.user_type=='Mother_Organization_admin':
                form = increment_report_forms.MotherUserIncrementReportForm(request.POST)
                month_form=global_forms.YearMonthStatusForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year']
                    status=month_form.cleaned_data['status']
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grand_present_gross=0
                    grand_increment_total=0
                    grand_increment_gross_total=0
                    for department in department_list:
                        increment_list=[]
                        if status == 'regular':
                            if int(month) == 12:
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department.id,emplyment_status = 'running',joining_date__lte=date(2023, 12, 31)).exclude(grade=None)|employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,department__id=department.id,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(grade=None)
                            else:
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,department__id=department.id,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(grade=None)
                        else:
                            exclude_id=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch_id.id,employee__department__id=department.id).values_list('employee',flat=True)
                            latest_increments_employee_ids = increment_models.Increments.objects.filter(branch__id=branch_id.id,month=month,year__lt=year,status='approved',employee__grade=None,employee__department__id=department.id,id=Subquery(increment_models.Increments.objects.filter(employee=OuterRef('employee')).order_by('-year', '-month', '-created_date').values('id')[:1])).values_list('employee',flat=True)

                            emloyee_who_got_at_least_one_inc = increment_models.Increments.objects.filter(status='approved',employee__emplyment_status='running',employee__grade=None).values_list('employee',flat=True)

                            employee_ids=employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year,grade=None,department__id=department.id).values_list('id',flat=True).exclude(id__in=list(emloyee_who_got_at_least_one_inc))

                            new_list=list(employee_ids)+list(latest_increments_employee_ids)
                            employee_list=employee_models.Employees.objects.filter(id__in=list(new_list)).exclude(id__in=list(exclude_id))
                        sub_present_gross=0
                        sub_increment_total=0
                        increment_gross_total=0
                        if employee_list:
                            increment_list.append(department.name_en)
                            all_employee_list=[]
                            for employee in employee_list:
                                all_increment_list=[]
                                all_increment_list.append(employee.name_en)
                                all_increment_list.append(employee.employee_code)
                                all_increment_list.append(employee.joining_date)
                                gross=employee.gross_salary
                                sub_present_gross+=gross
                                all_increment_list.append(gross)
                                food=global_function.food_allowance(employee)
                                conveyance=global_function.conveyance_allowance(employee)
                                medical=global_function.medical_allowance(employee)
                                gross_without_benefit=gross-food-conveyance-medical
                                if employee.grade==None:
                                    increment_amount=global_custom_round.custom_round((gross_without_benefit/100)*3.5)
                                else:
                                    increment_amount=global_custom_round.custom_round((gross_without_benefit/100)*9)
                                sub_increment_total+=increment_amount
                                all_increment_list.append(increment_amount)
                                increment_gross= gross+increment_amount
                                increment_gross_total+=increment_gross
                                all_increment_list.append(increment_gross)
                                all_increment_list.append(employee.grade)
                                all_increment_list.append(employee.designation)
                                increment_list.append(all_increment_list)
                            all_employee_list.append(increment_list)
                            all_employee_list.append(sub_present_gross)
                            all_employee_list.append(sub_increment_total)
                            all_employee_list.append(increment_gross_total)
                            department_temp.append(all_employee_list)
                            grand_present_gross+=sub_present_gross
                            grand_increment_total+=sub_increment_total
                            grand_increment_gross_total+=increment_gross_total
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    context = {'form':form,'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'month':datetime(1900, int(month), 1).strftime('%B'),'year':year,'status':status}
                    return render(request, 'report_app/increment/index.html', context) 
            elif request.user.user_type=='Sister_Organization_admin':
                form = increment_report_forms.SisterUserIncrementReportForm(request.POST)
                month_form=global_forms.YearMonthStatusForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year']
                    status=month_form.cleaned_data['status']
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grand_present_gross=0
                    grand_increment_total=0
                    grand_increment_gross_total=0
                    for department in department_list:
                        increment_list=[]
                        if status == 'regular':
                            if int(month) == 12:
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department.id,emplyment_status = 'running',joining_date__lte=date(2023, 12, 31)).exclude(grade=None)|employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,department__id=department.id,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(grade=None)
                            else:
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,department__id=department.id,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(grade=None)
                        else:
                            exclude_id=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch_id.id,employee__department__id=department.id).values_list('employee',flat=True)
                            latest_increments_employee_ids = increment_models.Increments.objects.filter(branch__id=branch_id.id,month=month,year__lt=year,status='approved',employee__grade=None,employee__department__id=department.id,id=Subquery(increment_models.Increments.objects.filter(employee=OuterRef('employee')).order_by('-year', '-month', '-created_date').values('id')[:1])).values_list('employee',flat=True)

                            emloyee_who_got_at_least_one_inc = increment_models.Increments.objects.filter(status='approved',employee__emplyment_status='running',employee__grade=None).values_list('employee',flat=True)

                            employee_ids=employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year,grade=None,department__id=department.id).values_list('id',flat=True).exclude(id__in=list(emloyee_who_got_at_least_one_inc))

                            new_list=list(employee_ids)+list(latest_increments_employee_ids)
                            employee_list=employee_models.Employees.objects.filter(id__in=list(new_list)).exclude(id__in=list(exclude_id))
                        sub_present_gross=0
                        sub_increment_total=0
                        increment_gross_total=0
                        if employee_list:
                            increment_list.append(department.name_en)
                            all_employee_list=[]
                            for employee in employee_list:
                                all_increment_list=[]
                                all_increment_list.append(employee.name_en)
                                all_increment_list.append(employee.employee_code)
                                all_increment_list.append(employee.joining_date)
                                gross=employee.gross_salary
                                sub_present_gross+=gross
                                all_increment_list.append(gross)
                                food=global_function.food_allowance(employee)
                                conveyance=global_function.conveyance_allowance(employee)
                                medical=global_function.medical_allowance(employee)
                                gross_without_benefit=gross-food-conveyance-medical
                                if employee.grade==None:
                                    increment_amount=global_custom_round.custom_round((gross_without_benefit/100)*3.5)
                                else:
                                    increment_amount=global_custom_round.custom_round((gross_without_benefit/100)*9)
                                sub_increment_total+=increment_amount
                                all_increment_list.append(increment_amount)
                                increment_gross= gross+increment_amount
                                increment_gross_total+=increment_gross
                                all_increment_list.append(increment_gross)
                                all_increment_list.append(employee.grade)
                                all_increment_list.append(employee.designation)
                                increment_list.append(all_increment_list)
                            all_employee_list.append(increment_list)
                            all_employee_list.append(sub_present_gross)
                            all_employee_list.append(sub_increment_total)
                            all_employee_list.append(increment_gross_total)
                            department_temp.append(all_employee_list)
                            grand_present_gross+=sub_present_gross
                            grand_increment_total+=sub_increment_total
                            grand_increment_gross_total+=increment_gross_total
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    context = {'form':form,'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'month':datetime(1900, int(month), 1).strftime('%B'),'year':year,'status':status}
                    return render(request, 'report_app/increment/index.html', context)     
            elif request.user.user_type == 'Branch':
                month_form=global_forms.YearMonthStatusForm(request.POST)
                if month_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year']
                    status=month_form.cleaned_data['status']
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grand_present_gross=0
                    grand_increment_total=0
                    grand_increment_gross_total=0
                    total_manpower=0
                    for department in department_list:
                        increment_list=[]
                        if status == 'regular':
                            if int(month) == 12:
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,department__id=department.id,emplyment_status = 'running',joining_date__lte=date(2023, 12, 31)).exclude(grade=None)|employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,department__id=department.id,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(grade=None)
                            else:
                                employee_list=employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,department__id=department.id,emplyment_status = 'running',joining_date__year__lt=year).exclude(joining_date__lte=date(2023, 12, 31)).exclude(grade=None)
                        else:
                            exclude_id=increment_models.Increments.objects.filter(month=month,year=year,branch__id=branch_id.id,employee__department__id=department.id).values_list('employee',flat=True)
                            latest_increments_employee_ids = increment_models.Increments.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year__lt=year,status='approved',employee__grade=None,id=Subquery(increment_models.Increments.objects.filter(employee=OuterRef('employee')).order_by('-year', '-month', '-created_date').values('id')[:1])).values_list('employee',flat=True)
                            emloyee_who_got_at_least_one_inc = increment_models.Increments.objects.filter(status='approved',employee__emplyment_status='running',employee__grade=None).values_list('employee',flat=True)

                            employee_ids=employee_models.Employees.objects.filter(branch__id=branch_id.id,joining_date__month=month,emplyment_status = 'running',joining_date__year__lt=year,grade=None,department__id=department.id).values_list('id',flat=True).exclude(id__in=list(emloyee_who_got_at_least_one_inc))

                            new_list=list(employee_ids)+list(latest_increments_employee_ids)
                            employee_list=employee_models.Employees.objects.filter(id__in=list(new_list)).exclude(id__in=list(exclude_id))
                        sub_present_gross=0
                        sub_increment_total=0
                        increment_gross_total=0
                        if employee_list:
                            increment_list.append(department.name_en)
                            all_employee_list=[]
                            for employee in employee_list:

                                all_increment_list=[]
                                all_increment_list.append(employee.name_en)
                                all_increment_list.append(employee.employee_code)
                                all_increment_list.append(employee.joining_date)
                                total_manpower+=1
                                gross=employee.gross_salary
                                sub_present_gross+=gross
                                all_increment_list.append(gross)
                                food=global_function.food_allowance(employee)
                                conveyance=global_function.conveyance_allowance(employee)
                                medical=global_function.medical_allowance(employee)
                                gross_without_benefit=gross-food-conveyance-medical
                                if employee.grade==None:
                                    increment_amount=global_custom_round.custom_round((gross_without_benefit/100)*3.5)
                                else:
                                    increment_amount=global_custom_round.custom_round((gross_without_benefit/100)*9)

                               
                                sub_increment_total+=increment_amount
                                all_increment_list.append(increment_amount)
                                increment_gross= gross+increment_amount
                                increment_gross_total+=increment_gross
                                all_increment_list.append(increment_gross)
                                all_increment_list.append(employee.grade)
                                all_increment_list.append(employee.designation)
                                increment_list.append(all_increment_list)
                            all_employee_list.append(increment_list)
                            all_employee_list.append(sub_present_gross)
                            all_employee_list.append(sub_increment_total)
                            all_employee_list.append(increment_gross_total)
                            department_temp.append(all_employee_list)
                            grand_present_gross+=sub_present_gross
                            grand_increment_total+=sub_increment_total
                            grand_increment_gross_total+=increment_gross_total
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    context = {'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'total_manpower':total_manpower,'month': datetime(1900, int(month), 1).strftime('%B'),'year':year,'status':status}
                    return render(request, 'report_app/increment/index.html', context)  
        else:
            if request.user.is_superuser==True:
                form = increment_report_forms.SuperUserIncrementReportForm()
                month_form=global_forms.YearMonthStatusForm()
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = increment_report_forms.MotherUserIncrementReportForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                month_form=global_forms.YearMonthStatusForm()
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = increment_report_forms.SisterUserIncrementReportForm()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                month_form=global_forms.YearMonthStatusForm()
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type == 'Branch':
                month_form=global_forms.YearMonthStatusForm()
                context = {'month_form':month_form}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'month_form':month_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'month_form':month_form}
        return render(request, 'report_app/increment/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    



def increment_report_final_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'increment_Report' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = increment_report_forms.SuperUserIncrementReportForm(request.POST)
                month_form=global_forms.YearMonthWiseStatusForm(request.POST)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year']
                    status=month_form.cleaned_data['status']
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grand_present_gross=0
                    grand_increment_total=0
                    grand_increment_gross_total=0
                    total_manpower=0
                    for department in department_list:
                        increment_list=[]
                        if status:
                            employee_list=increment_models.Increments.objects.filter(employee__branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,increment_type=status,status='approved')
                        else:
                            employee_list=increment_models.Increments.objects.filter(employee__branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,status='approved')
                        sub_present_gross=0
                        sub_increment_total=0
                        increment_gross_total=0
                        if employee_list:
                            increment_list.append(department.name_en)
                            all_employee_list=[]
                            for employee in employee_list:
                                increment_amount=0
                                all_increment_list=[]
                                all_increment_list.append(employee.employee.name_en)
                                all_increment_list.append(employee.employee.employee_code)
                                all_increment_list.append(employee.employee.joining_date)
                                total_manpower+=1
                                all_increment_list.append(employee.previous_gross)
                                sub_present_gross+=employee.previous_gross
                                increment_amount=employee.increment_amount
                                sub_increment_total+=increment_amount
                                all_increment_list.append(increment_amount)
                                increment_gross= employee.gross
                                increment_gross_total+=increment_gross
                                all_increment_list.append(increment_gross)
                                all_increment_list.append(employee.employee.grade)
                                all_increment_list.append(employee.employee.designation)
                                increment_list.append(all_increment_list)
                            all_employee_list.append(increment_list)
                            all_employee_list.append(sub_present_gross)
                            all_employee_list.append(sub_increment_total)
                            all_employee_list.append(increment_gross_total)
                            department_temp.append(all_employee_list)
                            grand_present_gross+=sub_present_gross
                            grand_increment_total+=sub_increment_total
                            grand_increment_gross_total+=increment_gross_total
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    context = {'form':form,'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'month':datetime(1900, int(month), 1).strftime('%B'),'year':year,'total_manpower':total_manpower,'status':status}
                    return render(request, 'report_app/increment/final_index.html', context)  
            elif request.user.user_type=='Mother_Organization_admin':
                form = increment_report_forms.MotherUserIncrementReportForm(request.POST)
                month_form=global_forms.YearMonthWiseStatusForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year']
                    status=month_form.cleaned_data['status']
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grand_present_gross=0
                    grand_increment_total=0
                    grand_increment_gross_total=0
                    total_manpower=0
                    for department in department_list:
                        increment_list=[]
                        if status:
                            employee_list=increment_models.Increments.objects.filter(employee__branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,increment_type=status,status='approved')
                        else:
                            employee_list=increment_models.Increments.objects.filter(employee__branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,status='approved')
                      
                        sub_present_gross=0
                        sub_increment_total=0
                        increment_gross_total=0
                        if employee_list:
                            increment_list.append(department.name_en)
                            all_employee_list=[]
                            for employee in employee_list:
                                increment_amount=0
                                all_increment_list=[]
                                all_increment_list.append(employee.employee.name_en)
                                all_increment_list.append(employee.employee.employee_code)
                                all_increment_list.append(employee.employee.joining_date)
                                total_manpower+=1
                                all_increment_list.append(employee.previous_gross)
                                sub_present_gross+=employee.previous_gross
                                increment_amount=employee.increment_amount
                                sub_increment_total+=increment_amount
                                all_increment_list.append(increment_amount)
                                increment_gross= employee.gross
                                increment_gross_total+=increment_gross
                                all_increment_list.append(increment_gross)
                                all_increment_list.append(employee.employee.grade)
                                all_increment_list.append(employee.employee.designation)
                                increment_list.append(all_increment_list)
                            all_employee_list.append(increment_list)
                            all_employee_list.append(sub_present_gross)
                            all_employee_list.append(sub_increment_total)
                            all_employee_list.append(increment_gross_total)
                            department_temp.append(all_employee_list)
                            grand_present_gross+=sub_present_gross
                            grand_increment_total+=sub_increment_total
                            grand_increment_gross_total+=increment_gross_total
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    context = {'form':form,'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'month':datetime(1900, int(month), 1).strftime('%B'),'year':year,'total_manpower':total_manpower,'status':status}
                    return render(request, 'report_app/increment/final_index.html', context) 
            elif request.user.user_type=='Sister_Organization_admin':
                form = increment_report_forms.SisterUserIncrementReportForm(request.POST)
                month_form=global_forms.YearMonthWiseStatusForm(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                if form.is_valid() and month_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year']
                    status=month_form.cleaned_data['status']
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grand_present_gross=0
                    grand_increment_total=0
                    grand_increment_gross_total=0
                    total_manpower=0
                    for department in department_list:
                        increment_list=[]

                        if status:
                            employee_list=increment_models.Increments.objects.filter(employee__branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,increment_type=status,status='approved')
                        else:
                            employee_list=increment_models.Increments.objects.filter(employee__branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,status='approved')
                      
                        sub_present_gross=0
                        sub_increment_total=0
                        increment_gross_total=0
                        if employee_list:
                            increment_list.append(department.name_en)
                            all_employee_list=[]
                            for employee in employee_list:
                                increment_amount=0
                                all_increment_list=[]
                                all_increment_list.append(employee.employee.name_en)
                                all_increment_list.append(employee.employee.employee_code)
                                all_increment_list.append(employee.employee.joining_date)
                                total_manpower+=1
                                all_increment_list.append(employee.previous_gross)
                                sub_present_gross+=employee.previous_gross
                                increment_amount=employee.increment_amount
                                sub_increment_total+=increment_amount
                                all_increment_list.append(increment_amount)
                                increment_gross= employee.gross
                                increment_gross_total+=increment_gross
                                all_increment_list.append(increment_gross)
                                all_increment_list.append(employee.employee.grade)
                                all_increment_list.append(employee.employee.designation)
                                increment_list.append(all_increment_list)
                            all_employee_list.append(increment_list)
                            all_employee_list.append(sub_present_gross)
                            all_employee_list.append(sub_increment_total)
                            all_employee_list.append(increment_gross_total)
                            department_temp.append(all_employee_list)
                            grand_present_gross+=sub_present_gross
                            grand_increment_total+=sub_increment_total
                            grand_increment_gross_total+=increment_gross_total
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    context = {'form':form,'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'month':datetime(1900, int(month), 1).strftime('%B'),'year':year,'total_manpower':total_manpower,'status':status}
                    return render(request, 'report_app/increment/final_index.html', context)     
            elif request.user.user_type == 'Branch':
                month_form=global_forms.YearMonthWiseStatusForm(request.POST)
                if month_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    month=month_form.cleaned_data['month']
                    year=month_form.cleaned_data['year']
                    status=month_form.cleaned_data['status']
                    department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                    department_temp=[]
                    grand_present_gross=0
                    grand_increment_total=0
                    grand_increment_gross_total=0
                    total_manpower=0
                    for department in department_list:
                        increment_list=[]

                        if status:
                            employee_list=increment_models.Increments.objects.filter(employee__branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,increment_type=status,status='approved')
                        else:
                            employee_list=increment_models.Increments.objects.filter(employee__branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,status='approved')
                      
                        sub_present_gross=0
                        sub_increment_total=0
                        increment_gross_total=0
                        if employee_list:
                            increment_list.append(department.name_en)
                            all_employee_list=[]
                            for employee in employee_list:
                                increment_amount=0
                                all_increment_list=[]
                                all_increment_list.append(employee.employee.name_en)
                                all_increment_list.append(employee.employee.employee_code)
                                all_increment_list.append(employee.employee.joining_date)
                                total_manpower+=1
                                all_increment_list.append(employee.previous_gross)
                                sub_present_gross+=employee.previous_gross
                                increment_amount=employee.increment_amount
                                sub_increment_total+=increment_amount
                                all_increment_list.append(increment_amount)
                                increment_gross= employee.gross
                                increment_gross_total+=increment_gross
                                all_increment_list.append(increment_gross)
                                all_increment_list.append(employee.employee.grade)
                                all_increment_list.append(employee.employee.designation)
                                increment_list.append(all_increment_list)
                            all_employee_list.append(increment_list)
                            all_employee_list.append(sub_present_gross)
                            all_employee_list.append(sub_increment_total)
                            all_employee_list.append(increment_gross_total)
                            department_temp.append(all_employee_list)
                            grand_present_gross+=sub_present_gross
                            grand_increment_total+=sub_increment_total
                            grand_increment_gross_total+=increment_gross_total
                    company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                    context = {'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'month':datetime(1900, int(month), 1).strftime('%B'),'year':year,'total_manpower':total_manpower,'status':status}
                    return render(request, 'report_app/increment/final_index.html', context)  
        else:
            if request.user.is_superuser==True:
                form = increment_report_forms.SuperUserIncrementReportForm()
                month_form=global_forms.YearMonthWiseStatusForm()
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = increment_report_forms.MotherUserIncrementReportForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                month_form=global_forms.YearMonthWiseStatusForm()
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = increment_report_forms.SisterUserIncrementReportForm()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                month_form=global_forms.YearMonthWiseStatusForm()
                context = {'form': form,'month_form':month_form}
            elif request.user.user_type == 'Branch':
                month_form=global_forms.YearMonthWiseStatusForm()
                context = {'month_form':month_form}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'month_form':month_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'month_form':month_form}
        return render(request, 'report_app/increment/final_index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')