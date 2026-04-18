
from re import S
from django.core.exceptions import ObjectDoesNotExist
from django.shortcuts import render,redirect, get_object_or_404
from payroll_app.models import payroll_models,benefites_models,el_payment_models
from hr_app.models import employee_models, leave_models, department_models
from payroll_app.forms import payroll_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Sum
# from hr_app.forms import payroll_forms
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from ..forms import payroll_forms,global_forms
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
import datetime
import pandas
from calendar import monthrange
from attendance_app.models import attendance_log_models
from payroll_app.models import over_time_models,lunch_bill_models,final_settlement_models
from mother_organization_app.models import branch_models, sister_organization_models
from permission_app.views.permission_function import has_permissions
import math
from report_app.views import global_function as report_global_function
from datetime import datetime as test_date, timedelta,date
import bangla
from django.db import IntegrityError
from num_to_words import num_to_word
@login_required
def final_settlemant_index_view(request):
    user_permission_list = has_permissions(request)
    # 'salary_sheet_index' in user_permission_list
    if  request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True or request.user.user_type == 'Branch':
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            search_form = global_forms.MotherAdminSingleIndexForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = global_forms.SisterAdminSingleIndexForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.user_type == 'Branch':
            month_wise_form = global_forms.YearMonthWiseForm()

        elif request.user.is_superuser == True:
            search_form = global_forms.SuperUserSearchSingleIndexForms()
            month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':
            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSingleIndexForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSingleIndexForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.user_type == 'Branch':
                search_form = global_forms.BranchAdminSingleIndexForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)

            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchSingleIndexForms(request.POST)
                month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if month_wise_form.is_valid():
                
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                month = month_wise_form.cleaned_data['month']
                year = month_wise_form.cleaned_data['year']
                request.session['month'] = int(month)
                request.session['year'] = int(year)
                employee_list=employee_models.LefteeSheet.objects.filter(month=month,year=year,branch__id=request.user.branch.id,employee_type='resign')
                all_employee=[]
                for employee in employee_list:
                    # if employee.leftee_date.date()-employee.employee.joining_date >= timedelta(days=1825):
                        all_employee.append(employee)
            
                # print('employee_list',employee_list)
                context = {
                    # 'search_form': search_form,
                    'month_wise_form':month_wise_form,
                    'branch': branch,
                    'all_employee':all_employee,
                    'month': date(1900, int(month), 1).strftime('%B'),
                    'year': year,
                    'user_permission_list': user_permission_list,
                }
                return render(request,'payroll/final_settlement/create.html', context)

            
        context = {
            # 'search_form': search_form,
            'month_wise_form':month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'payroll/final_settlement/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')
    

@login_required
def final_settlement_calculations_view(request):
    user_permission_list = has_permissions(request)
    try:
        employee_list = request.POST.getlist('final_settlement')
        month=request.session['month']
        year=request.session['year'] 
        for employee in employee_list:
            employee_obj=employee_models.LefteeSheet.objects.get(employee__id=int(employee))
            joining_date = employee_obj.employee.joining_date
            el_month=employee_obj.employee.joining_date.month
            leftee_date = employee_obj.leftee_date.date()
            difference = leftee_date - joining_date
            print('difference',difference.days)
            years = difference.days // 365
            remining_months=calculate_age_months(str(joining_date),str(leftee_date),date_format="%Y-%m-%d")
            months = (difference.days % 365) // 30
            temp_month=months
            days = (difference.days % 365) % 30
            service_length=calculate_age(str(joining_date),str(leftee_date),date_format="%Y-%m-%d")
            # print()
            Termination_benefits=0
            Termination_day=0

            if years == 3 :
                if remining_months>= 0 and remining_months < 8:
                  Termination_day+=7
                elif  remining_months >=8:

                  Termination_day+=15
            elif years >=4 and years<10:
                Termination_day=years*15
                if remining_months>= 4 and remining_months < 8:
                  Termination_day+=7
                elif  remining_months >=8:
                  Termination_day+=15


            elif years >=10:
                Termination_day=years*30
                if remining_months>= 4 and remining_months < 8:
                  Termination_day+=15
                elif  remining_months >=8:
                  Termination_day+=30
            food=global_function.food_allowance(employee_obj.employee)
            conveyance=global_function.conveyance_allowance(employee_obj.employee)
            medical=global_function.medical_allowance(employee_obj.employee)
            other=food+conveyance+medical
            basic=global_function.basic_calculation(employee_obj.employee)
            hr=global_function.house_rent(employee_obj.employee)
            Gorss_salary=employee_obj.employee.gross_salary
            one_day_salary= Gorss_salary/30
            one_day_salary=round(one_day_salary,2)
  
            Termination_benefits=(round(basic)/30)*Termination_day
            # print('Termination_benefits',Termination_benefits,'Termination_day',Termination_day)
            last_year_el=0
            # print('employee_obj.employee.id',employee_obj.employee.id)
            if employee_obj.application_date:
                late_application_difference = leftee_date - employee_obj.application_date
                # print('difference',difference.days)
                late_application_day= late_application_difference.days
            else:
                late_application_day= 0
            late_Termination_planty=0
            if late_application_day>=60:
                late_Termination_planty=0
            else:
                if late_application_day<0:
                    total_late_day=60
                else:
                    total_late_day=60-late_application_day
                late_Termination_planty=(round(basic)/30)*total_late_day
                
            try:
                old_el=el_payment_models.ELPayment.objects.get(employee__id=employee_obj.employee.id,month=el_month,year=int(year)-1)
            except:
                old_el=None
            try:
                current_el=el_payment_models.ELPayment.objects.get(employee__id=employee_obj.employee.id,month=el_month,year=int(year))
            except:
                current_el=None
            if current_el != None:
                last_year_el=current_el.balance_el
            else:
                if old_el !=None:
                    last_year_el=old_el.balance_el
                else:
                    last_year_el=0
            if employee_obj.employee.joining_date.month>=month:
                from_date=employee_obj.employee.joining_date.replace(year=int(year)-1) 
            else:
                from_date=employee_obj.employee.joining_date.replace(year=int(year)) 
            to_date=employee_obj.leftee_date.date()
            attendance=attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee_obj.employee.id,date__range=(from_date,to_date),log_deleted = False)
            Attendence=len(attendance)
            if employee_obj.employee.joining_date.month == month and current_el != None:
                from_date=employee_obj.employee.joining_date.replace(year=int(year)) 
                to_date=employee_obj.leftee_date.date()
                attendance=attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee_obj.employee.id,date__range=(from_date,to_date),log_deleted = False)
                Attendence=len(attendance)
            leave_form_date=from_date
            use_of_el_query=leave_models.LeaveAplications.objects.filter(from_date__gt=leave_form_date,employee__id=employee_obj.employee.id,leave_type='EL')
            use_of_el=0
            for item in use_of_el_query:
                temp=item.date_range.split(',')
                use_of_el+=len(temp)-1
            total_el=last_year_el+(Attendence/18)-use_of_el
            el_amount=one_day_salary*total_el
            payable_total_taka=round(el_amount)+round(Termination_benefits)-late_Termination_planty
            try:
                final_settlement_models.FinalSettlemnt.objects.create(mother_organization=employee_obj.employee.mother_organization,sister_organization=employee_obj.employee.sister_organization,branch=employee_obj.employee.branch,employee=employee_obj.employee,total_amount=payable_total_taka,el_amount=round(el_amount),Termination_benefits=round(Termination_benefits),due_amount=0,stamp_amount=20,late_Termination_planty=round(late_Termination_planty),el_amount_addvance=0,gross=employee_obj.employee.gross_salary,basic_salary=round(basic),house_rent=hr,food=food,medical=medical,convance=conveyance,month=month,year=year,created_user=request.user,service_length=service_length,total_el=total_el,with_late_Termination_planty=round(el_amount)+round(Termination_benefits))
            except IntegrityError as e:
                # Check if the error is a duplicate entry
                if 'Duplicate entry' in str(e):
                    messages.error(request, f"Duplicate entry for {employee_obj.employee}. Please check your data.")
                else:
                    messages.error(request, "An error occurred while creating the final settlement.")
        messages.success(request, 'Final Settlement Create ')
        return redirect('final-settlement-index')
    except ValueError:
        messages.error(request, 'Submission Is Not Possible')
        return HttpResponseRedirect(reverse('final-settlement-index'))
from dateutil.relativedelta import relativedelta  
def calculate_age(start_date_str, end_date_str, date_format="%Y-%m-%d"):
    start_date = datetime.strptime(start_date_str, date_format).date()
    end_date = datetime.strptime(end_date_str, date_format).date()

    difference = relativedelta(end_date + timedelta(days=1), start_date)
    
    return f" {bangla.convert_english_digit_to_bangla_digit(difference.years)} বছর, {bangla.convert_english_digit_to_bangla_digit(difference.months)} মাস, {bangla.convert_english_digit_to_bangla_digit(difference.days)} দিন "


def calculate_age_months(start_date_str, end_date_str, date_format="%Y-%m-%d"):
    # Parse the input date strings to datetime objects
    start_date = datetime.strptime(start_date_str, date_format)
    end_date = datetime.strptime(end_date_str, date_format)

    # Calculate the difference in years, months, and days
    difference = relativedelta(end_date, start_date)

    # Get the remaining months directly from the relativedelta object
    remaining_months = difference.months

    return remaining_months
@login_required
def final_settlemant_create_index_view(request):
    user_permission_list = has_permissions(request)
    # 'salary_sheet_index' in user_permission_list
    if  request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True or request.user.user_type == 'Branch':
        notification=global_function.notifications(request)
        if request.user.user_type == 'Mother_Organization_admin':
            final_settlement=final_settlement_models.FinalSettlemnt.objects.filter(mother_organization_id__id =request.user.mother_organization_id)

        elif request.user.user_type == 'Sister_Organization_admin':
            final_settlement=final_settlement_models.FinalSettlemnt.objects.filter(sister_organization_id__id =request.user.sister_organization_id)

        elif request.user.user_type == 'Branch':
            final_settlement=final_settlement_models.FinalSettlemnt.objects.filter(branch=request.user.branch).order_by('-id')

        elif request.user.is_superuser == True:
            final_settlement=final_settlement_models.FinalSettlemnt.objects.all().order_by('-id')
            
            
        context = {
            # 'search_form': search_form,
            'final_settlement':final_settlement,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'payroll/final_settlement/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')


def final_settlemant_delete_view(request,pk):
    selected_final_settlemant = get_object_or_404(final_settlement_models.FinalSettlemnt, id = pk)
    selected_final_settlemant.delete()
    messages.success(request, 'Final Settlemant Deleted !!')
    return HttpResponseRedirect(reverse('final-settlement-index'))
from num2words import num2words
def final_settlemant_doc_print_view(request,pk):
    final_settlemant_obj = final_settlement_models.FinalSettlemnt.objects.get(id=pk)
    company_info=branch_models.Branches.objects.get(id=final_settlemant_obj.branch.id)
    employee_obj=employee_models.LefteeSheet.objects.get(employee__id=final_settlemant_obj.employee.id)
    total_amount=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.total_amount))
    el_amount=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.el_amount))
    Termination_benefits=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.Termination_benefits))
    # bangla_total_amount=num_to_word(final_settlemant_obj.total_amount,lang='bn')
    amount = final_settlemant_obj.total_amount
    if amount < 0:
        bangla_total_amount = "ঋণাত্মক " + num2words(abs(amount), lang='bn')
    else:
        bangla_total_amount = num2words(amount, lang='bn')
    bangla_joining_date = convert_date_to_bengali(str(final_settlemant_obj.employee.joining_date))
    bangla_leftee_date = convert_date_to_bengali(str(employee_obj.leftee_date.date()))
    if employee_obj.application_date:
        bangla_application_date = convert_date_to_bengali(str(employee_obj.application_date))
    else:
        bangla_application_date=None
    if final_settlemant_obj.employee.grade:
        bangla_grade=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.employee.grade))
    else:
        bangla_grade=None
    bangla_basic=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.basic_salary))
    bangla_house_rent=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.house_rent))
    bangla_medical=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.medical))
    bangla_convance=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.convance))
    bangla_food=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.food))
    bangla_gross=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.gross))
    try:
        bangla_employee_code=bangla.convert_english_digit_to_bangla_digit(int(final_settlemant_obj.employee.employee_code))
    except:
        bangla_employee_code=final_settlemant_obj.employee.employee_code
    bangla_total_el=bangla.convert_english_digit_to_bangla_digit(round(final_settlemant_obj.total_el,2))
    bangla_late_Termination_planty=bangla.convert_english_digit_to_bangla_digit(final_settlemant_obj.late_Termination_planty)
    bangla_with_late_Termination_planty=bangla.convert_english_digit_to_bangla_digit(final_settlemant_obj.with_late_Termination_planty)
    # bangla_total_amount = number_to_bengali_words(final_settlemant_obj.total_amount)
    context={
        'final_settlemant_obj':final_settlemant_obj,
        'company_info':company_info,
        'employee_obj':employee_obj,
        'bangla_total_amount':bangla_total_amount,
        'bangla_joining_date':bangla_joining_date,
        'bangla_leftee_date':bangla_leftee_date,
        'total_amount':total_amount,
        'el_amount':el_amount,
        'Termination_benefits':Termination_benefits,
        'bangla_grade':bangla_grade,
        'bangla_basic':bangla_basic,
        'bangla_house_rent':bangla_house_rent,
        'bangla_medical':bangla_medical,
        'bangla_convance':bangla_convance,
        'bangla_food':bangla_food,
        'bangla_gross':bangla_gross,
        'bangla_employee_code':bangla_employee_code,
        'bangla_total_el':bangla_total_el,
        'bangla_late_Termination_planty':bangla_late_Termination_planty,
        'bangla_application_date':bangla_application_date,
        'bangla_with_late_Termination_planty':bangla_with_late_Termination_planty

    }
    return render(request,'payroll/final_settlement/doc_print.html', context)
  
  

from datetime import datetime
def convert_date_to_bengali(date_str):
    # Parse the input date string
    date_obj = datetime.strptime(date_str, '%Y-%m-%d')
    
    # Define Bengali month names
    bengali_months = [
        "জানুয়ারী", "ফেব্রুয়ারী", "মার্চ", "এপ্রিল", 
        "মে", "জুন", "জুলাই", "আগস্ট", 
        "সেপ্টেম্বর", "অক্টোবর", "নভেম্বর", "ডিসেম্বর"
    ]
    
    # Convert year and day to Bengali numerals
    bengali_numerals = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
    day = str(date_obj.day).translate(bengali_numerals)
    month = bengali_months[date_obj.month - 1]  # Month is 0-indexed in the list
    year = str(date_obj.year).translate(bengali_numerals)
    
    # Format the final output
    return f"{day} {month}, {year}"