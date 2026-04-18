from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..forms import workgin_setup_forms,global_forms
from ..models import working_shift_setup_models
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from attendance_app .models import working_shift_setup_models,attendance_log_models
from hr_app.models import employee_models,department_models
from permission_app.views import permission_function
from django.http import HttpResponse
from payroll_app.models import payroll_models
@login_required
def working_shift_create_view(request):
    

    user_permission_list = permission_function.has_permissions(request)
    if 'working_shift_setup_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            form = workgin_setup_forms.BranchAdminCreaetShiftForms()
            if request.method == 'POST':
                # if working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=request.user.branch_id):
                #     messages.error(request, 'Success: Working Shift Already Exists!!')
                #     return redirect('working-shift-setup-index')
                
                form = workgin_setup_forms.BranchAdminCreaetShiftForms(request.POST)
               
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Working Shift Create!!')
                    return redirect('working-shift-setup-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'attendance_app/working_shift_setup/create/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            form = workgin_setup_forms.SisterAdminCreaetShiftForms()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = workgin_setup_forms.SisterAdminCreaetShiftForms(request.POST)
                if form.is_valid():
                    branch_name = form.cleaned_data['branch']
              
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Working Shift Create!!')
                    return redirect('working-shift-setup-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'attendance_app/working_shift_setup/create/create.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            form = workgin_setup_forms.MotherAdminCreateShiftForms()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = workgin_setup_forms.MotherAdminCreateShiftForms(request.POST)
                if form.is_valid():
                    branch_name = form.cleaned_data['branch']
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: This Branch Has Working Shift Already Exists!!')
                    return redirect('working-shift-setup-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'attendance_app/working_shift_setup/create/create.html', context)

        if request.user.is_superuser == True:
            form = workgin_setup_forms.SuperUserCreateShiftForm()
            if request.method == 'POST':
                form = workgin_setup_forms.SuperUserCreateShiftForm(request.POST)
                print("This view is calling")
                print(form.errors)
                if form.is_valid():
                    # branch_name = form.cleaned_data['branch']
                    # if working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_name.id):
                    #     messages.error(request, 'Success: This Branch Has Working Shift Already Exists!!')
                    #     return redirect('working-shift-setup-index')
                    form.save()
                    messages.success(request, 'Success: Working Shift Create!!')
                    return redirect('working-shift-setup-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'attendance_app/working_shift_setup/create/create.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    


@login_required
def working_shift_setup_index_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'working_shift_setup_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            working_shift_list = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(working_shift_list, 100)
            try:
                working_shifts = paginator.page(page)
            except PageNotAnInteger:
                working_shifts = paginator.page(1)
            except EmptyPage:
                working_shifts = paginator.page(paginator.num_pages)
            context = {
                'working_shift_list':working_shifts,
                'notification':notification,
                'user_permission_list': user_permission_list,

            }
            return render(request,'attendance_app/working_shift_setup/index.html',context)

        
        elif request.user.user_type == 'Sister_Organization_admin':
            form = global_forms.SisterAdminSearchForms()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')

            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    working_shift_list = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id = branch_id.id)
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')

                    page = request.GET.get('page', 1)
                    paginator = Paginator(working_shift_list, 20)
                    try:
                        working_shifts = paginator.page(page)
                    except PageNotAnInteger:
                        working_shifts = paginator.page(1)
                    except EmptyPage:
                        working_shifts = paginator.page(paginator.num_pages)

                    context = {
                        'working_shift_list':working_shifts,
                        'form': form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'attendance_app/working_shift_setup/index.html',context)
            
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request,'attendance_app/working_shift_setup/index.html',context)

        
        elif request.user.user_type == 'Mother_Organization_admin':
            form = global_forms.MotherAdminSearchForms()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    working_shift_list = working_shift_setup_models.WorkingShiftSetup.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')

                    page = request.GET.get('page', 1)
                    paginator = Paginator(working_shift_list, 20)
                    try:
                        working_shifts = paginator.page(page)
                    except PageNotAnInteger:
                        working_shifts = paginator.page(1)
                    except EmptyPage:
                        working_shifts = paginator.page(paginator.num_pages)

                    context = {
                        'working_shift_list':working_shifts,
                        'form': form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'attendance_app/working_shift_setup/index.html',context)
            
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request,'attendance_app/working_shift_setup/index.html',context)



        elif request.user.is_superuser == True:
            form = global_forms.SuperUserSearchForms()
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    working_shift_list = working_shift_setup_models.WorkingShiftSetup.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    
                    page = request.GET.get('page', 1)
                    paginator = Paginator(working_shift_list, 20)
                    try:
                        working_shift_list = paginator.page(page)
                    except PageNotAnInteger:
                        working_shift_list = paginator.page(1)
                    except EmptyPage:
                        working_shift_list = paginator.page(paginator.num_pages)
                    context = {
                        'working_shift_list':working_shift_list,
                        'form': form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'attendance_app/working_shift_setup/index.html',context)
            
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request,'attendance_app/working_shift_setup/index.html',context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def working_shift_setup_update_view(request, id):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'working_shift_setup_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:
            get_workings_shift = working_shift_setup_models.WorkingShiftSetup.objects.get(id=id)
            
            form = workgin_setup_forms.SuperUserUpdateShiftForm(instance=get_workings_shift)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_workings_shift.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_workings_shift.sister_organization.id)
            if request.method == 'POST':
                form = workgin_setup_forms.SuperUserUpdateShiftForm(request.POST, instance=get_workings_shift)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Working Shift Update!!')
                    return redirect('working-shift-setup-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'attendance_app/working_shift_setup/update.html', context)


        
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            get_workings_shift = working_shift_setup_models.WorkingShiftSetup.objects.get(id=id)
            form = workgin_setup_forms.BranchAdminCreaetShiftForms(instance=get_workings_shift)
            if request.method == 'POST':
                form = workgin_setup_forms.BranchAdminCreaetShiftForms(request.POST, instance=get_workings_shift)
                print(form.errors)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Working Shift Update!!')
                    return redirect('working-shift-setup-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'attendance_app/working_shift_setup/update.html', context)

        elif request.user.user_type == 'Sister_Organization_admin':
            get_workings_shift = working_shift_setup_models.WorkingShiftSetup.objects.get(id=id)
            form = workgin_setup_forms.SisterAdminCreaetShiftForms(instance=get_workings_shift)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = workgin_setup_forms.SisterAdminCreaetShiftForms(request.POST, instance=get_workings_shift)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Working Shift Update!!')
                    return redirect('working-shift-setup-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'attendance_app/working_shift_setup/update.html', context)

        
        elif request.user.user_type == 'Mother_Organization_admin':
            get_workings_shift = working_shift_setup_models.WorkingShiftSetup.objects.get(id=id)
            form = workgin_setup_forms.MotherAdminUpdateShiftForms(instance=get_workings_shift)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_workings_shift.sister_organization.id).order_by('name_en')
            if request.method == 'POST':
                form = workgin_setup_forms.MotherAdminUpdateShiftForms(request.POST, instance=get_workings_shift)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Working Shift Update!!')
                    return redirect('working-shift-setup-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'attendance_app/working_shift_setup/update.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def working_shift_delete_view(request,pk):

    user_permission_list = permission_function.has_permissions(request)
    if 'working_shift_setup_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            selected_department = get_object_or_404(working_shift_setup_models.WorkingShiftSetup, id = pk)   
            selected_department.delete()
            return redirect('working-shift-setup-index')
        except:
            messages.success(request, 'Working shift is successfully deleted')
            return HttpResponseRedirect(reverse('working-shift-setup-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})




@login_required
def search_working_shift_setup_view(request):
    working_shift_setup= request.GET.get('working_shift_setup')
    working_shift_setup_list=working_shift_setup_models.WorkingShiftSetup.objects.filter(shift_name__icontains=working_shift_setup)|working_shift_setup_models.WorkingShiftSetup.objects.filter(mother_organization__name_en__icontains=working_shift_setup)|working_shift_setup_models.WorkingShiftSetup.objects.filter(sister_organization__name_en__icontains=working_shift_setup)|working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__name_en__icontains=working_shift_setup)
    return render(request, 'attendance_app/working_shift_setup/search.html', {'working_shift_setup_list':working_shift_setup_list})


@login_required
def working_shift_allocation_create_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminShiftAllocationForms()
            form=global_forms.DateWiseForm()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminShiftAllocationForms()
            form=global_forms.DateWiseForm()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminShiftAllocationForms()
            form=global_forms.DateWiseForm()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id =request.user.branch.id)
           
            
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserShiftAllocationForms()
            form=global_forms.DateWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminShiftAllocationForms(request.POST)
                form= global_forms.DateWiseForm(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminShiftAllocationForms(request.POST)
                form= global_forms.DateWiseForm(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminShiftAllocationForms(request.POST)
                form=global_forms.DateWiseForm(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
                search_form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserShiftAllocationForms(request.POST)
                form=global_forms.DateWiseForm(request.POST)
                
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
                employee = search_form.cleaned_data['employee']
                shift_name= search_form.cleaned_data['shift_name']
                from_date= form.cleaned_data['from_date']
                to_date= form.cleaned_data['to_date']
                employee_list = []
                
                if branch is not None and department is not None and designation is not None and employee is not None:
                    salary_obj_from=payroll_models.SalarySheets.objects.filter(employee=employee,month=from_date.month,year=from_date.year,salary_submitted=True)
                    salary_obj_to=payroll_models.SalarySheets.objects.filter(employee=employee,month=to_date.month,year=to_date.year,salary_submitted=True)
                    if salary_obj_from or salary_obj_to:
                        messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                        return redirect('working-shift-setup-allocation')
                    attendance_logs=attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id,date__gte=from_date,date__lte=to_date).update(shift=shift_name,updated_by='{}-{}'.format(request.user,'shift_allocation'))
                elif branch is not None and department is  None and designation is  None and employee is not None:
                    salary_obj_from=payroll_models.SalarySheets.objects.filter(employee=employee,month=from_date.month,year=from_date.year,salary_submitted=True)
                    salary_obj_to=payroll_models.SalarySheets.objects.filter(employee=employee,month=to_date.month,year=to_date.year,salary_submitted=True)
                    if salary_obj_from or salary_obj_to:
                        messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                        return redirect('working-shift-setup-allocation')
                    attendance_logs=attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id,date__gte=from_date,date__lte=to_date).update(shift=shift_name,updated_by='{}-{}'.format(request.user,'shift_allocation'))
                elif branch is not None and department is not None and designation is not None and employee is None:
                    salary_obj_from=payroll_models.SalarySheets.objects.filter(designation=designation,month=from_date.month,year=from_date.year,salary_submitted=True)
                    salary_obj_to=payroll_models.SalarySheets.objects.filter(designation=designation,month=to_date.month,year=to_date.year,salary_submitted=True)
                    if salary_obj_from or salary_obj_to:
                        messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                        return redirect('working-shift-setup-allocation')
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id,designation__id=designation.id)
                    for employee in employees:
                        attendance_logs=attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id,date__gte=from_date,date__lte=to_date).update(shift=shift_name,updated_by='{}-{}'.format(request.user,'shift_allocation'))
                elif branch is not None and department is not None and designation is None and employee is None:

                    salary_obj_from=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=from_date.month,year=from_date.year,salary_submitted=True)
                    salary_obj_to=payroll_models.SalarySheets.objects.filter(department__id=department.id,month=to_date.month,year=to_date.year,salary_submitted=True)
                    if salary_obj_from or salary_obj_to:
                        messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                        return redirect('working-shift-setup-allocation')
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id)
                    for employee in employees:
                        attendance_logs=attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id,date__gte=from_date,date__lte=to_date).update(shift=shift_name,updated_by='{}-{}'.format(request.user,'shift_allocation'))     
                elif branch is not None and department is None and designation is None and employee is None:
                    salary_obj_from=payroll_models.SalarySheets.objects.filter(branch__id=branch.id,month=from_date.month,year=from_date.year,salary_submitted=True)
                    salary_obj_to=payroll_models.SalarySheets.objects.filter(branch__id=branch.id,month=to_date.month,year=to_date.year,salary_submitted=True)
                    if salary_obj_from or salary_obj_to:
                        messages.error(request, 'This month salary has been done so attendance cannot be updated or created !!')
                        return redirect('working-shift-setup-allocation')
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id)
                    for employee in employees:
                        attendance_logs=attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee.id,date__gte=from_date,date__lte=to_date).update(shift=shift_name,updated_by='{}-{}'.format(request.user,'shift_allocation'))
                        

                return redirect('working-shift-setup-allocation') 

        context = {
            'search_form': search_form,
            'form':form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'attendance_app/working_shift_allocation/index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})              
                    
@login_required
def working_shift_activation_create_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'employee_reports_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.MotherAdminShiftAllocationForms()
            # form=global_forms.DateWiseForm()
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            search_form = global_forms.SisterAdminShiftAllocationForms()
            # form=global_forms.DateWiseForm()
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            search_form = global_forms.BranchAdminShiftAllocationForms()
            # form=global_forms.DateWiseForm()
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id =request.user.branch.id)
            search_form.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id =request.user.branch.id)
           
        elif request.user.is_superuser == True:
            notification=global_function.notifications(request)
            search_form = global_forms.SuperUserShiftAllocationForms()
            # form=global_forms.DateWiseForm()
            
        if request.method == 'POST':

            if request.user.user_type == 'Mother_Organization_admin':
                search_form = global_forms.MotherAdminShiftAllocationForms(request.POST)
                # form= global_forms.DateWiseForm(request.POST)
                search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
                
            elif request.user.user_type == 'Sister_Organization_admin':
                search_form = global_forms.SisterAdminShiftAllocationForms(request.POST)
                # form= global_forms.DateWiseForm(request.POST)
                search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
                
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                search_form = global_forms.BranchAdminShiftAllocationForms(request.POST)
                # form=global_forms.DateWiseForm(request.POST)
                search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
                
            elif request.user.is_superuser == True:
                search_form = global_forms.SuperUserShiftAllocationForms(request.POST)
                # form=global_forms.DateWiseForm(request.POST)
                
            if search_form.is_valid():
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
                employee = search_form.cleaned_data['employee']
                shift_name= search_form.cleaned_data['shift_name']
                if branch is not None and department is not None and designation is not None and employee is not None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,id=employee.id).update(shift_name=shift_name)
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,id=employee.id)
                    for employee in employees:
                        print(employee,'shift',employee.shift_name)
                elif branch is not None and department is  None and designation is  None and employee is not None:
                    print('dvkjhrekjvhr',employee.id)
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,id=employee.id).update(shift_name=shift_name)
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id,id=employee.id)
                    for employee in employees:
                        print(employee,'shift',employee.shift_name)
                      
                elif branch is not None and department is not None and designation is not None and employee is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id,designation__id=designation.id).update(shift_name=shift_name)
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id,designation__id=designation.id)
                    for employee in employees:
                        print(employee,'shift',employee.shift_name)
                    
                elif branch is not None and department is not None and designation is None and employee is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id).update(shift_name=shift_name)
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id, department__id=department.id)
                    for employee in employees:
                        print(employee,'shift',employee.shift_name)
                  
                elif branch is not None and department is None and designation is None and employee is None:
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id).update(shift_name=shift_name)
                    employees = employee_models.Employees.objects.filter(branch__id=branch.id)
                    for employee in employees:
                        print(employee,'shift',employee.shift_name)
                return redirect('working-shift-activation') 

        context = {
            'search_form': search_form,
            'notification':notification,
            'user_permission_list': user_permission_list,
        }
        return render(request, 'attendance_app/working_shift_activation/index.html', context)

    return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})              
                    


@login_required
def working_hour_controller_create_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'working_shift_setup_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            form = workgin_setup_forms.SuperUserCreateWorkHourControllerForm()
            if request.method == 'POST':
                form = workgin_setup_forms.SuperUserCreateWorkHourControllerForm(request.POST)
                print("This view is calling")
                print(form.errors)
                if form.is_valid():
                    # branch_name = form.cleaned_data['branch']
                    # if working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_name.id):
                    #     messages.error(request, 'Success: This Branch Has Working Shift Already Exists!!')
                    #     return redirect('working-shift-setup-index')
                    form.save()
                    messages.success(request, 'Success: Working Shift Create!!')
                    return redirect('working-hour-controller-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'attendance_app/working_hour_controller/create.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    




@login_required
def working_hour_controller_index_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'working_shift_setup_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            form = global_forms.SuperUserSearchForms()
            working_hour_controller_list = working_shift_setup_models.WorkHourControllers.objects.all()
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    working_hour_controller_list = working_shift_setup_models.WorkHourControllers.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'working_hour_controller_list':working_hour_controller_list,
                        'form': form,
                        'user_permission_list': user_permission_list,
                    }
                    return render(request,'attendance_app/working_hour_controller/index.html',context)
            
            context = {
                'form': form,
                'working_hour_controller_list':working_hour_controller_list,
                'user_permission_list': user_permission_list,
            }
            return render(request,'attendance_app/working_hour_controller/index.html',context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def search_working_hour_controller_setup_view(request):
    working_shift_setup= request.GET.get('working_shift_setup')
    working_hour_controller_list=working_shift_setup_models.WorkHourControllers.objects.filter(mother_organization__name_en__icontains=working_shift_setup)|working_shift_setup_models.WorkHourControllers.objects.filter(sister_organization__name_en__icontains=working_shift_setup)|working_shift_setup_models.WorkHourControllers.objects.filter(branch__name_en__icontains=working_shift_setup)
    return render(request, 'attendance_app/working_hour_controller/search.html', {'working_hour_controller_list':working_hour_controller_list})



@login_required
def working_hour_controller_delete_view(request,pk):

    user_permission_list = permission_function.has_permissions(request)
    if 'working_shift_setup_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            selected_department = get_object_or_404(working_shift_setup_models.WorkHourControllers, id = pk)   
            selected_department.delete()
            messages.success(request, 'working_hour_controller is successfully deleted')
            return redirect('working-hour-controller-index')
        except:
            messages.error(request, 'orking_hour_controller delete')
            return HttpResponseRedirect(reverse('working-hour-controller-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})




@login_required
def working_hour_controller_update_view(request, id):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'working_shift_setup_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:
            get_workings_shift = working_shift_setup_models.WorkHourControllers.objects.get(id=id)
            
            form = workgin_setup_forms.SuperUserUpdateWorkHourControllerForm(instance=get_workings_shift)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_workings_shift.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_workings_shift.sister_organization.id)
            if request.method == 'POST':
                form = workgin_setup_forms.SuperUserUpdateWorkHourControllerForm(request.POST, instance=get_workings_shift)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: working-hour-controller Update!!')
                    return redirect('working-hour-controller-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'attendance_app/working_hour_controller/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
