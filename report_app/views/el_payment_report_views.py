from django.shortcuts import render
from ..forms import global_forms,intime_outtime_missing_report_forms,increment_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models,working_place_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import global_function
from attendance_app.models import attendance_log_models
from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from permission_app.views import permission_function
import datetime
from permission_app.views import permission_function
from payroll_app.models import el_payment_models
def el_payment_report_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if request.method == "POST":
        if request.user.is_superuser==True:
            form = increment_report_forms.SuperUserIncrementReportForm(request.POST)
            month_form=global_forms.ELYearMonthWiseForm(request.POST)
            if form.is_valid() and month_form.is_valid():
                mother_organization_id = form.cleaned_data['mother_organization']
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']
                month=month_form.cleaned_data['month']
                status=month_form.cleaned_data['status']
                year=month_form.cleaned_data['year']
                department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                department_temp=[]
                grand_present_gross=0
                grand_increment_total=0
                grand_increment_gross_total=0
                grand_payable_total=0
                for department in department_list:
                    increment_list=[]
                    employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,employee__over_time=status).order_by('employee__employee_code')
                    sub_curr_yr_amt=0
                    sub_pre_Yr_Amt=0
                    sub_total=0
                    sub_payable=0
                    if employee_list:
                        increment_list.append(department.name_en)
                        all_employee_list=[]
                        for employee in employee_list:
                            # print('employee',employee)
                            all_increment_list=[]
                            all_increment_list.append(employee.employee.name_en)
                            all_increment_list.append(employee.employee.employee_code)
                            all_increment_list.append(employee.employee.joining_date)
                            all_increment_list.append(employee.designation)
                            all_increment_list.append(employee.basic)
                            all_increment_list.append(employee.hr)
                            all_increment_list.append(employee.other)
                            all_increment_list.append(employee.gross_salary)
                            all_increment_list.append(employee.one_day_salary)
                            all_increment_list.append(employee.attendance_day)
                            all_increment_list.append(employee.use_of_el)
                            all_increment_list.append(employee.current_year_el)
                            all_increment_list.append(employee.current_year_amount)
                            all_increment_list.append(employee.pre_year_el)
                            all_increment_list.append(employee.pre_year_amount)

                            all_increment_list.append(employee.total_el_amount)
                            all_increment_list.append(employee.payable_amount)
                            all_increment_list.append(employee.total_el)
                            all_increment_list.append(employee.balance_el)
                            sub_curr_yr_amt+=employee.current_year_amount
                            sub_pre_Yr_Amt+=employee.pre_year_amount
                            sub_total+=employee.total_el_amount
                            sub_payable +=employee.payable_amount
                            increment_list.append(all_increment_list)
                        all_employee_list.append(increment_list)
                        all_employee_list.append(sub_curr_yr_amt)
                        all_employee_list.append(sub_pre_Yr_Amt)
                        all_employee_list.append(sub_total)
                        all_employee_list.append(sub_payable)
                        department_temp.append(all_employee_list)
                        grand_present_gross+=sub_curr_yr_amt
                        grand_increment_total+=sub_curr_yr_amt
                        grand_increment_gross_total+=sub_pre_Yr_Amt
                        grand_payable_total+=sub_payable
                print(department_temp)
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                context = {'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'grand_payable_total':grand_payable_total,'status':status}
                return render(request, 'report_app/el/index.html', context)  
        elif request.user.user_type=='Mother_Organization_admin':
            form = increment_report_forms.MotherUserIncrementReportForm(request.POST)
            month_form=global_forms.ELYearMonthWiseForm(request.POST)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
            if form.is_valid() and month_form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = form.cleaned_data['sister_organization']
                branch_id = form.cleaned_data['branch']
                month=month_form.cleaned_data['month']
                status=month_form.cleaned_data['status']
                year=month_form.cleaned_data['year']
                department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                department_temp=[]
                grand_present_gross=0
                grand_increment_total=0
                grand_increment_gross_total=0
                grand_payable_total=0
                for department in department_list:
                    increment_list=[]
                    employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,employee__over_time=status).order_by('employee__employee_code')
                    sub_curr_yr_amt=0
                    sub_pre_Yr_Amt=0
                    sub_total=0
                    sub_payable=0
                    if employee_list:
                        increment_list.append(department.name_en)
                        all_employee_list=[]
                        for employee in employee_list:
                            # print('employee',employee)
                            all_increment_list=[]
                            all_increment_list.append(employee.employee.name_en)
                            all_increment_list.append(employee.employee.employee_code)
                            all_increment_list.append(employee.employee.joining_date)
                            all_increment_list.append(employee.designation)
                            all_increment_list.append(employee.basic)
                            all_increment_list.append(employee.hr)
                            all_increment_list.append(employee.other)
                            all_increment_list.append(employee.gross_salary)
                            all_increment_list.append(employee.one_day_salary)
                            all_increment_list.append(employee.attendance_day)
                            all_increment_list.append(employee.use_of_el)
                            all_increment_list.append(employee.current_year_el)
                            all_increment_list.append(employee.current_year_amount)
                            all_increment_list.append(employee.pre_year_el)
                            all_increment_list.append(employee.pre_year_amount)

                            all_increment_list.append(employee.total_el_amount)
                            all_increment_list.append(employee.payable_amount)
                            all_increment_list.append(employee.total_el)
                            all_increment_list.append(employee.balance_el)
                            sub_curr_yr_amt+=employee.current_year_amount
                            sub_pre_Yr_Amt+=employee.pre_year_amount
                            sub_total+=employee.total_el_amount
                            sub_payable +=employee.payable_amount
                            increment_list.append(all_increment_list)
                        all_employee_list.append(increment_list)
                        all_employee_list.append(sub_curr_yr_amt)
                        all_employee_list.append(sub_pre_Yr_Amt)
                        all_employee_list.append(sub_total)
                        all_employee_list.append(sub_payable)
                        department_temp.append(all_employee_list)
                        grand_present_gross+=sub_curr_yr_amt
                        grand_increment_total+=sub_curr_yr_amt
                        grand_increment_gross_total+=sub_pre_Yr_Amt
                        grand_payable_total+=sub_payable
                print(department_temp)
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                context = {'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'grand_payable_total':grand_payable_total,'status':status}
                return render(request, 'report_app/el/index.html', context)  
        elif request.user.user_type=='Sister_Organization_admin':
            form = increment_report_forms.SisterUserIncrementReportForm(request.POST)
            month_form=global_forms.ELYearMonthWiseForm(request.POST)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
            if form.is_valid() and month_form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = request.user.sister_organization
                branch_id = form.cleaned_data['branch']
                month=month_form.cleaned_data['month']
                year=month_form.cleaned_data['year']
                status=month_form.cleaned_data['status']
                line=form.cleaned_data['working_place']
                department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                department_temp=[]
                grand_present_gross=0
                grand_increment_total=0
                grand_increment_gross_total=0
                grand_payable_total=0
                for department in department_list:
                    increment_list=[]
                    if line:
                        if status:
                            employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,employee__working_place=line,employee__over_time=status).order_by('employee__employee_code')
                        else:
                            employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,employee__working_place=line).order_by('employee__employee_code')
                            
                    else:
                        if status:
                            employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,employee__over_time=status).order_by('employee__employee_code')
                        else:
                            employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year).order_by('employee__employee_code')
                    sub_curr_yr_amt=0
                    sub_pre_Yr_Amt=0
                    sub_total=0
                    sub_payable=0
                    if employee_list:
                        increment_list.append(department.name_en)
                        all_employee_list=[]
                        for employee in employee_list:
                            # print('employee',employee)
                            all_increment_list=[]
                            all_increment_list.append(employee.employee.name_en)
                            all_increment_list.append(employee.employee.employee_code)
                            all_increment_list.append(employee.employee.joining_date)
                            all_increment_list.append(employee.designation)
                            all_increment_list.append(employee.basic)
                            all_increment_list.append(employee.hr)
                            all_increment_list.append(employee.other)
                            all_increment_list.append(employee.gross_salary)
                            all_increment_list.append(employee.one_day_salary)
                            all_increment_list.append(employee.attendance_day)
                            all_increment_list.append(employee.use_of_el)
                            all_increment_list.append(employee.current_year_el)
                            all_increment_list.append(employee.current_year_amount)
                            all_increment_list.append(employee.pre_year_el)
                            all_increment_list.append(employee.pre_year_amount)

                            all_increment_list.append(employee.total_el_amount)
                            all_increment_list.append(employee.payable_amount)
                            all_increment_list.append(employee.total_el)
                            all_increment_list.append(employee.balance_el)
                            sub_curr_yr_amt+=employee.current_year_amount
                            sub_pre_Yr_Amt+=employee.pre_year_amount
                            sub_total+=employee.total_el_amount
                            sub_payable +=employee.payable_amount
                            increment_list.append(all_increment_list)
                        all_employee_list.append(increment_list)
                        all_employee_list.append(sub_curr_yr_amt)
                        all_employee_list.append(sub_pre_Yr_Amt)
                        all_employee_list.append(sub_total)
                        all_employee_list.append(sub_payable)
                        department_temp.append(all_employee_list)
                        grand_present_gross+=sub_curr_yr_amt
                        grand_increment_total+=sub_curr_yr_amt
                        grand_increment_gross_total+=sub_pre_Yr_Amt
                        grand_payable_total+=sub_payable
                print(department_temp)
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                context = {'month_form':month_form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'grand_payable_total':grand_payable_total,'status':status}
                return render(request, 'report_app/el/index.html', context)     
        elif request.user.user_type == 'Branch':
            month_form=global_forms.ELYearMonthWiseForm(request.POST)
            form=global_forms.WorkingPlaceSeacrhELForms(request.POST)
            form.fields['working_place'].queryset =working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch_id=request.user.branch)
            if month_form.is_valid() and form.is_valid():
                mother_organization_id = request.user.mother_organization
                sister_organization_id = request.user.sister_organization
                branch_id = request.user.branch
                month=month_form.cleaned_data['month']
                year=month_form.cleaned_data['year']
                status=month_form.cleaned_data['status']
                line=form.cleaned_data['working_place']
                department_list=department_models.Departments.objects.filter(branch__id=branch_id.id)
                department_temp=[]
                grand_present_gross=0
                grand_increment_total=0
                grand_increment_gross_total=0
                grand_payable_total=0
                for department in department_list:
                    increment_list=[]
                    if line:
                        if status:
                            employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,employee__working_place=line,employee__over_time=status).order_by('employee__employee_code')
                        else:
                            employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,employee__working_place=line).order_by('employee__employee_code')
                    else:
                        if status:
                            employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year,employee__over_time=status).order_by('employee__employee_code')
                        else:
                            employee_list=el_payment_models.ELPayment.objects.filter(branch__id=branch_id.id,employee__department__id=department.id,month=month,year=year).order_by('employee__employee_code')
                    sub_curr_yr_amt=0
                    sub_pre_Yr_Amt=0
                    sub_total=0
                    sub_payable=0
                    if employee_list:
                        increment_list.append(department.name_en)
                        all_employee_list=[]
                        for employee in employee_list:
                            # print('employee',employee)
                            all_increment_list=[]
                            all_increment_list.append(employee.employee.name_en)
                            all_increment_list.append(employee.employee.employee_code)
                            all_increment_list.append(employee.employee.joining_date)
                            all_increment_list.append(employee.designation)
                            all_increment_list.append(employee.basic)
                            all_increment_list.append(employee.hr)
                            all_increment_list.append(employee.other)
                            all_increment_list.append(employee.gross_salary)
                            all_increment_list.append(employee.one_day_salary)
                            all_increment_list.append(employee.attendance_day)
                            all_increment_list.append(employee.use_of_el)
                            all_increment_list.append(employee.current_year_el)
                            all_increment_list.append(employee.current_year_amount)
                            all_increment_list.append(employee.pre_year_el)
                            all_increment_list.append(employee.pre_year_amount)

                            all_increment_list.append(employee.total_el_amount)
                            all_increment_list.append(employee.payable_amount)
                            all_increment_list.append(employee.total_el)
                            all_increment_list.append(employee.balance_el)
                            sub_curr_yr_amt+=employee.current_year_amount
                            sub_pre_Yr_Amt+=employee.pre_year_amount
                            sub_total+=employee.total_el_amount
                            sub_payable +=employee.payable_amount
                            increment_list.append(all_increment_list)
                        all_employee_list.append(increment_list)
                        all_employee_list.append(sub_curr_yr_amt)
                        all_employee_list.append(sub_pre_Yr_Amt)
                        all_employee_list.append(sub_total)
                        all_employee_list.append(sub_payable)
                        department_temp.append(all_employee_list)
                        grand_present_gross+=sub_curr_yr_amt
                        grand_increment_total+=sub_curr_yr_amt
                        grand_increment_gross_total+=sub_pre_Yr_Amt
                        grand_payable_total+=sub_payable
                print(department_temp)
                company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                context = {'month_form':month_form,'form':form,'department_temp':department_temp,'company_info':company_info,'grand_present_gross':grand_present_gross,'grand_increment_total':grand_increment_total,'grand_increment_gross_total':grand_increment_gross_total,'grand_payable_total':grand_payable_total,'month': datetime.date(1900, int(month), 1).strftime('%B'),'year':year,'line':line,'status':status}
                return render(request, 'report_app/el/index.html', context)  
    else:
        if request.user.is_superuser==True:
            form = increment_report_forms.SuperUserIncrementReportForm()
            month_form=global_forms.ELYearMonthWiseForm()
            context = {'form': form,'month_form':month_form}
        elif request.user.user_type=='Mother_Organization_admin':
            form = increment_report_forms.MotherUserIncrementReportForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
            month_form=global_forms.ELYearMonthWiseForm()
            context = {'form': form,'month_form':month_form}
        elif request.user.user_type=='Sister_Organization_admin':
            form = increment_report_forms.SisterUserIncrementReportForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
            month_form=global_forms.ELYearMonthWiseForm()
            context = {'form': form,'month_form':month_form}
        elif request.user.user_type == 'Branch':
            month_form=global_forms.ELYearMonthWiseForm()
            form=global_forms.WorkingPlaceSeacrhELForms()
            form.fields['working_place'].queryset =working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch_id=request.user.branch)
            context = {'month_form':month_form,'form':form}
    if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        context = {'month_form':month_form,'form':form,'user_permission_list':user_permission_list}
    elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
        context = {'form': form,'month_form':month_form}
    return render(request, 'report_app/el/index.html', context)
