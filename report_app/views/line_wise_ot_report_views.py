from calendar import monthrange
import datetime
from django.shortcuts import render
from attendance_app.models import attendance_log_models,working_shift_setup_models
from hr_app.models import employee_models, designation_models,department_models,working_place_models
from ..forms import attendance_report_forms, global_forms,attendance_summary_report_forms
# from hr_app.views import global_function
from report_app.views import global_function
from mother_organization_app.models import branch_models,sister_organization_models
from django.contrib.auth.decorators import login_required
from permission_app.views import permission_function
from datetime import datetime,timedelta
from datetime import date


@login_required
def line_wise_ot_report_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form=global_forms.DateForm()
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            form=global_forms.DateForm()
        elif request.user.user_type == 'Branch':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            form=global_forms.DateForm()
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchLineWiseForms()
            form=global_forms.DateForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                form=global_forms.DateForm(request.POST)
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                form=global_forms.DateForm(request.POST)
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                form=global_forms.DateForm(request.POST)
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchLineWiseForms(request.POST)
                form=global_forms.DateForm(request.POST)
            if search_form.is_valid() and form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                department = search_form.cleaned_data['department']
                designation = search_form.cleaned_data['designation']
                work_place= search_form.cleaned_data['work_place']
                date = form.cleaned_data['date']
                all_employee_dict = []
                grand_ot=0
                if branch is not None and department is not None and designation is not None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id, designation__id=designation.id)
                    for employee in employees:
                        employee_dict =[]
                        if employee.emplyment_status=='resign' or employee.emplyment_status=='left':
                            try:
                                leftee_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id,month=date.month,year=date.year)
                            except:
                                leftee_employee=None
                            if leftee_employee:
                                employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                employee_dict.append(employee_context['employee'])
                                employee_dict.append(employee_context['report_dict']) 
                                all_employee_dict.append(employee_dict)
                                if employee.over_time=='Eligible':
                                    grand_ot+=employee_context['total_OT']
                        elif employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                employee_dict.append(employee_context['employee'])
                                employee_dict.append(employee_context['report_dict']) 
                                all_employee_dict.append(employee_dict)
                                if employee.over_time=='Eligible':
                                    grand_ot+=employee_context['total_OT']
                        
                elif branch is not None and department is not None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id)
                    for employee in employees:
                        employee_dict =[]
                        if employee.emplyment_status=='resign' or employee.emplyment_status=='left':
                            try:
                                leftee_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id,month=date.month,year=date.year)
                            except:
                                leftee_employee=None
                            if leftee_employee:
                                employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                employee_dict.append(employee_context['employee'])
                                employee_dict.append(employee_context['report_dict']) 
                                all_employee_dict.append(employee_dict)
                                if employee.over_time=='Eligible':
                                    grand_ot+=employee_context['total_OT']
                        elif employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                            employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                            employee_dict.append(employee_context['employee'])
                            employee_dict.append(employee_context['report_dict']) 
                            all_employee_dict.append(employee_dict)
                            if employee.over_time=='Eligible':
                                grand_ot+=employee_context['total_OT']
                    
                elif branch is not None and department is None and designation is None and work_place is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id)
                    for employee in employees:
                        
                        employee_dict =[]
                        if employee.emplyment_status=='resign' or employee.emplyment_status=='left':
                            try:
                                leftee_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id,month=date.month,year=date.year)
                            except:
                                leftee_employee=None
                            if leftee_employee:
                                employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                employee_dict.append(employee_context['employee'])
                                employee_dict.append(employee_context['report_dict']) 
                                all_employee_dict.append(employee_dict)
                                if employee.over_time=='Eligible':
                                    grand_ot+=employee_context['total_OT']
                        elif employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                employee_dict.append(employee_context['employee'])
                                employee_dict.append(employee_context['report_dict']) 
                                all_employee_dict.append(employee_dict)
                                if employee.over_time=='Eligible':
                                    grand_ot+=employee_context['total_OT']
                elif branch is not None and department is None and designation is None and work_place is not None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,working_place__id=work_place.id)
                    for employee in employees:
                        employee_dict =[]
                        if employee.emplyment_status=='resign' or employee.emplyment_status=='left':
                            try:
                                leftee_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id,month=date.month,year=date.year)
                            except:
                                leftee_employee=None
                            if leftee_employee:
                                employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                employee_dict.append(employee_context['employee'])
                                employee_dict.append(employee_context['report_dict']) 
                                all_employee_dict.append(employee_dict)
                                if employee.over_time=='Eligible':
                                    grand_ot+=employee_context['total_OT']
                        elif employee.emplyment_status=='running' or employee.emplyment_status=='provision': 
                                employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                employee_dict.append(employee_context['employee'])
                                employee_dict.append(employee_context['report_dict']) 
                                all_employee_dict.append(employee_dict)
                                if employee.over_time=='Eligible':
                                    grand_ot+=employee_context['total_OT']

                context = {
                    'employee': employee_context['employee'],
                    'all_employee_dict': all_employee_dict,
                    'search_form': search_form,
                    'branch': branch,
                    'grand_ot':grand_ot,
                    'sister_organization':sister_organization,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    'form': form,
                    'work_place':work_place,
                    
                    }
                return render(request, 'report_app/line_wise_ot/index.html', context)

        context = {
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            'form': form,
        }
        return render(request, 'report_app/line_wise_ot/index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})              
                    


@login_required
def line_wise_ot_summary_report_index(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminSearchLineWiseForms()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form=global_forms.DateForm()
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminSearchLineWiseForms()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            form=global_forms.DateForm()
        elif request.user.user_type == 'Branch':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminSearchLineWiseForms()
            search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
            form=global_forms.DateForm()
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserSearchOTSummaryLineWiseForms()
            form=global_forms.DateForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminSearchLineWiseForms(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                form=global_forms.DateForm(request.POST)
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminSearchLineWiseForms(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                form=global_forms.DateForm(request.POST)
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminSearchLineWiseForms(request.POST)
                search_form.fields['work_place'].queryset = working_place_models.WorkingPlace.objects.filter(mother_organization__id=request.user.mother_organization.id,sister_organization__id=request.user.sister_organization.id,branch__id=request.user.branch.id)
                form=global_forms.DateForm(request.POST)
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserSearchOTSummaryLineWiseForms(request.POST)
                form=global_forms.DateForm(request.POST)
            if search_form.is_valid() and form.is_valid():
                if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                    sister_organization = search_form.cleaned_data['sister_organization']
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Sister_Organization_admin':
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                    branch = search_form.cleaned_data['branch']
                elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                    branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                    sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
                work_place= search_form.cleaned_data['work_place']
                date = form.cleaned_data['date']
                all_employee_dict = []
                grand_ot=0
                if branch is not None and work_place is None:
                    working_place=working_place_models.WorkingPlace.objects.filter(branch__id=branch.id)
                    for work in working_place:
                        employee_dict =[]
                        employee_dict.append(work.working_place)
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id,working_place__id=work.id)
                        g_ot=0
                        for employee in employees:
                            if employee.emplyment_status=='resign' or employee.emplyment_status=='left':
                                try:
                                    leftee_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id,month=date.month,year=date.year)
                                except:
                                    leftee_employee=None
                                if leftee_employee:
                                    employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                    if employee.over_time=='Eligible':
                                        g_ot+=employee_context['total_OT']
                                        grand_ot+=employee_context['total_OT']
                            elif employee.emplyment_status=='running' or employee.emplyment_status=='provision':
                                employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                if employee.over_time=='Eligible':
                                    g_ot+=employee_context['total_OT']
                                    grand_ot+=employee_context['total_OT']
                        employee_dict.append(g_ot)
                        all_employee_dict.append(employee_dict)
                elif branch is not None and work_place is not None:
                    working_place=working_place_models.WorkingPlace.objects.filter(id=work_place.id)
                    
                    for work in working_place:
                        employee_dict =[]
                        employee_dict.append(work.working_place)
                        employees = employee_models.Employees.objects.filter(branch__id=branch.id,working_place__id=work.id)
                        g_ot=0
                        for employee in employees:
                            if employee.emplyment_status=='resign' or employee.emplyment_status=='left':
                                try:
                                    leftee_employee=employee_models.LefteeSheet.objects.get(employee__id=employee.id,month=date.month,year=date.year)
                                except:
                                    leftee_employee=None
                                if leftee_employee:
                                    employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                    if employee.over_time=='Eligible':
                                        g_ot+=employee_context['total_OT']
                                        grand_ot+=employee_context['total_OT']
                            elif employee.emplyment_status=='running' or employee.emplyment_status=='provision':
                                employee_context = global_function.line_wise_ot_attendance_parameters(employee,date)
                                if employee.over_time=='Eligible':
                                    g_ot+=employee_context['total_OT']
                                    grand_ot+=employee_context['total_OT']
                        employee_dict.append(g_ot)
                        all_employee_dict.append(employee_dict)

                context = {
                    'employee': employee_context['employee'],
                    'all_employee_dict': all_employee_dict,
                    'search_form': search_form,
                    'branch': branch,
                    'grand_ot':grand_ot,
                    'sister_organization':sister_organization,
                    'notification':notification,
                    'user_permission_list': user_permission_list,
                    'form': form,
                    'work_place':work_place,
                    'date':date,
                    
                    }
                return render(request, 'report_app/line_wise_ot/summary/index.html', context)

        context = {
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
            'form': form,
        }
        return render(request, 'report_app/line_wise_ot/summary/index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})              
                    
