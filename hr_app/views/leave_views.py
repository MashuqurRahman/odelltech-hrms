from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models,mother_organization_models
from ..models import department_models,leave_models,employee_models,designation_models
from ..forms import department_forms, global_forms,leave_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from datetime import datetime
from django.db.models import Sum
from ..views import global_function
from permission_app.views import permission_function
from permission_app.views.permission_function import has_permissions
from payroll_app.models import el_payment_models
from report_app.forms import global_forms as report_forms
from django.db import IntegrityError
@login_required    
def leave_allocation_create_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    notification=global_function.notifications(request)
    if 'leave_allocation_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        # form = leave_forms.SuperUserMovementForm(request.POST)
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = leave_forms.SuperUserLeaveAllocationsForm(request.POST)
                # print(form)
                if form.is_valid():
                    mother_organization = form.cleaned_data['mother_organization']
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                    department=form.cleaned_data['department']
                    designation=form.cleaned_data['designation']
                    allocated_day=form.cleaned_data['allocated']
                    year=form.cleaned_data['year']
                    print('year',year)
                    leave_type=form.cleaned_data['leave_type']
                    
                    if mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is not None:
                        from_date_obj = datetime(int(year),1,1).date()
                        to_date_obj = datetime(int(year),12,31).date()
                        form.instance.from_date= from_date_obj
                        form.instance.to_date= to_date_obj
                        form.save()
                        messages.success(request, 'Success: levae allocation created!!')
                        return HttpResponseRedirect(reverse('leave-allocation-index'))
                        # return redirect('eranleave-index')
                    if mother_organization is not None and  sister_organization is not None and branch is not None and department is None and designation is  None:
                        departments=department_models.Departments.objects.filter(branch__id=branch.id)
                        # print(departments)
                        for department in departments:
                            designations=designation_models.Designations.objects.filter(department__id=department.id)
                            # print(designations)
                            count=0
                            for designation in designations:
                                print('departments',department.id)
                                print('designations',designation.id)
                                from_date_obj = datetime(int(form.cleaned_data['year']),1,1).date()
                                to_date_obj = datetime(int(form.cleaned_data['year']),12,31).date()
                                try:
                                    leave_allocation_create=leave_models.LeaveAllocations.objects.create(
                                    from_date= from_date_obj,
                                    to_date= to_date_obj,
                                    department=department,
                                    designation=designation,
                                    mother_organization=mother_organization ,
                                    sister_organization=sister_organization,
                                    branch=branch,
                                    allocated= allocated_day,
                                    year=year,
                                    leave_type=leave_type
                                    ) 
                                except:
                                    pass
                        messages.success(request, 'Success: levae allocation created!!')
                        return HttpResponseRedirect(reverse('leave-allocation-index'))
                        
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = leave_forms.MotherUserLeaveAllocationsForm(request.POST)
                # form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')

                if form.is_valid():
                    mother_organization = request.user.mother_organization
                    sister_organization = form.cleaned_data['sister_organization']
                    branch = form.cleaned_data['branch']
                    department=form.cleaned_data['department']
                    designation=form.cleaned_data['designation']
                    allocated_day=form.cleaned_data['allocated']
                    year=form.cleaned_data['year']
                    leave_type=form.cleaned_data['leave_type']
                    if mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is not None:
                        from_date_obj = datetime(int(form.cleaned_data['year']),1,1).date()
                        to_date_obj = datetime(int(form.cleaned_data['year']),12,31).date()
                        form.instance.from_date= from_date_obj
                        form.instance.to_date= to_date_obj
                        form.instance.mother_organization=mother_organization
                        form.save()
                        messages.success(request, 'Success: levae allocation created!!')
                        return HttpResponseRedirect(reverse('leave-allocation-index'))
                        # return redirect('eranleave-index')
                    if mother_organization is not None and  sister_organization is not None and branch is not None and department is None and designation is  None:
                        departments=department_models.Departments.objects.filter(branch__id=branch.id)
                        # print(departments)
                        for department in departments:
                            designations=designation_models.Designations.objects.filter(department__id=department.id)
                            # print(designations)
                            count=0
                            for designation in designations:
                                print('departments',department.id)
                                print('designations',designation.id)
                                from_date_obj = datetime(int(form.cleaned_data['year']),1,1).date()
                                to_date_obj = datetime(int(form.cleaned_data['year']),12,31).date()
                                leave_allocation_create=leave_models.LeaveAllocations.objects.create(
                                from_date= from_date_obj,
                                to_date= to_date_obj,
                                department=department,
                                designation=designation,
                                mother_organization=mother_organization ,
                                sister_organization=sister_organization,
                                branch=branch,
                                allocated= allocated_day,
                                year=year,
                                leave_type=leave_type
                                ) 
                        messages.success(request, 'Success: levae allocation created!!')
                        return HttpResponseRedirect(reverse('leave-allocation-index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = leave_forms.SisterUserLeaveAllocationsForm(request.POST)
                if form.is_valid():
                    mother_organization = request.user.mother_organization
                    sister_organization = request.user.sister_organization
                    branch = form.cleaned_data['branch']
                    department=form.cleaned_data['department']
                    designation=form.cleaned_data['designation']
                    allocated_day=form.cleaned_data['allocated']
                    year=form.cleaned_data['year']
                    leave_type=form.cleaned_data['leave_type']
                    if mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is not None:
                        from_date_obj = datetime(int(form.cleaned_data['year']),1,1).date()
                        to_date_obj = datetime(int(form.cleaned_data['year']),12,31).date()
                        form.instance.from_date= from_date_obj
                        form.instance.to_date= to_date_obj
                        form.instance.mother_organization=mother_organization
                        form.instance.sister_organization=sister_organization
                        form.save()
                        messages.success(request, 'Success: levae allocation created!!')
                        return HttpResponseRedirect(reverse('leave-allocation-index'))
                        # return redirect('eranleave-index')
                    if mother_organization is not None and  sister_organization is not None and branch is not None and department is None and designation is  None:
                        departments=department_models.Departments.objects.filter(branch__id=branch.id)
                        # print(departments)
                        for department in departments:
                            designations=designation_models.Designations.objects.filter(department__id=department.id)
                            # print(designations)
                            count=0
                            for designation in designations:
                                print('departments',department.id)
                                print('designations',designation.id)
                                from_date_obj = datetime(int(form.cleaned_data['year']),1,1).date()
                                to_date_obj = datetime(int(form.cleaned_data['year']),12,31).date()
                                leave_allocation_create=leave_models.LeaveAllocations.objects.create(
                                from_date= from_date_obj,
                                to_date= to_date_obj,
                                department=department,
                                designation=designation,
                                mother_organization=mother_organization ,
                                sister_organization=sister_organization,
                                branch=branch,
                                allocated= allocated_day,
                                year=year,
                                leave_type=leave_type
                                ) 
                        messages.success(request, 'Success: levae allocation created!!')
                        return HttpResponseRedirect(reverse('leave-allocation-index'))
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = leave_forms.LeaveAllocationsForm(request.POST)
                if form.is_valid():
                    mother_organization = request.user.mother_organization
                    sister_organization = request.user.sister_organization
                    branch = request.user.branch
                    department=form.cleaned_data['department']
                    designation=form.cleaned_data['designation']
                    allocated_day=form.cleaned_data['allocated']
                    year=form.cleaned_data['year']
                    leave_type=form.cleaned_data['leave_type']
                    if mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is not None:
                        from_date_obj = datetime(int(form.cleaned_data['year']),1,1).date()
                        to_date_obj = datetime(int(form.cleaned_data['year']),12,31).date()
                        form.instance.from_date= from_date_obj
                        form.instance.to_date= to_date_obj
                        form.instance.mother_organization=mother_organization
                        form.instance.sister_organization=sister_organization
                        form.instance.branch=branch
                        form.save()
                        messages.success(request, 'Success: levae allocation created!!')
                        return HttpResponseRedirect(reverse('leave-allocation-index'))
                        # return redirect('eranleave-index')
                    if mother_organization is not None and  sister_organization is not None and branch is not None and department is None and designation is  None:
                        departments=department_models.Departments.objects.filter(branch__id=branch.id)
                        # print(departments)
                        for department in departments:
                            designations=designation_models.Designations.objects.filter(department__id=department.id)
                            # print(designations)
                            count=0
                            for designation in designations:
                                print('departments',department.id)
                                print('designations',designation.id)
                                from_date_obj = datetime(int(form.cleaned_data['year']),1,1).date()
                                to_date_obj = datetime(int(form.cleaned_data['year']),12,31).date()
                                leave_allocation_create=leave_models.LeaveAllocations.objects.create(
                                from_date= from_date_obj,
                                to_date= to_date_obj,
                                department=department,
                                designation=designation,
                                mother_organization=mother_organization ,
                                sister_organization=sister_organization,
                                branch=branch,
                                allocated= allocated_day,
                                year=year,
                                leave_type=leave_type
                                ) 
                        messages.success(request, 'Success: levae allocation created!!')
                        return HttpResponseRedirect(reverse('leave-allocation-index'))
                else:
                    print("form invalid")
        else:
            if request.user.is_superuser==True:
                notification=global_function.notifications(request)
                form = leave_forms.SuperUserLeaveAllocationsForm()
                context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list}
                
                
            elif request.user.user_type=='Mother_Organization_admin':
                notification=global_function.notifications(request)
                form = leave_forms.MotherUserLeaveAllocationsForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list}
            elif request.user.user_type=='Sister_Organization_admin':
                notification=global_function.notifications(request)
                form = leave_forms.SisterUserLeaveAllocationsForm()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list}
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                form = leave_forms.LeaveAllocationsForm()
                form.fields['department'].queryset = department_models.Departments.objects.filter(mother_organization__id = request.user.mother_organization_id,branch=request.user.branch).order_by('name_en')
                context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list}
        context = {'form': form,'user_permission_list':user_permission_list}
        return render(request, 'hr_app/leave_allocation/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

@login_required 
def leave_allocation_index_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leave_allocation_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.is_superuser == True:

            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    leave_allocated = leave_models.LeaveAllocations.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'leave_allocated':leave_allocated ,
                        'form': form,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request,'hr_app/leave_allocation/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                leave_allocated = leave_models.LeaveAllocations.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator( leave_allocated, 100)
                try:
                    leave_allocated = paginator.page(page)
                except PageNotAnInteger:
                    leave_allocated = paginator.page(1)
                except EmptyPage:
                    leave_allocated = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'leave_allocated':leave_allocated,
                    'user_permission_list':user_permission_list,
                }
            return render(request,'hr_app/leave_allocation/index.html',context)
        
        elif request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    leave_allocated = leave_models.LeaveAllocations.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=sister_organization_id.id,branch__id=branch_id.id)
                    context = {
                        'leave_allocated':leave_allocated,
                        'form': form,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request,'hr_app/leave_allocation/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                leave_allocated =leave_models.LeaveAllocations.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator( leave_allocated, 100)
                try:
                    leave_allocated = paginator.page(page)
                except PageNotAnInteger:
                    leave_allocated  = paginator.page(1)
                except EmptyPage:
                    leave_allocated  = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'leave_allocated':leave_allocated,
                    'user_permission_list':user_permission_list,
                }
            return render(request,'hr_app/leave_allocation/index.html',context)
        elif request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    leave_allocated = leave_models.LeaveAllocations.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id=request.user.sister_organization_id,branch__id=branch_id.id)
                    context = {
                        'leave_allocated':leave_allocated,
                        'form': form,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request,'hr_app/leave_allocation/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                leave_allocated =leave_models.LeaveAllocations.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator( leave_allocated, 100)
                try:
                    leave_allocated = paginator.page(page)
                except PageNotAnInteger:
                    leave_allocated  = paginator.page(1)
                except EmptyPage:
                    leave_allocated  = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'leave_allocated':leave_allocated,
                    'user_permission_list':user_permission_list,
                }
            return render(request,'hr_app/leave_allocation/index.html',context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            leave_allocated =leave_models.LeaveAllocations.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id,branch__id=request.user.branch_id)
            page = request.GET.get('page', 1)
            paginator = Paginator( leave_allocated, 100)
            try:
                leave_allocated = paginator.page(page)
            except PageNotAnInteger:
                leave_allocated  = paginator.page(1)
            except EmptyPage:
                leave_allocated  = paginator.page(paginator.num_pages)
            context={
                'leave_allocated':leave_allocated,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'hr_app/leave_allocation/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
        

    


   


def leave_allocation_update_view(request,pk):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leave_allocation_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        leave_allocation_list = leave_models.LeaveAllocations.objects.get(id=pk)
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = leave_forms.SuperUserLeaveAllocationsForm(request.POST,instance = leave_allocation_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave allocation updated !!')
                    return HttpResponseRedirect(reverse('leave-allocation-index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = leave_forms.MotherUserLeaveAllocationsForm(request.POST,instance = leave_allocation_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave allocation updated !!')
                    return HttpResponseRedirect(reverse('leave-allocation-index'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = leave_forms.SisterUserLeaveAllocationsUpdateForm(request.POST,instance = leave_allocation_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave allocation updated !!')
                    return HttpResponseRedirect(reverse('leave-allocation-index'))
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = leave_forms.LeaveAllocationsForm(request.POST,instance = leave_allocation_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave allocation updated !!')
                    return HttpResponseRedirect(reverse('leave-allocation-index'))
                else:
                    print("form invalid")
            
        else:
            if request.user.is_superuser==True:
                form = leave_forms.SuperUserLeaveAllocationsForm(instance = leave_allocation_list)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=leave_allocation_list.mother_organization.id)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=leave_allocation_list.sister_organization.id)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=leave_allocation_list.branch.id)
                form.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=leave_allocation_list.department.id)
                context = {'form': form, 'user_permission_list':user_permission_list,}
            elif request.user.user_type=='Mother_Organization_admin':
                form = leave_forms.MotherUserLeaveAllocationsForm(instance = leave_allocation_list)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=leave_allocation_list.branch.id)
                form.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=leave_allocation_list.department.id)
                context = {'form': form, 'user_permission_list':user_permission_list,}
            elif request.user.user_type=='Sister_Organization_admin':
                form = leave_forms.SisterUserLeaveAllocationsUpdateForm(instance = leave_allocation_list)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=leave_allocation_list.branch.id)
                form.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=leave_allocation_list.department.id)
                context = {'form': form, 'user_permission_list':user_permission_list,}
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                form = leave_forms.LeaveAllocationsForm(instance = leave_allocation_list)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=leave_allocation_list.branch.id)
                form.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=leave_allocation_list.department.id)
                context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list,}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list,}
            return render(request,'hr_app/leave_allocation/update.html',context)
        else:        
            context={
                'form':form,
                'user_permission_list':user_permission_list,
            }
            return render(request,'hr_app/leave_allocation/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

def leave_allocation_delete_view(request,pk):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leave_allocation_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        selected_leave_allocation = get_object_or_404(leave_models.LeaveAllocations, id = pk)
        selected_leave_allocation.delete()
        messages.success(request, 'Leave allocation deleted !!')
        return HttpResponseRedirect(reverse('leave-allocation-index'))
        #return redirect('leave-allocation-index')
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    

@login_required    
def leave_application_create_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leave_aplication_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = leave_forms.SuperUserApplicationForm(request.POST)
                print('form',form.errors)
                if form.is_valid():

                    employee=form.cleaned_data['employee']
                    leave_type=form.cleaned_data['leave_type']
                    year=form.cleaned_data['from_date'].strftime("%Y")
                    from_date=form.cleaned_data['from_date']
                    to_date=form.cleaned_data['to_date']
                    department=form.cleaned_data['department']
                    designation=form.cleaned_data['designation']
                    branch=form.cleaned_data['branch']
                    reason=form.cleaned_data['reason']
                    if from_date > to_date:
                        messages.error(request, 'Please from date greater than to date!!')
                        return HttpResponseRedirect(reverse('leave-apalications'))
                    leave_type=form.cleaned_data['leave_type']

                    if leave_type=='EL':

                        if branch is not None and department is None and designation is None and employee is None:

                            employee_obj=employee_models.Employees.objects.filter(branch=branch,emplyment_status='running')
                            duplicate_employees=[]
                            leave_conflicts = []
                            for employee in employee_obj:
                                application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                                application_date_list=[]
                                for application in application_check:
                                    temp_date=application.date_range.split(',')
                                    for date in temp_date:
                                        if date != None:
                                            application_date_list.append(date)
                                print(application_date_list)
                                from_date_str=from_date.strftime('%Y-%m-%d')
                                to_date_str=to_date.strftime('%Y-%m-%d')
                                if from_date_str in application_date_list or to_date_str in application_date_list:
                                    leave_conflicts.append(f"{employee} ({employee.id}): {', '.join(application_date_list)}")
                                    continue  # Skip processing for this employee if conflict exists
                                if employee.leave_approver:
                                    try:
                                        leave_models.LeaveAplications.objects.create(employee=employee,leave_type=leave_type,from_date=from_date,to_date=to_date,reason=reason,status='Approved',approver=employee.leave_approver,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,application_user=request.user)
                                    except IntegrityError:
                                        duplicate_employees.append(f"{employee.id} - {employee}")  # Collect duplicate entries
                            if leave_conflicts:
                                messages.error(request, f"Leave already approved or pending for: {', '.join(leave_conflicts)}")
                            if duplicate_employees:
                                messages.warning(request, f"Duplicate entries found for employees: {', '.join(duplicate_employees)}")
                            else:
                                messages.success(request, "Success: Leave Application created!")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        elif branch is not None and department is not None and designation is None and employee is None:

                            employee_obj=employee_models.Employees.objects.filter(branch=branch,department=department,emplyment_status='running')
                            duplicate_employees=[]
                            leave_conflicts = []
                            for employee in employee_obj:
                                application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                                application_date_list=[]
                                for application in application_check:
                                    temp_date=application.date_range.split(',')
                                    for date in temp_date:
                                        if date != None:
                                            application_date_list.append(date)
                                print(application_date_list)
                                from_date_str=from_date.strftime('%Y-%m-%d')
                                to_date_str=to_date.strftime('%Y-%m-%d')
                                if from_date_str in application_date_list or to_date_str in application_date_list:
                                    leave_conflicts.append(f"{employee} ({employee.id}): {', '.join(application_date_list)}")
                                    continue  # Skip processing for this employee if conflict exists
                                if employee.leave_approver:
                                    try:
                                        leave_models.LeaveAplications.objects.create(employee=employee,leave_type=leave_type,from_date=from_date,to_date=to_date,reason=reason,status='Approved',approver=employee.leave_approver,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,application_user=request.user)
                                    except IntegrityError:
                                        duplicate_employees.append(f"{employee.id} - {employee}")  # Collect duplicate entries
                            if leave_conflicts:
                                messages.error(request, f"Leave already approved or pending for: {', '.join(leave_conflicts)}")
                            if duplicate_employees:
                                messages.warning(request, f"Duplicate entries found for employees: {', '.join(duplicate_employees)}")
                            else:
                                messages.success(request, "Success: Leave Application created!")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        elif branch is not None and department is not None and designation is not None and employee is None:
                            employee_obj=employee_models.Employees.objects.filter(branch=branch,department=department,designation=designation,emplyment_status='running')
                            duplicate_employees=[]
                            leave_conflicts = []
                            for employee in employee_obj:
                                application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                                application_date_list=[]
                                for application in application_check:
                                    temp_date=application.date_range.split(',')
                                    for date in temp_date:
                                        if date != None:
                                            application_date_list.append(date)
                                print(application_date_list)
                                from_date_str=from_date.strftime('%Y-%m-%d')
                                to_date_str=to_date.strftime('%Y-%m-%d')
                                if from_date_str in application_date_list or to_date_str in application_date_list:
                                    leave_conflicts.append(f"{employee} ({employee.id}): {', '.join(application_date_list)}")
                                    continue  # Skip processing for this employee if conflict exists
                                if employee.leave_approver:
                                    try:
                                        leave_models.LeaveAplications.objects.create(employee=employee,leave_type=leave_type,from_date=from_date,to_date=to_date,reason=reason,status='Approved',approver=employee.leave_approver,mother_organization=employee.mother_organization,sister_organization=employee.sister_organization,branch=employee.branch,application_user=request.user)
                                    except IntegrityError:
                                        duplicate_employees.append(f"{employee.id} - {employee}")  # Collect duplicate entries
                            if leave_conflicts:
                                messages.error(request, f"Leave already approved or pending for: {', '.join(leave_conflicts)}")
                            if duplicate_employees:
                                messages.warning(request, f"Duplicate entries found for employees: {', '.join(duplicate_employees)}")
                            else:
                                messages.success(request, "Success: Leave Application created!")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        elif employee is not None:
                            application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                            application_date_list=[]
                            for application in application_check:
                                temp_date=application.date_range.split(',')
                                for date in temp_date:
                                    if date != None:
                                        application_date_list.append(date)
                            print(application_date_list)
                            from_date_str=from_date.strftime('%Y-%m-%d')
                            to_date_str=to_date.strftime('%Y-%m-%d')
                            if from_date_str in application_date_list or to_date_str in application_date_list:
                                messages.error(request, "Your Leave Alrady Approved or Pending or date_expired !!")
                                return HttpResponseRedirect(reverse('leave-apalications'))
                            all_earn_leave=global_function.earn_leave(from_date, employee)
                            all_earn_leave=round(all_earn_leave)
                            # print(all_earn_leave)
                            spent_leave=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year,leave_type=leave_type).aggregate(Sum('allocated_day'))
                            spent_leave=spent_leave['allocated_day__sum']
                            if spent_leave is None:
                                spent_leave=0
                            # print(spent_leave)
                            apply_total_day=(to_date-from_date).days
                            # print(apply_total_day)
                            approver=employee.leave_approver
                            leave_application = form.save(commit=False)
                            # all_earn_leave>spent_leave and and apply_total_day<=all_earn_leave
                            if  approver is not None:
                                leave_application.approver=approver
                                leave_application.application_user=request.user
                                leave_application.status='Approved'
                                leave_application.save()
                                messages.success(request, 'Success: leave Application created!!')
                            else:
                                messages.error(request, "Limit exceeded or you don't  have leave approver ")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                                
                    elif leave_type=='CL' or leave_type=='ML' or leave_type=='SL' or leave_type=='UL' or leave_type=='OL':
                        if branch is not None and department is not None and designation is not None and employee is not None:
                            application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                            application_date_list=[]
                            for application in application_check:
                                temp_date=application.date_range.split(',')
                                for date in temp_date:
                                    if date != None:
                                        application_date_list.append(date)
                            print(application_date_list)
                            from_date_str=from_date.strftime('%Y-%m-%d')
                            to_date_str=to_date.strftime('%Y-%m-%d')
                            if from_date_str in application_date_list or to_date_str in application_date_list:
                                messages.error(request, "Your Leave Alrady Approved or Pending or date_expired !!")
                                return HttpResponseRedirect(reverse('leave-apalications'))
                            total_leave=(to_date-from_date).days+1
                            balance=leave_balance(int(form.cleaned_data['employee'].id),form.cleaned_data['to_date'],form.cleaned_data['from_date'],year,leave_type)
                            approver=employee.leave_approver
                            leave_application = form.save(commit=False)
                            if approver is not None and balance>0 and balance >= total_leave:
                                leave_application.approver=approver
                                leave_application.application_user=request.user
                                leave_application.save()
                                messages.success(request, 'Success: leave Application created!!')
                            else:
                                messages.error(request, "Limit exceeded or you don't  have leave approver ")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        else:
                            missing_fields = []
                            if branch is None:
                                missing_fields.append("Branch")
                            if department is None:
                                missing_fields.append("Department")
                            if designation is None:
                                missing_fields.append("Designation")
                            if employee is None:
                                missing_fields.append("Employee")

                            messages.error(request, f"Missing required fields: {', '.join(missing_fields)}")
                            return HttpResponseRedirect(reverse('application-create'))
                else:
                    for error in form.non_field_errors():
                        messages.error(request, error)
            elif request.user.user_type=='Mother_Organization_admin':
                form = leave_forms.MotherUserApplicationForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')

                if form.is_valid():
                    employee=form.cleaned_data['employee']
                    leave_type=form.cleaned_data['leave_type']
                    year=form.cleaned_data['from_date'].strftime("%Y")
                    from_date=form.cleaned_data['from_date']
                    to_date=form.cleaned_data['to_date']
                    if from_date > to_date:
                        messages.error(request, 'Please from date greater than to date!!')
                        return HttpResponseRedirect(reverse('leave-apalications'))
                    leave_type=form.cleaned_data['leave_type']
                    if leave_type=='EL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                        application_date_list=[]
                        for application in application_check:
                            temp_date=application.date_range.split(',')
                            for date in temp_date:
                                if date != None:
                                    application_date_list.append(date)
                        print(application_date_list)
                        from_date_str=from_date.strftime('%Y-%m-%d')
                        to_date_str=to_date.strftime('%Y-%m-%d')
                        if from_date_str in application_date_list or to_date_str in application_date_list:
                            messages.error(request, "Your Leave Alrady Approved or Pending or date_expired !!")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        all_earn_leave=global_function.earn_leave(from_date, employee)
                        all_earn_leave=round(all_earn_leave)
                        # print(all_earn_leave)
                        spent_leave=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year,leave_type=leave_type).aggregate(Sum('allocated_day'))
                        spent_leave=spent_leave['allocated_day__sum']
                        if spent_leave is None:
                            spent_leave=0
                        # print(spent_leave)
                        apply_total_day=(to_date-from_date).days
                        # print(apply_total_day)
                        approver=employee.leave_approver
                        leave_application = form.save(commit=False)
                        # all_earn_leave>spent_leave and and apply_total_day<=all_earn_leave
                        if  approver is not None:
                            leave_application.approver=approver
                            leave_application.application_user=request.user
                            leave_application.mother_organization=request.user.mother_organization
                            leave_application.save()
                            messages.success(request, 'Success: leave Application created!!')
                        else:
                            messages.error(request, "Limit exceeded or you don't  have leave approver ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                                
                    elif leave_type=='CL' or leave_type=='ML' or leave_type=='SL' or leave_type=='UL' or leave_type=='OL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                        application_date_list=[]
                        for application in application_check:
                            temp_date=application.date_range.split(',')
                            for date in temp_date:
                                if date != None:
                                    application_date_list.append(date)
                        print(application_date_list)
                        from_date_str=from_date.strftime('%Y-%m-%d')
                        to_date_str=to_date.strftime('%Y-%m-%d')
                        if from_date_str in application_date_list or to_date_str in application_date_list:
                            messages.error(request, "Your Leave Alrady Approved or Pending or date_expired !!")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        total_leave=(to_date-from_date).days+1
                        balance=leave_balance(int(form.cleaned_data['employee'].id),form.cleaned_data['to_date'],form.cleaned_data['from_date'],year,leave_type)
                        approver=employee.leave_approver
                        leave_application = form.save(commit=False)
                        if approver is not None and balance>0 and balance >= total_leave:
                            leave_application.approver=approver
                            leave_application.application_user=request.user
                            leave_application.mother_organization=request.user.mother_organization
                            leave_application.save()
                            messages.success(request, 'Success: leave Application created!!')
                        else:
                            messages.error(request, "Limit exceeded or you don't  have leave approver ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = leave_forms.SisterUserApplicationForm(request.POST)
                print(form)
                if form.is_valid():
                    employee=form.cleaned_data['employee']
                    leave_type=form.cleaned_data['leave_type']
                    year=form.cleaned_data['from_date'].strftime("%Y")
                    from_date=form.cleaned_data['from_date']
                    to_date=form.cleaned_data['to_date']
                    leave_type=form.cleaned_data['leave_type']
                    branch=form.cleaned_data['branch']
                    if from_date > to_date:
                        messages.error(request, 'Please from date greater than to date!!')
                        return HttpResponseRedirect(reverse('leave-apalications'))
                    if leave_type=='EL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                        application_date_list=[]
                        for application in application_check:
                            temp_date=application.date_range.split(',')
                            for date in temp_date:
                                if date != None:
                                    application_date_list.append(date)
                        print(application_date_list)
                        from_date_str=from_date.strftime('%Y-%m-%d')
                        to_date_str=to_date.strftime('%Y-%m-%d')
                        if from_date_str in application_date_list or to_date_str in application_date_list:
                            messages.error(request, "Your Leave Alrady Approved or Pending or date_expired !!")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        all_earn_leave=global_function.earn_leave(from_date, employee)
                        all_earn_leave=round(all_earn_leave)
                        # print(all_earn_leave)
                        spent_leave=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year,leave_type=leave_type).aggregate(Sum('allocated_day'))
                        spent_leave=spent_leave['allocated_day__sum']
                        if spent_leave is None:
                            spent_leave=0
                        # print(spent_leave)
                        apply_total_day=(to_date-from_date).days
                        # print(apply_total_day)
                        approver=employee.leave_approver
                        leave_application = form.save(commit=False)
                        # all_earn_leave>spent_leave and and apply_total_day<=all_earn_leave
                        if  approver is not None:
                            leave_application.approver=approver
                            leave_application.application_user=request.user
                            leave_application.mother_organization=request.user.mother_organization
                            leave_application.sister_organization=request.user.sister_organization
                            leave_application.save()
                            messages.success(request, 'Success: leave Application created!!')
                        else:
                            messages.error(request, "Limit exceeded or you don't  have leave approver ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                                
                    elif leave_type=='CL' or leave_type=='ML' or leave_type=='SL' or leave_type=='UL' or leave_type=='OL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                        application_date_list=[]
                        for application in application_check:
                            temp_date=application.date_range.split(',')
                            for date in temp_date:
                                if date != None:
                                    application_date_list.append(date)
                        print(application_date_list)
                        from_date_str=from_date.strftime('%Y-%m-%d')
                        to_date_str=to_date.strftime('%Y-%m-%d')
                        if from_date_str in application_date_list or to_date_str in application_date_list:
                            messages.error(request, "Your Leave Alrady Approved or Pending or date_expired !!")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        total_leave=(to_date-from_date).days+1
                        balance=leave_balance(int(form.cleaned_data['employee'].id),form.cleaned_data['to_date'],form.cleaned_data['from_date'],year,leave_type)
                        approver=employee.leave_approver
                        leave_application = form.save(commit=False)
                        if approver is not None and balance>0 and balance >= total_leave:
                            leave_application.approver=approver
                            leave_application.application_user=request.user
                            leave_application.mother_organization=request.user.mother_organization
                            leave_application.sister_organization=request.user.sister_organization
                            leave_application.save()
                            messages.success(request, 'Success: leave Application created!!')
                        else:
                            messages.error(request, "Limit exceeded or you don't  have leave approver ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                if request.user.user_type == 'Branch':
                    form = leave_forms.ApplicationForm(request.POST)
                elif request.user.user_type == 'Regular':
                    form = leave_forms.RegularApplicationForm(request.POST)
                if form.is_valid():
                    if request.user.user_type == 'Branch':
                        employee=form.cleaned_data['employee']
                        print(employee)
                    elif request.user.user_type == 'Regular': 
                        employee=employee_models.Employees.objects.get(user__id=request.user.id)   
                    form_year=form.cleaned_data['from_date'].strftime("%Y")
                    to_year=form.cleaned_data['to_date'].strftime("%Y")
                    if form_year == to_year:
                        leave_type=form.cleaned_data['leave_type']
                        year=form.cleaned_data['from_date'].strftime("%Y")
                        from_date=form.cleaned_data['from_date']
                        to_date=form.cleaned_data['to_date']
                        if from_date > to_date:
                            messages.error(request, 'Please from date greater than to date!!')
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        leave_type=form.cleaned_data['leave_type']
                        if leave_type=='EL':
                            application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                            application_date_list=[]
                            for application in application_check:
                                temp_date=application.date_range.split(',')
                                for date in temp_date:
                                    if date != None:
                                        application_date_list.append(date)
                            # print(application_date_list)
                            from_date_str=from_date.strftime('%Y-%m-%d')
                            to_date_str=to_date.strftime('%Y-%m-%d')
                            if from_date_str in application_date_list or to_date_str in application_date_list:
                                messages.error(request, "Your Leave Alrady Approved or Pending or date_expired !!")
                                return HttpResponseRedirect(reverse('leave-apalications'))
                            all_earn_leave=global_function.earn_leave(from_date, employee)
                            all_earn_leave=round(all_earn_leave)
                            # print(all_earn_leave)
                            spent_leave=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year,leave_type=leave_type).aggregate(Sum('allocated_day'))
                            spent_leave=spent_leave['allocated_day__sum']
                            if spent_leave is None:
                                spent_leave=0
                            # print(spent_leave)
                            apply_total_day=(to_date-from_date).days
                            # print(apply_total_day)
                            approver=employee.leave_approver
                            leave_application = form.save(commit=False)
                            # all_earn_leave>spent_leave and and apply_total_day<=all_earn_leave
                            if  approver is not None:
                                if request.user.user_type == 'Regular':
                                    leave_application.employee=employee
                                leave_application.approver=approver
                                leave_application.application_user=request.user
                                leave_application.mother_organization=request.user.mother_organization
                                leave_application.sister_organization=request.user.sister_organization
                                leave_application.branch=request.user.branch
                                leave_application.save()
                                messages.success(request, 'Success: leave Application created!!')
                            else:
                                messages.error(request, "Limit exceeded or you don't  have leave approver ")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                                    
                        elif leave_type=='CL' or leave_type=='ML' or leave_type=='SL' or leave_type=='UL' or leave_type=='OL':
                    
                            
                            application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Pending',from_date__year=year)|leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='date_expired',from_date__year=year)
                            application_date_list=[]
                            for application in application_check:
                                temp_date=application.date_range.split(',')
                                for date in temp_date:
                                    if date != None:
                                        application_date_list.append(date)
                            print(application_date_list)
                            from_date_str=from_date.strftime('%Y-%m-%d')
                            to_date_str=to_date.strftime('%Y-%m-%d')
                            if from_date_str in application_date_list or to_date_str in application_date_list:
                                messages.error(request, "Your Leave Alrady Approved or Pending or date_expired !!")
                                return HttpResponseRedirect(reverse('leave-apalications'))
                       
                            # if application_check !=None:
                            #     messages.error(request, "Your Leave Alrady Approved or Pending or date_expired !!")
                            #     return HttpResponseRedirect(reverse('leave-apalications'))
                            # elif application_check== None :
                            total_leave=(to_date-from_date).days+1
                            print('total_leave',total_leave)
                            if request.user.user_type == 'Branch':
                                balance=leave_balance(int(form.cleaned_data['employee'].id),form.cleaned_data['to_date'],form.cleaned_data['from_date'],year,leave_type)
                            elif request.user.user_type == 'Regular':
                                balance=leave_balance(int(employee.id),form.cleaned_data['to_date'],form.cleaned_data['from_date'],year,leave_type)
                                print(balance)
                            approver=employee.leave_approver
                            print('approver',approver)
                            print('balance',balance)
                            leave_application = form.save(commit=False)
                            if approver is not None and balance>0 and balance >= total_leave:
                                leave_application.approver=approver
                                leave_application.application_user=request.user
                                leave_application.mother_organization=request.user.mother_organization
                                leave_application.sister_organization=request.user.sister_organization
                                leave_application.branch=request.user.branch
                                if request.user.user_type == 'Regular':
                                    leave_application.employee=employee
                                leave_application.save()
                                messages.success(request, 'Success: leave Application created!!')
                            else:
                                messages.error(request, "Limit exceeded or you don't  have leave approver ")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                    else:
                        messages.error(request, " only Same Year Leave Apalication Accepted ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
        else:
            if request.user.is_superuser==True:
                form = leave_forms.SuperUserApplicationForm()
                # form.fields['employee'].queryset = employee_models.Employees.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {'form': form, 'user_permission_list':user_permission_list,}
            elif request.user.user_type=='Mother_Organization_admin':
                form = leave_forms.MotherUserApplicationForm()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                context = {'form': form, 'user_permission_list':user_permission_list,}
            elif request.user.user_type=='Sister_Organization_admin':
                form = leave_forms.SisterUserApplicationForm()
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                if request.user.user_type == 'Branch':
                    form = leave_forms.ApplicationForm()
                    form.fields['employee'].queryset =employee_models.Employees.objects.filter(branch__id=request.user.branch_id)
                elif request.user.user_type == 'Regular':
                    form = leave_forms.RegularApplicationForm()
                form.fields['work_handover'].queryset =employee_models.Employees.objects.filter(branch__id=request.user.branch_id)
        
                context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list,}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list,}
            return render(request, 'hr_app/leave_application/create.html', context)
        else:    
            context = {'form': form, 'user_permission_list':user_permission_list,}
            return render(request, 'hr_app/leave_application/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


def leave_balance(employee,to_date,from_date,year,type):
    # from_date=from_date.split('-')
    # to_date=to_date.split('-')
    # from_date = datetime(int(from_date[0]),int(from_date[1]),int(from_date[2])).date()
    # to_date = datetime(int(to_date[0]),int(to_date[1]),int(to_date[2])).date()
    application_leave=(to_date-from_date).days
    employee=employee_models.Employees.objects.get(id=employee)
    
    total_leave=leave_models.LeaveAllocations.objects.get(designation__id=employee.designation.id,leave_type=type,year=year,)
    spent_leave=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year,leave_type=type).aggregate(Sum('allocated_day'))
    total_leave= total_leave.allocated
    spent_leave=spent_leave['allocated_day__sum']
    # except:
    #     total_leave=0
    #     spent_leave=0
    if spent_leave is None: 
        spent_leave=0  
    balance= total_leave-spent_leave
    return balance

def leave_application_update_view(request,pk):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leave_aplication_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        leave_application_list = leave_models.LeaveAplications.objects.get(id=pk)
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = leave_forms.SuperUserApplicationUpdateForm(request.POST,instance = leave_application_list)

                if form.is_valid():
                    # employee=form.cleaned_data['employee']
                    # leave_type=form.cleaned_data['leave_type']
                    # year=form.cleaned_data['from_date'].strftime("%Y")
                    from_date=form.cleaned_data['from_date']
                    to_date=form.cleaned_data['to_date']
                    # department=form.cleaned_data['department']
                    # designation=form.cleaned_data['designation']
                    # branch=form.cleaned_data['branch']
                    # reason=form.cleaned_data['reason']
                    if from_date > to_date:
                        messages.error(request, 'Please from date greater than to date!!')
                        return HttpResponseRedirect(reverse('leave-apalications'))
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave application updated !!')
                    return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = leave_forms.MotherUserApplicationForm(request.POST,instance = leave_application_list)

                if form.is_valid():
                    # employee=form.cleaned_data['employee']
                    # leave_type=form.cleaned_data['leave_type']
                    # year=form.cleaned_data['from_date'].strftime("%Y")
                    from_date=form.cleaned_data['from_date']
                    to_date=form.cleaned_data['to_date']
                    # department=form.cleaned_data['department']
                    # designation=form.cleaned_data['designation']
                    # branch=form.cleaned_data['branch']
                    # reason=form.cleaned_data['reason']
                    if from_date > to_date:
                        messages.error(request, 'Please from date greater than to date!!')
                        return HttpResponseRedirect(reverse('leave-apalications'))
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave application updated !')
                    return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = leave_forms.SisterUserApplicationForm(request.POST,instance = leave_application_list)

                if form.is_valid():
                    # employee=form.cleaned_data['employee']
                    # leave_type=form.cleaned_data['leave_type']
                    # year=form.cleaned_data['from_date'].strftime("%Y")
                    from_date=form.cleaned_data['from_date']
                    to_date=form.cleaned_data['to_date']
                    # department=form.cleaned_data['department']
                    # designation=form.cleaned_data['designation']
                    # branch=form.cleaned_data['branch']
                    # reason=form.cleaned_data['reason']
                    if from_date > to_date:
                        messages.error(request, 'Please from date greater than to date!!')
                        return HttpResponseRedirect(reverse('leave-apalications'))
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave application updated !')
                    return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                if request.user.user_type == 'Branch':
                    form = leave_forms.ApplicationForm(request.POST,instance = leave_application_list)
                elif request.user.user_type == 'Regular':
                    form = leave_forms.RegularApplicationForm(request.POST,instance = leave_application_list)
                if form.is_valid():
                    if request.user.user_type == 'Branch':
                        employee=form.cleaned_data['employee']
                        print(employee)
                    elif request.user.user_type == 'Regular': 
                        employee=employee_models.Employees.objects.get(user__id=request.user.id)   
                 
                    form_year=form.cleaned_data['from_date'].strftime("%Y")
                    to_year=form.cleaned_data['to_date'].strftime("%Y")
                    if form_year == to_year:
                        year=form.cleaned_data['from_date'].strftime("%Y")
                        from_date=form.cleaned_data['from_date']
                        to_date=form.cleaned_data['to_date']
                        if from_date > to_date:
                            messages.error(request, 'Please from date greater than to date!!')
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        leave_type=form.cleaned_data['leave_type']
                        if leave_type=='CL' or leave_type=='ML' or leave_type=='SL' or leave_type=='UL' or leave_type=='OL':
                            total_leave=(to_date-from_date).days+1
                            print('total_leave',total_leave)
                            if request.user.user_type == 'Branch':
                                balance=leave_balance(int(form.cleaned_data['employee'].id),form.cleaned_data['to_date'],form.cleaned_data['from_date'],year,leave_type)
                            elif request.user.user_type == 'Regular':
                                balance=leave_balance(int(employee.id),form.cleaned_data['to_date'],form.cleaned_data['from_date'],year,leave_type)
                                print(balance)
                            approver=employee.leave_approver
                            print('approver',approver)
                            print('balance',balance)
                            leave_application = form.save(commit=False)
                            if balance>0 and balance >= total_leave:
                                post = form.save(commit=False)
                                post.save()
                                messages.success(request, 'Leave application updated !')
                                return HttpResponseRedirect(reverse('leave-apalications'))
                            else:
                                messages.error(request, "Limit exceeded or you don't  have leave approver ")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                    else:
                        messages.error(request, " only Same Year Leave Apalication Accepted ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            
        else:
            if request.user.is_superuser==True:
                form = leave_forms.SuperUserApplicationUpdateForm(instance = leave_application_list)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=leave_application_list.mother_organization.id)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=leave_application_list.sister_organization.id)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=leave_application_list.branch.id)
                form.fields['work_handover'].queryset = employee_models.Employees.objects.filter(branch__id=leave_application_list.branch.id)
                context = {'form': form, 'user_permission_list':user_permission_list,}
            elif request.user.user_type=='Mother_Organization_admin':
                form = leave_forms.MotherUserApplicationForm(instance = leave_application_list)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=leave_application_list.sister_organization.id)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=leave_application_list.branch.id)
                form.fields['work_handover'].queryset = employee_models.Employees.objects.filter(branch__id=leave_application_list.branch.id)
                context = {'form': form, 'user_permission_list':user_permission_list,}
            elif request.user.user_type=='Sister_Organization_admin':
                form = leave_forms.SisterUserApplicationForm(instance =leave_application_list)
                form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=leave_application_list.branch.id)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=leave_application_list.sister_organization.id)
                form.fields['work_handover'].queryset = employee_models.Employees.objects.filter(branch__id=leave_application_list.branch.id)
                context = {'form': form, 'user_permission_list':user_permission_list,}
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                notification=global_function.notifications(request)
                # form = leave_forms.ApplicationForm(instance = leave_application_list)
                if request.user.user_type == 'Branch':
                    form = leave_forms.ApplicationForm(instance = leave_application_list)
                    form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=leave_application_list.branch.id)
                elif request.user.user_type == 'Regular':
                    form = leave_forms.RegularApplicationForm(instance = leave_application_list)
                context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list,}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list,}   
            return render(request,'hr_app/leave_application/update.html',context) 
        else:
            context={
                'form':form,
                'user_permission_list':user_permission_list,
            }
            return render(request,'hr_app/leave_application/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})




@login_required 
def leave_application_index_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leave_aplication_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.is_superuser == True:
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    leave_application= leave_models.LeaveAplications.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    context = {
                        'leave_application':leave_application,
                        'form': form,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request,'hr_app/leave_application/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                leave_application= leave_models.LeaveAplications.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator( leave_application, 100)
                try:
                    leave_application = paginator.page(page)
                except PageNotAnInteger:
                    leave_application = paginator.page(1)
                except EmptyPage:
                    leave_application = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'leave_application':leave_application,
                    'user_permission_list':user_permission_list,
                }
            return render(request,'hr_app/leave_application/index.html',context)
        
        elif request.user.user_type=='Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id =request.user.mother_organization
                    print(mother_organization_id)
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    leave_application= leave_models.LeaveAplications.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id)
                    context = {
                        'leave_application':leave_application,
                        'form': form,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request,'hr_app/leave_application/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                leave_application= leave_models.LeaveAplications.objects.filter(mother_organization__id = request.user.mother_organization.id)
                page = request.GET.get('page', 1)
                paginator = Paginator( leave_application, 100)
                try:
                    leave_application = paginator.page(page)
                except PageNotAnInteger:
                    leave_application = paginator.page(1)
                except EmptyPage:
                    leave_application = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'leave_application':leave_application,
                    'user_permission_list':user_permission_list,
                }
            return render(request,'hr_app/leave_application/index.html',context)
        elif request.user.user_type=='Sister_Organization_admin':

            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id =request.user.mother_organization
                    sister_organization_id = request.user.sister_organization
                    branch_id = form.cleaned_data['branch']

                    leave_application= leave_models.LeaveAplications.objects.filter(mother_organization_id = mother_organization_id,sister_organization_id = sister_organization_id,branch_id=branch_id)


                    context = {
                        'leave_application':leave_application,
                        'form': form,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request,'hr_app/leave_application/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset=branch_models.Branches.objects.filter(mother_organization__id = request.user.mother_organization_id,sister_organization__id = request.user.sister_organization_id,)
                leave_application= leave_models.LeaveAplications.objects.filter(mother_organization__id = request.user.mother_organization.id,sister_organization__id =request.user.sister_organization.id)
                page = request.GET.get('page', 1)
                paginator = Paginator( leave_application, 100)
                try:
                    leave_application = paginator.page(page)
                except PageNotAnInteger:
                    leave_application = paginator.page(1)
                except EmptyPage:
                    leave_application = paginator.page(paginator.num_pages)
                context={
                    'form': form,
                    'user_permission_list':user_permission_list,
                    'leave_application':leave_application,
                }
            return render(request,'hr_app/leave_application/index.html',context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            mother_organization_id = request.user.mother_organization
            sister_organization_id = request.user.sister_organization
            branch_id = request.user.branch
            # print('kjdvkj',branch_id)
            notification=global_function.notifications(request)
            filter_form=leave_forms.LeaveApplicationStatusManageForm(data=request.POST or None)
            status='Approved'
            if filter_form.is_valid():
                status=filter_form.cleaned_data['action']
            if request.user.user_type == 'Branch' :
                if status =='Pending':
                    leave_application= leave_models.LeaveAplications.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,status=status)|leave_models.LeaveAplications.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,status='date_expired')
                else:
                    leave_application= leave_models.LeaveAplications.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,status=status)
            elif request.user.user_type == 'Regular':
                employee=employee_models.Employees.objects.get(user__id=request.user.id)
                # print(employee)
                # print('ddj',status)
                if status =='Pending':
                    leave_application= leave_models.LeaveAplications.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,employee__id=employee.id,status=status)|leave_models.LeaveAplications.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,employee__id=employee.id,status='date_expired')
                else:
                    leave_application= leave_models.LeaveAplications.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,employee__id=employee.id,status=status)
                # print(leave_application)

            page = request.GET.get('page', 1)
            paginator = Paginator( leave_application, 100)
            try:
                leave_application = paginator.page(page)
            except PageNotAnInteger:
                leave_application = paginator.page(1)
            except EmptyPage:
                leave_application = paginator.page(paginator.num_pages)
            context = {
                'leave_application':leave_application,
                'notification':notification,
                'user_permission_list':user_permission_list,
                'filter_form':filter_form,
                
            }
            return render(request,'hr_app/leave_application/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



def leave_application_delete_view(request,pk):

    user_permission_list = permission_function.has_permissions(request)
    if 'leave_aplication_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        selected_leave_application = get_object_or_404(leave_models.LeaveAplications, id = pk)
        selected_leave_application.delete()
        messages.success(request, 'Leave application deleted !!')
        return HttpResponseRedirect(reverse('leave-apalications'))
    
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})




# def search_leave_application_view(request):
#     leave_application = request.GET.get('leave_application', '')
#     appllication_list = leave_models.LeaveAplications.objects.all()

#     if request.user.is_superuser:
#         appllication_list = appllication_list.filter(
#             status__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__department__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             allocated_day__icontains=leave_application
#         ) | appllication_list.filter(
#             work_handover__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__employee_code__icontains=leave_application
#         )
    
#     elif request.user.user_type == 'Mother_Organization_admin':
#         appllication_list = appllication_list.filter(
#             mother_organization=request.user.mother_organization
#         ).filter(
#             status__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__department__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             allocated_day__icontains=leave_application
#         ) | appllication_list.filter(
#             work_handover__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__employee_code__icontains=leave_application
#         )

#     elif request.user.user_type == 'Sister_Organization_admin':
#         appllication_list = appllication_list.filter(
#             mother_organization=request.user.mother_organization,
#             sister_organization=request.user.sister_organization
#         ).filter(
#             status__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__department__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             allocated_day__icontains=leave_application
#         ) | appllication_list.filter(
#             work_handover__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__employee_code__icontains=leave_application
#         )

#     elif request.user.user_type in ['Branch', 'Regular']:
#         appllication_list = appllication_list.filter(
#             mother_organization=request.user.mother_organization,
#             sister_organization=request.user.sister_organization,
#             branch=request.user.branch
#         ).filter(
#             status__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__department__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             allocated_day__icontains=leave_application
#         ) | appllication_list.filter(
#             work_handover__name_en__icontains=leave_application
#         ) | appllication_list.filter(
#             employee__employee_code__icontains=leave_application
#         )

#     # **Disable Pagination if Search Query Exists**
#     if not leave_application:
#         paginator = Paginator(appllication_list, 100)  # Show 10 items per page
#         page_number = request.GET.get('page')
#         appllication_list = paginator.get_page(page_number)

#     return render(request, 'hr_app/leave_application/search.html', {'appllication_list': appllication_list})
def search_leave_application_view(request):
    if request.user.is_superuser == True:
        leave_application= request.GET.get('leave_application')
        appllication_list =leave_models.LeaveAplications.objects.filter(status__icontains=leave_application)|leave_models.LeaveAplications.objects.filter(employee__name_en__icontains=leave_application)|leave_models.LeaveAplications.objects.filter(employee__department__name_en__icontains=leave_application)|leave_models.LeaveAplications.objects.filter(allocated_day__icontains=leave_application)|leave_models.LeaveAplications.objects.filter(work_handover__name_en__icontains=leave_application)|leave_models.LeaveAplications.objects.filter(employee__employee_code__icontains=leave_application)
        print('appllication_list',appllication_list)
    elif request.user.user_type == 'Mother_Organization_admin':
        leave_application= request.GET.get('leave_application')
        appllication_list =leave_models.LeaveAplications.objects.filter(status__icontains=leave_application,mother_organization=request.user.mother_organization)|leave_models.LeaveAplications.objects.filter(employee__name_en__icontains=leave_application,mother_organization=request.user.mother_organization)|leave_models.LeaveAplications.objects.filter(employee__department__name_en__icontains=leave_application,mother_organization=request.user.mother_organization)|leave_models.LeaveAplications.objects.filter(allocated_day__icontains=leave_application,mother_organization=request.user.mother_organization)|leave_models.LeaveAplications.objects.filter(work_handover__name_en__icontains=leave_application,mother_organization=request.user.mother_organization)|leave_models.LeaveAplications.objects.filter(employee__employee_code__icontains=leave_application,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        leave_application= request.GET.get('leave_application')
        appllication_list =leave_models.LeaveAplications.objects.filter(status__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAplications.objects.filter(employee__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAplications.objects.filter(employee__department__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAplications.objects.filter(allocated_day__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAplications.objects.filter(work_handover__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAplications.objects.filter(employee__employee_code__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        leave_application= request.GET.get('leave_application')
        appllication_list =leave_models.LeaveAplications.objects.filter(status__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAplications.objects.filter(employee__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAplications.objects.filter(employee__department__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAplications.objects.filter(allocated_day__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAplications.objects.filter(work_handover__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAplications.objects.filter(employee__employee_code__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    
    return render(request, 'hr_app/leave_application/search.html', {'appllication_list':appllication_list })


def search_leave_allocation_view(request):
    if request.user.is_superuser == True:
        leave_allocation= request.GET.get('leave_allocation')
        allocation_list =leave_models.LeaveAllocations.objects.filter(leave_type__icontains=leave_allocation)|leave_models.LeaveAllocations.objects.filter(department__name_en__icontains=leave_allocation)|leave_models.LeaveAllocations.objects.filter(designation__name_en__icontains=leave_allocation)|leave_models.LeaveAllocations.objects.filter(allocated__icontains=leave_allocation)|leave_models.LeaveAllocations.objects.filter(year__icontains=leave_allocation)
    elif request.user.user_type == 'Mother_Organization_admin':
        leave_allocation= request.GET.get('leave_allocation')
        allocation_list =leave_models.LeaveAllocations.objects.filter(leave_type__icontains=leave_allocation,mother_organization=request.user.mother_organization)|leave_models.LeaveAllocations.objects.filter(department__name_en__icontains=leave_allocation,mother_organization=request.user.mother_organization)|leave_models.LeaveAllocations.objects.filter(designation__name_en__icontains=leave_allocation,mother_organization=request.user.mother_organization)|leave_models.LeaveAllocations.objects.filter(allocated__icontains=leave_allocation,mother_organization=request.user.mother_organization)|leave_models.LeaveAllocations.objects.filter(year__icontains=leave_allocation,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        leave_allocation= request.GET.get('leave_allocation')
        allocation_list =leave_models.LeaveAllocations.objects.filter(leave_type__icontains=leave_allocation,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAllocations.objects.filter(department__name_en__icontains=leave_allocation,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAllocations.objects.filter(designation__name_en__icontains=leave_allocation,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAllocations.objects.filter(allocated__icontains=leave_allocation,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAllocations.objects.filter(year__icontains=leave_allocation,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        leave_allocation= request.GET.get('leave_allocation')
        allocation_list =leave_models.LeaveAllocations.objects.filter(leave_type__icontains=leave_allocation,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAllocations.objects.filter(department__name_en__icontains=leave_allocation,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAllocations.objects.filter(designation__name_en__icontains=leave_allocation,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAllocations.objects.filter(allocated__icontains=leave_allocation,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAllocations.objects.filter(year__icontains=leave_allocation,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'hr_app/leave_allocation/search.html', {'allocation_list':allocation_list })

@login_required
def Eran_Leavecreate_view(request):
    user_permission_list = has_permissions(request)
    if 'department_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = leave_forms.BranchAdminCreateEranLeaveForms()
            notification=global_function.notifications(request)
            form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch_id)
            if request.method == 'POST':
                form = leave_forms.BranchAdminCreateEranLeaveForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization.id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Eran Leave Create!!')
                    return redirect('eranleave-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/EranLeave/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            form = leave_forms.SisterUserEranLeaveForms()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = leave_forms.SisterUserEranLeaveForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Eran Leave Create!!')
                    return redirect('eranleave-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/EranLeave/create.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            form = leave_forms.MotherUserEranLeaveForms()
            notification=global_function.notifications(request)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = leave_forms.MotherUserEranLeaveForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Eran Leave Create!!')
                    return redirect('eranleave-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/EranLeave/create.html', context)

        if request.user.is_superuser == True:
            form = leave_forms.SuperUserEranLeaveForms()
            if request.method == 'POST':
                form = leave_forms.SuperUserEranLeaveForms(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Eran Leave Create!!')
                    return redirect('eranleave-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/EranLeave/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def Eran_Leave_index_view(request):

    user_permission_list = has_permissions(request)
    if 'department_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            EranLeave_list = leave_models.EranLeave.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(EranLeave_list, 100)
            try:
                EranLeave = paginator.page(page)
            except PageNotAnInteger:
                EranLeave = paginator.page(1)
            except EmptyPage:
                EranLeave = paginator.page(paginator.num_pages)
            context = {
                'EranLeave':EranLeave,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'hr_app/EranLeave/index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    EranLeave_list = leave_models.EranLeave.objects.filter(branch__id = branch_id.id)
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    context = {
                        'EranLeave':EranLeave_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'hr_app/EranLeave/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                EranLeave_list = leave_models.EranLeave.objects.filter(sister_organization=request.user.sister_organization)
                page = request.GET.get('page', 1)
                paginator = Paginator(EranLeave_list, 100)
                try:
                    EranLeave = paginator.page(page)
                except PageNotAnInteger:
                    EranLeave = paginator.page(1)
                except EmptyPage:
                    EranLeave= paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'EranLeave':EranLeave,
                'notification':notification,
            }
            return render(request,'hr_app/EranLeave/index.html',context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    EranLeave_list = leave_models.EranLeave.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    context = {
                        'EranLeave':EranLeave_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'hr_app/EranLeave/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                EranLeave_list = leave_models.EranLeave.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator(EranLeave_list, 100)
                try:
                    EranLeave = paginator.page(page)
                except PageNotAnInteger:
                    EranLeave = paginator.page(1)
                except EmptyPage:
                    EranLeave = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'EranLeave':EranLeave,
                'notification':notification,
            }
            return render(request,'hr_app/EranLeave/index.html',context)



        if request.user.is_superuser == True:
            if request.method == 'POST':
                print('S')
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    EranLeave_list = leave_models.EranLeave.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    
                    context = {
                        'EranLeave':EranLeave_list,
                        'form': form
                    }
                    return render(request,'hr_app/EranLeave/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                EranLeave_list = leave_models.EranLeave.objects.all()
                print('EranLeave_list',EranLeave_list)
                page = request.GET.get('page', 1)
                paginator = Paginator(EranLeave_list, 100)
                try:
                    EranLeave = paginator.page(page)
                except PageNotAnInteger:
                    EranLeave = paginator.page(1)
                except EmptyPage:
                    EranLeave = paginator.page(paginator.num_pages)
                
            context = {
                'form': form,
                'EranLeave':EranLeave_list,
                
            }
            return render(request,'hr_app/EranLeave/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def Eran_Leave_update_view(request, id):
    
    user_permission_list = has_permissions(request)
    if 'department_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:
            get_EranLeave = leave_models.EranLeave.objects.get(id=id)
            form = leave_forms.SuperUserUpdateEranLeaveForms(instance=get_EranLeave)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_EranLeave.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_EranLeave.sister_organization.id)
            if request.method == 'POST':
                form = leave_forms.SuperUserUpdateEranLeaveForms(request.POST, instance=get_EranLeave)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Eran Leave Update!!!!')
                    return redirect('eranleave-index')
            context = {
                'form': form
            }
            return render(request, 'hr_app/EranLeave/update.html', context)

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            get_EranLeave = leave_models.EranLeave.objects.get(id=id)
            notification=global_function.notifications(request)
            form = leave_forms.BranchAdminCreateEranLeaveForms(instance=get_EranLeave)
            if request.method == 'POST':
                form = leave_forms.BranchAdminCreateEranLeaveForms(request.POST, instance=get_EranLeave)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Eran Leave Update!!')
                    return redirect('eranleave-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'hr_app/EranLeave/update.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            get_EranLeave = leave_models.EranLeave.objects.get(id=id)
            notification=global_function.notifications(request)
            form = leave_forms.SisterUserUpdateEranLeaveForms(instance=get_EranLeave)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = leave_forms.SisterUserUpdateEranLeaveForms(request.POST, instance=get_EranLeave)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Eran Leave Update!!!!')
                    return redirect('eranleave-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'hr_app/EranLeave/update.html', context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            get_EranLeave = leave_models.EranLeave.objects.get(id=id)
            notification=global_function.notifications(request)
            form = leave_forms.MotherUserUpdateEranLeaveForms(instance=get_EranLeave)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_EranLeave.sister_organization.id).order_by('name_en')
            if request.method == 'POST':
                form = leave_forms.MotherUserUpdateEranLeaveForms(request.POST, instance=get_EranLeave)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Eran Leave Update!!!!')
                    return redirect('eranleave-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'hr_app/EranLeave/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


@login_required
def Eran_Leave_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'department_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_Eran_Leave = get_object_or_404(leave_models.EranLeave, id = pk)   
            selected_Eran_Leave.delete()
            messages.success(request, 'Eran Leave Deleted is')
            return redirect('eranleave-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('eranleave-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


def leave_print_view(request):

    if request.user.user_type == 'Mother_Organization_admin':
        notification=global_function.notifications(request)
        search_form = report_forms.MotherAdminSingleEmployeeWiseForms()
        search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        year_wise_form = report_forms.OnlyYearWiseForm()
        
    elif request.user.user_type == 'Sister_Organization_admin':
        notification=global_function.notifications(request)
        search_form = report_forms.SisterAdminSingleEmployeeWiseForms()
        search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
        year_wise_form = report_forms.OnlyYearWiseForm()
        
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        notification=global_function.notifications(request)
        search_form = report_forms.BranchAdminSingleEmployeeWiseForms()
        search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
        search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
        year_wise_form = report_forms.OnlyYearWiseForm()
        
    elif request.user.is_superuser == True:
        notification=global_function.notifications(request)
        search_form = report_forms.SuperUserSearchSingleEmployeeWiseForms()
        year_wise_form = report_forms.OnlyYearWiseForm()
        
    if request.method == 'POST':

        if request.user.user_type == 'Mother_Organization_admin':
            search_form = report_forms.MotherAdminSingleEmployeeWiseForms(request.POST)
            search_form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            year_wise_form = report_forms.OnlyYearWiseForm(request.POST)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            search_form = report_forms.SisterAdminSingleEmployeeWiseForms(request.POST)
            search_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            year_wise_form = report_forms.OnlyYearWiseForm(request.POST)
            
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            search_form = report_forms.BranchAdminSingleEmployeeWiseForms(request.POST)
            search_form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id)
            search_form.fields['department'].queryset = department_models.Departments.objects.filter(branch__id =request.user.branch.id)
            year_wise_form = report_forms.OnlyYearWiseForm(request.POST)
            
        elif request.user.is_superuser == True:
            search_form = report_forms.SuperUserSearchSingleEmployeeWiseForms(request.POST)
            year_wise_form = report_forms.OnlyYearWiseForm(request.POST)
            
        if year_wise_form.is_valid() and search_form.is_valid():
            if request.user.is_superuser == True or request.user.user_type == 'Mother_Organization_admin':
                sister_organization = search_form.cleaned_data['sister_organization']
                branch = search_form.cleaned_data['branch']
            elif request.user.user_type == 'Sister_Organization_admin':
                sister_organization = sister_organization_models.SisterOrganizations.objects.get(id =request.user.sister_organization_id)
                branch = search_form.cleaned_data['branch']
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                branch = branch_models.Branches.objects.get(id =request.user.branch.id)
                sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization.id)
            employee = search_form.cleaned_data['employee']
            year = int(year_wise_form.cleaned_data['year'])
            now = datetime.now()
            print_date=now.strftime("%Y-%m-%d")
            el_balance=None
            current_year_balanc=el_payment_models.ELPayment.objects.filter(employee__id=employee.id,year=year)

            previus_year_balnce=el_payment_models.ELPayment.objects.filter(employee__id=employee.id,year=year-1)
            if previus_year_balnce:
                el_balance=previus_year_balnce
            if current_year_balanc:
                el_balance=current_year_balanc   
            if el_balance is None:
                balance_el=[]
                temp_el=[]
                temp_el.append('EL')
                temp_el.append(int(0))
                temp_el.append(year)
                spent_leave=leave_models.LeaveAplications.objects.filter(status='Approved',leave_type='EL',to_date__year=year,employee=employee).aggregate(Sum('allocated_day'))
                spent_leave=spent_leave['allocated_day__sum']
                print('spent_leave',spent_leave)
                if spent_leave is None: 
                    spent_leave=0 
                temp_el.append(spent_leave)
                balance=0-spent_leave
                temp_el.append(balance)
                balance_el.append(temp_el)
            elif el_balance:
                balance_el=[]
                for item in el_balance:
                    temp_el=[]
                    temp_el.append('EL')
                    temp_el.append(item.balance_el)
                    temp_el.append(item.year)
                    spent_leave=leave_models.LeaveAplications.objects.filter(status='Approved',leave_type='EL',to_date__year=year,employee=employee).aggregate(Sum('allocated_day'))
                    spent_leave=spent_leave['allocated_day__sum']
                    print('spent_leave',spent_leave)
                    if spent_leave is None: 
                        spent_leave=0  
                    temp_el.append(spent_leave)
                    balance=item.balance_el-spent_leave
                    temp_el.append(balance)
                    balance_el.append(temp_el)
            total_leave=leave_models.LeaveAllocations.objects.filter(designation=employee.designation,year=year)
            leave_balance=[]
            for item in total_leave:
                temp=[]
                leave_type=item.leave_type
                temp.append(leave_type)
                total_leave=item.allocated
                temp.append(total_leave)
                year=item.year
                temp.append(year)
                spent_leave=leave_models.LeaveAplications.objects.filter(status='Approved',leave_type=item.leave_type,to_date__year=item.year,employee=employee).aggregate(Sum('allocated_day'))
                spent_leave=spent_leave['allocated_day__sum']

                if spent_leave is None: 
                    spent_leave=0  
                temp.append(spent_leave)
                balance=total_leave-spent_leave
                temp.append(balance)
                leave_balance.append(temp)
            context={
                'leave_application':employee,
                'leave_balance':leave_balance,
                'print_date':print_date,
                'balance_el':balance_el,
                'year':year,
                'spent_leave':spent_leave,
                'year_wise_form': year_wise_form,
                'search_form': search_form,
                'notification':notification,
            }
            return render(request, 'hr_app/leave_application/application_print.html',context)
    context={
        'year_wise_form': year_wise_form,
        'search_form': search_form,
        'notification':notification,
    }
    return render(request, 'hr_app/leave_application/application_print.html',context)



def superuser_bulk_leave_index(request):
    if request.user.is_superuser == True:
        form=leave_forms.SuperUserLeaveSearchForm()
        if request.method == 'POST':
            form=leave_forms.SuperUserLeaveSearchForm(request.POST)
            if form.is_valid():
                branch = form.cleaned_data['branch']
                leave_type = form.cleaned_data['leave_type']
                from_date = form.cleaned_data['from_date']
                to_date = form.cleaned_data['to_date']
                leave_application=leave_models.LeaveAplications.objects.filter(branch=branch,from_date=from_date,to_date=to_date,leave_type=leave_type)
                context={
                    'form':form,
                    'leave_application':leave_application
                }
                return render(request, 'hr_app/leave_application/delete_index.html',context)
        context={
            'form':form
        }
        return render(request, 'hr_app/leave_application/delete_index.html',context)


@login_required
def salary_sheet_delete_view(request):
    user_permission_list = has_permissions(request)
    if 'salary_sheet_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        try:
            leave_aplication = request.POST.getlist('delete_leave')
            for leave in leave_aplication:
                selected_leave = get_object_or_404(leave_models.LeaveAplications, id = int(leave))
 
                selected_leave.delete()
            messages.success(request, 'Bulk Leave is Deleted')
            return redirect('leave-bulk-delete')
        except ValueError:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('leave-bulk-delete'))
    else:
        return render(request, 'permission_app/permission_denied/index.html')