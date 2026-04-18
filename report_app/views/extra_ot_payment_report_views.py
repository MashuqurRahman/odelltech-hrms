import datetime
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..forms import global_forms
from payroll_app.models import payroll_models,increment_models,advance_salary_models,personal_loan_models,el_payment_models
from mother_organization_app.models import branch_models, sister_organization_models
from hr_app.models import employee_models, movement_models, department_models,working_place_models
from . import global_function
from permission_app.views import permission_function
import math

@login_required
def extra_payment_report_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                #work_place_form = global_forms.SlarayWorkSpaceSeacrhForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if year_month_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                workplace = search_form.cleaned_data['work_place']
                # print('workplace',workplace)
                if branch is not None and department is not None and designation is not None and workplace is None:
                    
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month).order_by('-id').exclude(employee_type='left')
             
                    total_ot_hour=0
                    total_ot_amount=0
                    total_night_amount=0
                    total_tifin_amount=0
                    total_amount=0

                    salary_sheet_list = []
                    for salary_sheet in salary_sheets:
                        
                        payable_taka = salary_sheet.extra_night_bill+salary_sheet.extra_tiffin_bill+salary_sheet.extra_over_time_payable_taka
                        if payable_taka !=0:

                            if salary_sheet.extra_over_time_payable_taka != 0:

                                total_ot_hour+=salary_sheet.extra_over_time_hours
                            total_ot_amount+=salary_sheet.extra_over_time_payable_taka
                            total_night_amount+=salary_sheet.extra_night_bill
                            total_tifin_amount+=salary_sheet.extra_tiffin_bill
                            total_amount+=math.floor((payable_taka ))
                            salary_sheets = {

                                'salary_sheet':salary_sheet,
                                'total_salary':  math.floor((payable_taka ))
                            }
                            
                            salary_sheet_list.append(salary_sheets)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_ot_hour':total_ot_hour,
                        'total_ot_amount':total_ot_amount,
                        'total_night_amount':total_night_amount,
                        'total_tifin_amount':total_tifin_amount,
                        'total_amount':total_amount,

                    }
                    return render(request,'report_app/payroll_report/extra_ot_payment/index.html', context)
                
                elif branch is not None and department is not None and designation == None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month).order_by('-id').exclude(employee_type='left')
   
                    total_ot_hour=0
                    total_ot_amount=0
                    total_night_amount=0
                    total_tifin_amount=0
                    total_amount=0

                    salary_sheet_list = []
                    for salary_sheet in salary_sheets:
                        payable_taka = salary_sheet.extra_night_bill+salary_sheet.extra_tiffin_bill+salary_sheet.extra_over_time_payable_taka

                        if payable_taka !=0:
                            if salary_sheet.extra_over_time_payable_taka != 0:
                                total_ot_hour+=salary_sheet.extra_over_time_hours
                            total_ot_amount+=salary_sheet.extra_over_time_payable_taka
                            total_night_amount+=salary_sheet.extra_night_bill
                            total_tifin_amount+=salary_sheet.extra_tiffin_bill
                            total_amount+=math.floor((payable_taka ))
                            salary_sheets = {

                                'salary_sheet':salary_sheet,
                                'total_salary':  math.floor((payable_taka ))
                            }
                            
                            salary_sheet_list.append(salary_sheets)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_ot_hour':total_ot_hour,
                        'total_ot_amount':total_ot_amount,
                        'total_night_amount':total_night_amount,
                        'total_tifin_amount':total_tifin_amount,
                        'total_amount':total_amount,

                    }
                    return render(request,'report_app/payroll_report/extra_ot_payment/index.html', context)
                
                elif branch is not None and department is None and designation is None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month).order_by('-id').exclude(employee_type='left')
                   
                    total_ot_hour=0
                    total_ot_amount=0
                    total_night_amount=0
                    total_tifin_amount=0
                    total_amount=0

                    salary_sheet_list = []
                    for salary_sheet in salary_sheets:
                        
                        payable_taka = salary_sheet.extra_night_bill+salary_sheet.extra_tiffin_bill+salary_sheet.extra_over_time_payable_taka
                        if payable_taka !=0:

                            if salary_sheet.extra_over_time_payable_taka != 0:

                                total_ot_hour+=salary_sheet.extra_over_time_hours
                            total_ot_amount+=salary_sheet.extra_over_time_payable_taka
                            total_night_amount+=salary_sheet.extra_night_bill
                            total_tifin_amount+=salary_sheet.extra_tiffin_bill
                            total_amount+=math.floor((payable_taka ))
                            salary_sheets = {

                                'salary_sheet':salary_sheet,
                                'total_salary':  math.floor((payable_taka ))
                            }
                            
                            salary_sheet_list.append(salary_sheets)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_ot_hour':total_ot_hour,
                        'total_ot_amount':total_ot_amount,
                        'total_night_amount':total_night_amount,
                        'total_tifin_amount':total_tifin_amount,
                        'total_amount':total_amount,

                    }
                    return render(request,'report_app/payroll_report/extra_ot_payment/index.html', context)
                elif branch is not None and department is None and designation is None and workplace is not None:
                    workplace= working_place_models.WorkingPlace.objects.get(id=workplace.id)
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month,employee__working_place__id=workplace.id).order_by('department','employee__employee_code').exclude(employee_type='left')
                   
                    total_ot_hour=0
                    total_ot_amount=0
                    total_night_amount=0
                    total_tifin_amount=0
                    total_amount=0

                    salary_sheet_list = []
                    for salary_sheet in salary_sheets:
                        
                        payable_taka = salary_sheet.extra_night_bill+salary_sheet.extra_tiffin_bill+salary_sheet.extra_over_time_payable_taka
                        if payable_taka !=0:

                            if salary_sheet.extra_over_time_payable_taka != 0:

                                total_ot_hour+=salary_sheet.extra_over_time_hours
                            total_ot_amount+=salary_sheet.extra_over_time_payable_taka
                            total_night_amount+=salary_sheet.extra_night_bill
                            total_tifin_amount+=salary_sheet.extra_tiffin_bill
                            total_amount+=math.floor((payable_taka ))
                            salary_sheets = {

                                'salary_sheet':salary_sheet,
                                'total_salary':  math.floor((payable_taka ))
                            }
                            
                            salary_sheet_list.append(salary_sheets)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_ot_hour':total_ot_hour,
                        'total_ot_amount':total_ot_amount,
                        'total_night_amount':total_night_amount,
                        'total_tifin_amount':total_tifin_amount,
                        'total_amount':total_amount,

                    }
                    return render(request,'report_app/payroll_report/extra_ot_payment/index.html', context)
            
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'report_app/payroll_report/extra_ot_payment/index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 







@login_required
def extra_payment_report_bank_sheet_views(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'salary_sheet_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            year_month_wise_form = global_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                #work_place_form = global_forms.SlarayWorkSpaceSeacrhForms(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                year_month_wise_form = global_forms.YearMonthWiseForm(request.POST)
                
            if year_month_wise_form.is_valid() and search_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                year = year_month_wise_form.cleaned_data['year']
                month = year_month_wise_form.cleaned_data['month']
                workplace = search_form.cleaned_data['work_place']
                
                if branch is not None and department is not None and designation is not None and workplace is None:
                    
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, year=year, month=month).order_by('-id').exclude(employee_type='left')
             
                    total_ot_hour=0
                    total_ot_amount=0
                    total_night_amount=0
                    total_tifin_amount=0
                    total_amount=0

                    salary_sheet_list = []
                    for salary_sheet in salary_sheets:
                        
                        payable_taka = salary_sheet.extra_night_bill+salary_sheet.extra_tiffin_bill+salary_sheet.extra_over_time_payable_taka
                        total_ot_hour+=salary_sheet.extra_over_time_hours
                        total_ot_amount+=salary_sheet.extra_over_time_payable_taka
                        total_night_amount+=salary_sheet.extra_night_bill
                        total_tifin_amount+=salary_sheet.extra_tiffin_bill
                        total_amount+=math.floor((payable_taka ))
                        if  payable_taka !=0:
                            salary_sheets = {

                                'salary_sheet':salary_sheet,
                                'total_salary':  math.floor((payable_taka ))
                            }
                            
                            salary_sheet_list.append(salary_sheets)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_ot_hour':total_ot_hour,
                        'total_ot_amount':total_ot_amount,
                        'total_night_amount':total_night_amount,
                        'total_tifin_amount':total_tifin_amount,
                        'total_amount':total_amount,

                    }
                    return render(request,'report_app/payroll_report/extra_ot_payment/bank_index.html', context)
                
                elif branch is not None and department is not None and designation == None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, department__id=department.id, year=year, month=month).order_by('-id').exclude(employee_type='left')
   
                    total_ot_hour=0
                    total_ot_amount=0
                    total_night_amount=0
                    total_tifin_amount=0
                    total_amount=0

                    salary_sheet_list = []
                    for salary_sheet in salary_sheets:
                        
                        payable_taka = salary_sheet.extra_night_bill+salary_sheet.extra_tiffin_bill+salary_sheet.extra_over_time_payable_taka
                        total_ot_hour+=salary_sheet.extra_over_time_hours
                        total_ot_amount+=salary_sheet.extra_over_time_payable_taka
                        total_night_amount+=salary_sheet.extra_night_bill
                        total_tifin_amount+=salary_sheet.extra_tiffin_bill
                        total_amount+=math.floor((payable_taka ))
                        if  payable_taka !=0:
                            salary_sheets = {

                                'salary_sheet':salary_sheet,
                                'total_salary':  math.floor((payable_taka ))
                            }
                            
                            salary_sheet_list.append(salary_sheets)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_ot_hour':total_ot_hour,
                        'total_ot_amount':total_ot_amount,
                        'total_night_amount':total_night_amount,
                        'total_tifin_amount':total_tifin_amount,
                        'total_amount':total_amount,

                    }
                    return render(request,'report_app/payroll_report/extra_ot_payment/bank_index.html', context)
                
                elif branch is not None and department is None and designation is None and workplace is None:
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month).order_by('-id').exclude(employee_type='left')
                   
                    total_ot_hour=0
                    total_ot_amount=0
                    total_night_amount=0
                    total_tifin_amount=0
                    total_amount=0

                    salary_sheet_list = []
                    for salary_sheet in salary_sheets:
                        
                        payable_taka = salary_sheet.extra_night_bill+salary_sheet.extra_tiffin_bill+salary_sheet.extra_over_time_payable_taka
                        total_ot_hour+=salary_sheet.extra_over_time_hours
                        total_ot_amount+=salary_sheet.extra_over_time_payable_taka
                        total_night_amount+=salary_sheet.extra_night_bill
                        total_tifin_amount+=salary_sheet.extra_tiffin_bill
                        total_amount+=math.floor((payable_taka ))
                        if  payable_taka !=0:
                            salary_sheets = {

                                'salary_sheet':salary_sheet,
                                'total_salary':  math.floor((payable_taka ))
                            }
                            
                            salary_sheet_list.append(salary_sheets)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_ot_hour':total_ot_hour,
                        'total_ot_amount':total_ot_amount,
                        'total_night_amount':total_night_amount,
                        'total_tifin_amount':total_tifin_amount,
                        'total_amount':total_amount,

                    }
                    return render(request,'report_app/payroll_report/extra_ot_payment/bank_index.html', context)
                elif branch is not None and department is None and designation is None and workplace is not None:
                    # workplace= working_place_models.WorkingPlace.objects.get(id=workplace.id)
                    print('workplace',workplace)
                    salary_sheets = payroll_models.SalarySheets.objects.filter(branch__id=branch.id, year=year, month=month,employee__working_place__id=workplace.id).order_by('department','employee__employee_code').exclude(employee_type='left')
                    print('workplace',branch.id)
                    total_ot_hour=0
                    total_ot_amount=0
                    total_night_amount=0
                    total_tifin_amount=0
                    total_amount=0

                    salary_sheet_list = []
                    for salary_sheet in salary_sheets:
                        
                        payable_taka = salary_sheet.extra_night_bill+salary_sheet.extra_tiffin_bill+salary_sheet.extra_over_time_payable_taka
                        total_ot_hour+=salary_sheet.extra_over_time_hours
                        total_ot_amount+=salary_sheet.extra_over_time_payable_taka
                        total_night_amount+=salary_sheet.extra_night_bill
                        total_tifin_amount+=salary_sheet.extra_tiffin_bill
                        total_amount+=math.floor((payable_taka ))
                        salary_sheets = {
                            'salary_sheet':salary_sheet,
                            'total_salary':  math.floor((payable_taka))
                        }
                        
                        salary_sheet_list.append(salary_sheets)
                    context = {
                        'search_form': search_form,
                        'salary_sheets': salary_sheet_list,
                        'year_month_wise_form': year_month_wise_form,
                        'branch': branch,
                        'sister_organization': sister_organization,
                        'department': department,
                        'designation': designation,
                        'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        'total_ot_hour':total_ot_hour,
                        'total_ot_amount':total_ot_amount,
                        'total_night_amount':total_night_amount,
                        'total_tifin_amount':total_tifin_amount,
                        'total_amount':total_amount,

                    }
                    return render(request,'report_app/payroll_report/extra_ot_payment/bank_index.html', context)
            
        context = {
            'search_form': search_form,
            'year_month_wise_form': year_month_wise_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request,'report_app/payroll_report/extra_ot_payment/bank_index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list}) 
