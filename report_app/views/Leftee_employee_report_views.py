from django.shortcuts import render
from ..forms import global_forms,intime_outtime_missing_report_forms,leftee_sheet_employee_report_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models
from hr_app.models import employee_models, department_models
from mother_organization_app.models import branch_models, sister_organization_models
from . import leftee_employee_global_function
from attendance_app.models import attendance_log_models
from django.contrib import messages
from django.shortcuts import render,redirect, get_object_or_404
from permission_app.views import permission_function
import datetime
import bangla
from datetime import date
@login_required
def leftee_employee_report_index(request):
   
    user_permission_list = permission_function.has_permissions(request)
    if 'intime_outime_Report' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/index.html', context)    
                    if department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/index.html', context)   
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/index.html', context)    
                    if department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/index.html', context)    
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/index.html', context) 
                    if department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/index.html', context)   
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,leftee_date__month=month,leftee_date__year=year,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/index.html', context)
                    if department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,leftee_date__month=month,leftee_date__year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/index.html', context)        
        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms()
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'report_app/leftee_employee_report/index.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')




@login_required
def leftee_sheet_employee_list_view(request):
    
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leftee_sheet_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.user_type == 'Mother_Organization_admin':
            leftee_sheet_form = leftee_sheet_employee_report_forms.MotherAdminLefteeSheetCreateForm()
            leftee_sheet_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_month_wise_form = leftee_sheet_employee_report_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Sister_Organization_admin':
            leftee_sheet_form = leftee_sheet_employee_report_forms.SisterAdminLefteeSheetCreateForm()
            leftee_sheet_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_month_wise_form = leftee_sheet_employee_report_forms.YearMonthWiseForm()
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            
            leftee_sheet_form = leftee_sheet_employee_report_forms.BranchAdminLefteeSheetCreateForm()
            leftee_sheet_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_month_wise_form = leftee_sheet_employee_report_forms.YearMonthWiseForm()
            
        elif request.user.is_superuser == True:
            leftee_sheet_form = leftee_sheet_employee_report_forms.SuperUserLefteeSheetCreateForm()
            year_month_wise_form = leftee_sheet_employee_report_forms.YearMonthWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                leftee_sheet_form = leftee_sheet_employee_report_forms.MotherAdminLefteeSheetCreateForm(request.POST)
                leftee_sheet_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                year_month_wise_form = leftee_sheet_employee_report_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                leftee_sheet_form = leftee_sheet_employee_report_forms.SisterAdminLefteeSheetCreateForm(request.POST)
                leftee_sheet_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                year_month_wise_form = leftee_sheet_employee_report_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                leftee_sheet_form = leftee_sheet_employee_report_forms.BranchAdminLefteeSheetCreateForm(request.POST)
                leftee_sheet_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                year_month_wise_form = leftee_sheet_employee_report_forms.YearMonthWiseForm(request.POST)
                
            elif request.user.is_superuser == True:
                leftee_sheet_form = leftee_sheet_employee_report_forms.SuperUserLefteeSheetCreateForm(request.POST)
                year_month_wise_form = leftee_sheet_employee_report_forms.YearMonthWiseForm(request.POST)
                
            if year_month_wise_form.is_valid() and leftee_sheet_form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = leftee_sheet_form.cleaned_data['sister_organization']
                    branch = leftee_sheet_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = leftee_sheet_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                department = leftee_sheet_form.cleaned_data['department']
                designation = leftee_sheet_form.cleaned_data['designation']
                employee = leftee_sheet_form.cleaned_data['employee']
                process = leftee_sheet_form.cleaned_data['process']
                number_of_days =leftee_sheet_form.cleaned_data['number_of_days']
                month = year_month_wise_form.cleaned_data['month']
                year = year_month_wise_form.cleaned_data['year']

                leftee_date = request.POST.getlist('left_date')
                print('leftee_date',leftee_date)
                print(len(leftee_date))
                employee_ids = request.POST.getlist('leftee_sheet')
                print('employee_ids',employee_ids)
                # leftee_employee =[{'employee_ids': employee_ids[i],'leftee_date': leftee_date[i]} for i in range(len(employee_ids))]
                leftee_employee=[]
                for i in range(len(employee_ids)):
                    # print('employee_ids',employee_ids[i])
                    # print('leftee_date',leftee_date[i])
                    if leftee_date[i]:
                        print('leftee_datevfdvfdvfdvf',leftee_date[i])
                        temp={'employee_ids': employee_ids[i],'leftee_date': leftee_date[i]}
                        leftee_employee.append(temp)
                        #print('leftee_date',leftee_date[i])
                    #     tem={'employee_ids': employee_ids[i],'leftee_date': leftee_date[i]}
                    # else:
                    #     print('leftee_date',leftee_date[i])
                    #     temp={'employee_ids': employee_ids[i],'leftee_date': leftee_date[i]}
                    #     leftee_employee.append(temp)
                        
                print('leftee_employee',leftee_employee)
                if process == 'discrete':
                    if branch is not None and department is not None and designation is not None and employee is not None:
                        company_info=branch_models.Branches.objects.get(sister_organization__id=sister_organization.id,id=branch.id)
                        if leftee_employee:
                            for employee in leftee_employee:
                                
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )

                                except:
                                    pass
                                context = {
                                    'employee': get_employee,
                                    'company_info':company_info,
                                    'leftee_sheet_form': leftee_sheet_form,
                                    'year_month_wise_form': year_month_wise_form,
                                    'user_permission_list': user_permission_list,
                                    }
                                return render(request,'report_app/leftee_employee_report_list/create.html', context)
                        leftee_branch_id=branch.id
                        total_attendance = leftee_employee_global_function.leftee_report_total_present(year,month,employee)
                        print('total_attendance',total_attendance)
                        if total_attendance is None:
                            total_attendance=0
                        total_working_days = leftee_employee_global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                        if total_attendance <= number_of_days:
                            context = {
                                'employee': employee,
                                'company_info':company_info,
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'total_working_days': total_working_days,
                                'total_attendance': total_attendance,
                                'user_permission_list': user_permission_list
                                }
                            return render(request,'report_app/leftee_employee_report_list/create.html', context)
                        
                    if branch is not None and department is not None and designation is not None and employee is None:
                        company_info=branch_models.Branches.objects.get(sister_organization__id=sister_organization.id,id=branch.id)
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                        employee_list = []
                        leftee_branch_id=branch.id
                        for employee in employees:
                            total_attendance = leftee_employee_global_function.leftee_report_total_present(year,month,employee)
                            print('total_attendance',total_attendance)
                            if total_attendance is None:
                                total_attendance=0
                            total_working_days = leftee_employee_global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            if total_attendance <= number_of_days:
                                employee_list.append({'employee':employee, 'attendance':total_attendance, 'working_days':total_working_days})
                                
                        if leftee_employee:
                            for employee in leftee_employee:
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )
                                
                                except:
                                    pass
                            context = {
                                'employee_list': employee_list,
                                'company_info':company_info,
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                            
                                
                        context = {
                            'employee_list': employee_list,
                            'company_info':company_info,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                        
                    if branch is not None and department is not None and designation is None and employee is None:
                        company_info=branch_models.Branches.objects.get(sister_organization__id=sister_organization.id,id=branch.id)
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                        employee_list = []
                        leftee_branch_id=branch.id
                        for employee in employees:
                            total_attendance = leftee_employee_global_function.leftee_report_total_present(year,month,employee)
                            print('total_attendance',total_attendance)
                            if total_attendance is None:
                                total_attendance=0
                            total_working_days = leftee_employee_global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            if total_attendance <= number_of_days:
                                employee_list.append({'employee':employee, 'attendance':total_attendance, 'working_days':total_working_days})
                                
                        if leftee_employee:
                            for employee in leftee_employee:
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )
                                except:
                                    pass
                            context = {
                                'employee_list': employee_list,
                                'company_info':company_info,
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                                
                        context = {
                            'employee_list': employee_list,
                            'company_info':company_info,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                
                    
                    
                    if branch is not None and department is None and designation is None and employee is None:
                        company_info=branch_models.Branches.objects.get(sister_organization__id=sister_organization.id,id=branch.id)
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                        employee_list = []
                        leftee_branch_id=branch.id
                        for employee in employees:
                            total_attendance = leftee_employee_global_function.leftee_report_total_present(year,month,employee)
                            print('total_attendance',total_attendance)
                            if total_attendance is None:
                                total_attendance=0
                            total_working_days = leftee_employee_global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            if total_attendance <= number_of_days:
                                employee_list.append({'employee':employee, 'attendance':total_attendance, 'working_days':total_working_days})
                                
                        if leftee_employee:
                            for employee in leftee_employee:
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )
                                except:
                                    pass
                            context = {
                                'employee_list': employee_list,
                                'company_info':company_info,
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                                
                        context = {
                            'employee_list': employee_list,
                            'company_info':company_info,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                    
                    
                if process == 'continuous':
                    if branch is not None and department is not None and designation is not None and employee is not None:
                        leftee_branch_id = branch.id
                        company_info=branch_models.Branches.objects.get(sister_organization__id=sister_organization.id,id=branch.id)
                        employee = employee_models.Employees.objects.get(id=employee.id)
                        
                        continue_absent_list = []
                        continue_employee = leftee_employee_global_function.continue_present(year,month,employee,number_of_days)

                        total_working_days = leftee_employee_global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                        total_attendance = leftee_employee_global_function.leftee_report_total_present(year,month,employee)
                        if total_attendance is None:
                            total_attendance=0
                        if leftee_employee:
                            for employee in leftee_employee:
                                
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )

                                except:
                                    pass
                                context = {
                                    'leftee_sheet_form': leftee_sheet_form,
                                    'year_month_wise_form': year_month_wise_form,
                                    'user_permission_list': user_permission_list,
                                    }
                                return render(request,'report_app/leftee_employee_report_list/create.html', context)
                        
                        
                        context = {
                            'employee': continue_employee,
                            'company_info':company_info,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'total_working_days': total_working_days,
                            'total_attendance': total_attendance,
                            'user_permission_list': user_permission_list,
                            }
                        return render(request,'report_app/leftee_employee_report_list/create.html', context)

                    
                    if branch is not None and department is not None and designation is not None and employee is None:
                        leftee_branch_id = branch.id
                        company_info=branch_models.Branches.objects.get(sister_organization__id=sister_organization.id,id=branch.id)
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id, emplyment_status = 'running')
                        employee_list = []
                        for employee in employees:
                            continue_employee = leftee_employee_global_function.continue_present(year,month,employee,number_of_days)
                            if continue_employee is None:
                                continue
                            total_working_days = leftee_employee_global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            total_attendance = leftee_employee_global_function.leftee_report_total_present(year,month,employee)
                            if total_attendance is None:
                                total_attendance=0
                            employee_list.append({'employee':continue_employee, 'attendance':total_attendance, 'working_days':total_working_days})
                           
                        if leftee_employee:
                            for employee in leftee_employee:
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )
                                except:
                                    pass
                            context = {
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                        
                        
                        context = {
                            'employee_list': employee_list,
                            'company_info':company_info,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                        }
                        return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)


                    if branch is not None and department is not None and designation is None and employee is None:
                        leftee_branch_id=branch.id
                        company_info=branch_models.Branches.objects.get(sister_organization__id=sister_organization.id,id=branch.id)
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, emplyment_status = 'running')
                        employee_list = []
                        for employee in employees:
                            continue_employee = leftee_employee_global_function.continue_present(year,month,employee,number_of_days)
                            if continue_employee is None:
                                continue
                            total_working_days = leftee_employee_global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            total_attendance = leftee_employee_global_function.leftee_report_total_present(year,month,employee)
                            if total_attendance is None:
                                total_attendance=0
                            employee_list.append({'employee':continue_employee, 'attendance':total_attendance, 'working_days':total_working_days})
                        print('employee_list', employee_list)    
                        if leftee_employee:
                            for employee in leftee_employee:
                                try:
                                    leftee_date = employee['leftee_date']
                                    employee_id = int(employee['employee_ids'])
                                    
                                    get_employee = employee_models.Employees.objects.get(id=employee_id)
                                
                                    employee_models.LefteeSheet.objects.create(
                                        employee = get_employee,
                                        department = get_employee.department,
                                        designation = get_employee.designation,
                                        mother_organization = get_employee.mother_organization,
                                        sister_organization = get_employee.sister_organization,
                                        branch = get_employee.branch,
                                        year = year, 
                                        month=month, 
                                        process = process,
                                        number_of_days = number_of_days,
                                        leftee_date = leftee_date
                                    )
                                except:
                                    pass
                            context = {
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                        
                        
                        context = {
                            'employee_list': employee_list,
                            'company_info':company_info,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                        }
                        return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                    

                    
                    if branch is not None and department is None and designation is None and employee is None:
                        leftee_branch_id = branch.id
                        company_info=branch_models.Branches.objects.get(sister_organization__id=sister_organization.id,id=branch.id)
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id, emplyment_status = 'running')
                        employee_list = []
                        number=0
                        leftee_branch_id=branch.id
                        for employee in employees:
                            number+=1
                            continue_employee = leftee_employee_global_function.continue_present(year,month,employee,number_of_days)
                            if continue_employee is None:
                                continue
                            total_working_days = leftee_employee_global_function.leftee_report_total_working_days(year, month,leftee_branch_id)
                            total_attendance = leftee_employee_global_function.leftee_report_total_present(year,month,employee)
                            # print('total_attendance',total_attendance)
                            if total_attendance is None:
                                total_attendance=0
                            employee_list.append({'employee':continue_employee, 'attendance':total_attendance, 'working_days':total_working_days})
                        # print('odelltech',employee_list)    
                        # print('number',number)
                        if leftee_employee:
                            for employee in leftee_employee:
                                # print('employee',employee)
                                leftee_date = employee['leftee_date']
                                # print('leftee_date',leftee_date)
                                employee_id = int(employee['employee_ids'])
                                
                                get_employee = employee_models.Employees.objects.get(id=employee_id)
                            
                                employee_models.LefteeSheet.objects.create(
                                    employee = get_employee,
                                    department = get_employee.department,
                                    designation = get_employee.designation,
                                    mother_organization = get_employee.mother_organization,
                                    sister_organization = get_employee.sister_organization,
                                    branch = get_employee.branch,
                                    year = year, 
                                    month=month, 
                                    process = process,
                                    number_of_days = number_of_days,
                                    leftee_date = leftee_date
                                )

                            context = {
                                'leftee_sheet_form': leftee_sheet_form,
                                'year_month_wise_form': year_month_wise_form,
                                'user_permission_list': user_permission_list,
                                }
                            return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                        
                        
                        context = {
                            'employee_list': employee_list,
                            'company_info':company_info,
                            'leftee_sheet_form': leftee_sheet_form,
                            'year_month_wise_form': year_month_wise_form,
                            'user_permission_list': user_permission_list,
                        }
                        return render(request,'report_app/leftee_employee_report_list/multiple_leftee_sheet.html', context)
                    
        context={
            'leftee_sheet_form': leftee_sheet_form,
            'year_month_wise_form': year_month_wise_form,
            'user_permission_list': user_permission_list,
        }
        return render(request,'report_app/leftee_employee_report_list/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def leftee_employee_letter_index(request):
   
    user_permission_list = permission_function.has_permissions(request)
    if 'intime_outime_Report' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/leftee_letter.html', context)    
                    if department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/leftee_letter.html', context)   
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/leftee_letter.html', context)    
                    if department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/leftee_letter.html', context)    
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/leftee_letter.html', context) 
                    if department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,month=month,year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/leftee_letter.html', context)   
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms(request.POST)
                date_form=global_forms.YearMonthWiseForm(request.POST)

                if form.is_valid() and date_form.is_valid():
                    mother_organization_id = request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = request.user.branch
                    month=date_form.cleaned_data['month']
                    year=date_form.cleaned_data['year']
                    department_id=form.cleaned_data['department']
                    designation_id=form.cleaned_data['designation']
                    if department_id == None and designation_id == None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,leftee_date__month=month,leftee_date__year=year,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/leftee_letter.html', context)
                    if department_id != None and designation_id != None:
                        employee_list=employee_models.LefteeSheet.objects.filter(branch__id=branch_id.id,leftee_date__month=month,leftee_date__year=year,department__id=department_id.id,designation__id=designation_id.id,employee_type='left')
                        company_info=branch_models.Branches.objects.get(mother_organization__id=mother_organization_id.id,sister_organization__id=sister_organization_id.id,id=branch_id.id)
                        context = {'form': form,'date_form':date_form,'employee_list':employee_list,'company_info':company_info,'month': datetime.date(1900, int(month), 1).strftime('%B'),
                        'year': year,}
                        return render(request, 'report_app/leftee_employee_report/leftee_letter.html', context)        
        else:
            if request.user.is_superuser==True:
                form = global_forms.SuperUserSearchForms()
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Mother_Organization_admin':
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=request.user.mother_organization.id)
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type=='Sister_Organization_admin':
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id)
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
            elif request.user.user_type == 'Branch':
                form = global_forms.BranchAdminSearchForms()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                date_form=global_forms.YearMonthWiseForm()
                context = {'form': form,'date_form':date_form}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'date_form':date_form,'user_permission_list':user_permission_list}
        elif request.user.user_type =='Sister_Organization_admin' or request.user.user_type=='Mother_Organization_admin' or request.user.is_superuser==True :
            context = {'form': form,'date_form':date_form}
        return render(request, 'report_app/leftee_employee_report/leftee_letter.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html')





@login_required
def leftee_employee_1st_letter(request,id):
    employee_list=employee_models.LefteeSheet.objects.get(id=id)
    year=employee_list.leftee_date.year
    bangla_year=bangla.convert_english_digit_to_bangla_digit(int(year))
    today = date.today()
    print(today)
    context={'employee_list':employee_list,'bangla_year':bangla_year,'today':today,}
    return render(request, 'report_app/leftee_employee_report/1st_leftee_letter.html',context)

def leftee_employee_2nd_letter(request,id):
    employee_list=employee_models.LefteeSheet.objects.get(id=id)
    year=employee_list.leftee_date.year
    bangla_year=bangla.convert_english_digit_to_bangla_digit(int(year))
    today = date.today()
    print(today)
    context={'employee_list':employee_list,'bangla_year':bangla_year,'today':today,}
    return render(request, 'report_app/leftee_employee_report/2nd_leftee_letter.html',context)


def leftee_employee_3rd_letter(request,id):
    employee_list=employee_models.LefteeSheet.objects.get(id=id)
    year=employee_list.leftee_date.year
    bangla_year=bangla.convert_english_digit_to_bangla_digit(int(year))
    today = date.today()
    print(today)
    context={'employee_list':employee_list,'bangla_year':bangla_year,'today':today,}
    return render(request, 'report_app/leftee_employee_report/3rd_leftee_letter.html',context)