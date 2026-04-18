from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models
from hr_app.models import department_models,leave_models,employee_models,designation_models
from hr_app.forms import department_forms, global_forms,leave_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from datetime import datetime
from django.db.models import Sum
from buyer_app.views.hr_app import global_function
from permission_app.views import permission_function

@login_required    
def leave_allocation_create_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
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
                    leave_type=form.cleaned_data['leave_type']
                    if mother_organization is not None and  sister_organization is not None and branch is not None and department is not None and designation is not None:
                        from_date_obj = datetime(int(form.cleaned_data['year']),1,1).date()
                        to_date_obj = datetime(int(form.cleaned_data['year']),12,31).date()
                        form.instance.from_date= from_date_obj
                        form.instance.to_date= to_date_obj
                        form.save()
                        messages.success(request, 'Success: levae allocation created!!')
                        return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
                        # return redirect('department-index')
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
                        return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
                        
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
                        return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
                        # return redirect('department-index')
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
                        return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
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
                        return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
                        # return redirect('department-index')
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
                        return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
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
                        return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
                        # return redirect('department-index')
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
                        return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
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
        context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list}
        return render(request, 'buyer_app/hr_app/leave_allocation/create.html', context)
    
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})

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
                    return render(request,'buyer_app/hr_app/leave_allocation/index.html',context)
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
            return render(request,'buyer_app/hr_app/leave_allocation/index.html',context)
        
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
                    return render(request,'buyer_app/hr_app/leave_allocation/index.html',context)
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
            return render(request,'buyer_app/hr_app/leave_allocation/index.html',context)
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
                    return render(request,'buyer_app/hr_app/leave_allocation/index.html',context)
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
            return render(request,'buyer_app/hr_app/leave_allocation/index.html',context)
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
            return render(request,'buyer_app/hr_app/leave_allocation/index.html',context)
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})
        

    


   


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
                    return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = leave_forms.MotherUserLeaveAllocationsForm(request.POST,instance = leave_allocation_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave allocation updated !!')
                    return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = leave_forms.SisterUserLeaveAllocationsUpdateForm(request.POST,instance = leave_allocation_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave allocation updated !!')
                    return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                form = leave_forms.LeaveAllocationsForm(request.POST,instance = leave_allocation_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave allocation updated !!')
                    return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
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
            return render(request,'buyer_app/hr_app/leave_allocation/update.html',context)
        else:        
            context={
                'form':form,
                'user_permission_list':user_permission_list,
            }
            return render(request,'buyer_app/hr_app/leave_allocation/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})

def leave_allocation_delete_view(request,pk):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leave_allocation_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        selected_leave_allocation = get_object_or_404(leave_models.LeaveAllocations, id = pk)
        selected_leave_allocation.delete()
        messages.success(request, 'Leave allocation deleted !!')
        return HttpResponseRedirect(reverse('leave-allocation-index-buyer'))
        #return redirect('leave-allocation-index')
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})
    

@login_required    
def leave_application_create_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'leave_aplication_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.method == "POST":
            if request.user.is_superuser==True:
                form = leave_forms.SuperUserApplicationForm(request.POST)
                if form.is_valid():
                    employee=form.cleaned_data['employee']
                    leave_type=form.cleaned_data['leave_type']
                    year=form.cleaned_data['from_date'].strftime("%Y")
                    from_date=form.cleaned_data['from_date']
                    to_date=form.cleaned_data['to_date']
                    leave_type=form.cleaned_data['leave_type']
                    if leave_type=='EL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)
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
                            messages.error(request, "Your Leave Alrady Approved !!")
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
                        if all_earn_leave>spent_leave and approver is not None and apply_total_day<=all_earn_leave:
                            leave_application.approver=approver
                            leave_application.application_user=request.user
                            leave_application.save()
                            messages.success(request, 'Success: levae Application created!!')
                        else:
                            messages.error(request, "Limit exceeded or you don't  have leave approver ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                                
                    elif leave_type=='CL' or leave_type=='ML' or leave_type=='SL' or leave_type=='UL' or leave_type=='OL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)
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
                            messages.error(request, "Your Leave Alrady Approved !!")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        total_leave=(to_date-from_date).days+1
                        balance=leave_balance(int(form.cleaned_data['employee'].id),form.cleaned_data['to_date'],form.cleaned_data['from_date'],year,leave_type)
                        approver=employee.leave_approver
                        leave_application = form.save(commit=False)
                        if approver is not None and balance>0 and balance >= total_leave:
                            leave_application.approver=approver
                            leave_application.application_user=request.user
                            leave_application.save()
                            messages.success(request, 'Success: levae Application created!!')
                        else:
                            messages.error(request, "Limit exceeded or you don't  have leave approver ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = leave_forms.MotherUserApplicationForm(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')

                if form.is_valid():
                    employee=form.cleaned_data['employee']
                    leave_type=form.cleaned_data['leave_type']
                    year=form.cleaned_data['from_date'].strftime("%Y")
                    from_date=form.cleaned_data['from_date']
                    to_date=form.cleaned_data['to_date']
                    leave_type=form.cleaned_data['leave_type']
                    if leave_type=='EL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)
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
                            messages.error(request, "Your Leave Alrady Approved !!")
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
                        if all_earn_leave>spent_leave and approver is not None and apply_total_day<=all_earn_leave:
                            leave_application.approver=approver
                            leave_application.application_user=request.user
                            leave_application.mother_organization=request.user.mother_organization
                            leave_application.save()
                            messages.success(request, 'Success: levae Application created!!')
                        else:
                            messages.error(request, "Limit exceeded or you don't  have leave approver ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                                
                    elif leave_type=='CL' or leave_type=='ML' or leave_type=='SL' or leave_type=='UL' or leave_type=='OL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)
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
                            messages.error(request, "Your Leave Alrady Approved !!")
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
                            messages.success(request, 'Success: levae Application created!!')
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
                    print(branch)
                    if leave_type=='EL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)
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
                            messages.error(request, "Your Leave Alrady Approved !!")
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
                        if all_earn_leave>spent_leave and approver is not None and apply_total_day<=all_earn_leave:
                            leave_application.approver=approver
                            leave_application.application_user=request.user
                            leave_application.mother_organization=request.user.mother_organization
                            leave_application.sister_organization=request.user.sister_organization
                            leave_application.save()
                            messages.success(request, 'Success: levae Application created!!')
                        else:
                            messages.error(request, "Limit exceeded or you don't  have leave approver ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                                
                    elif leave_type=='CL' or leave_type=='ML' or leave_type=='SL' or leave_type=='UL' or leave_type=='OL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)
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
                            messages.error(request, "Your Leave Alrady Approved !!")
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
                            messages.success(request, 'Success: levae Application created!!')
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
                    leave_type=form.cleaned_data['leave_type']
                    year=form.cleaned_data['from_date'].strftime("%Y")
                    from_date=form.cleaned_data['from_date']
                    to_date=form.cleaned_data['to_date']
                    leave_type=form.cleaned_data['leave_type']
                    if leave_type=='EL':
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)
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
                            messages.error(request, "Your Leave Alrady Approved !!")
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
                        if all_earn_leave>spent_leave and approver is not None and apply_total_day<=all_earn_leave:
                            leave_application.approver=approver
                            leave_application.application_user=request.user
                            leave_application.mother_organization=request.user.mother_organization
                            leave_application.sister_organization=request.user.sister_organization
                            leave_application.branch=request.user.branch
                            leave_application.save()
                            messages.success(request, 'Success: levae Application created!!')
                        else:
                            messages.error(request, "Limit exceeded or you don't  have leave approver ")
                        return HttpResponseRedirect(reverse('leave-apalications'))
                                
                    elif leave_type=='CL' or leave_type=='ML' or leave_type=='SL' or leave_type=='UL' or leave_type=='OL':
                       
                        
                        application_check=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year)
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
                            messages.error(request, "Your Leave Alrady Approved !!")
                            return HttpResponseRedirect(reverse('leave-apalications'))
                        
                        # if application_check !=None:
                        #     messages.error(request, "Your Leave Alrady Approved !!")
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
                            messages.success(request, 'Success: levae Application created!!')
                        else:
                            messages.error(request, "Limit exceeded or you don't  have leave approver ")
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
            return render(request, 'buyer_app/hr_app/leave_application/create.html', context)
        else:    
            context = {'form': form, 'user_permission_list':user_permission_list,}
            return render(request, 'buyer_app/hr_app/leave_application/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})


def leave_balance(employee,to_date,from_date,year,type):
    # from_date=from_date.split('-')
    # to_date=to_date.split('-')
    # from_date = datetime(int(from_date[0]),int(from_date[1]),int(from_date[2])).date()
    # to_date = datetime(int(to_date[0]),int(to_date[1]),int(to_date[2])).date()
    application_leave=(to_date-from_date).days
    employee=employee_models.Employees.objects.get(id=employee)
    try:
        total_leave=leave_models.LeaveAllocations.objects.get(designation=employee.designation,leave_type=type,year=year,)
        spent_leave=leave_models.LeaveAplications.objects.filter(employee__id=employee.id,status='Approved',from_date__year=year,leave_type=type).aggregate(Sum('allocated_day'))
        total_leave= total_leave.allocated
        spent_leave=spent_leave['allocated_day__sum']
    except:
        total_leave=0
        spent_leave=0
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
                form = leave_forms.SuperUserApplicationForm(request.POST,instance = leave_application_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave application updated !!')
                    return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Mother_Organization_admin':
                form = leave_forms.MotherUserApplicationForm(request.POST,instance = leave_application_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave allocation updated !!')
                    return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            elif request.user.user_type=='Sister_Organization_admin':
                form = leave_forms.SisterUserApplicationForm(request.POST,instance = leave_application_list)

                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave allocation updated !!')
                    return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
                if request.user.user_type == 'Branch':
                    form = leave_forms.ApplicationForm(request.POST,instance = leave_application_list)
                elif request.user.user_type == 'Regular':
                    form = leave_forms.RegularApplicationForm(request.POST,instance = leave_application_list)
                if form.is_valid():
                    post = form.save(commit=False)
                    post.save()
                    messages.success(request, 'Leave allocation updated !!')
                    return HttpResponseRedirect(reverse('leave-apalications'))
                else:
                    print("form invalid")
            
        else:
            if request.user.is_superuser==True:
                form = leave_forms.SuperUserApplicationForm(instance = leave_application_list)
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
                elif request.user.user_type == 'Regular':
                    form = leave_forms.RegularApplicationForm(instance = leave_application_list)
                context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list,}
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            context = {'form': form,'notification':notification, 'user_permission_list':user_permission_list,}   
            return render(request,'buyer_app/hr_app/leave_application/update.html',context) 
        else:
            context={
                'form':form,
                'user_permission_list':user_permission_list,
            }
            return render(request,'buyer_app/hr_app/leave_application/update.html',context)
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})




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
                    return render(request,'buyer_app/hr_app/leave_application/index.html',context)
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
            return render(request,'buyer_app/hr_app/leave_application/index.html',context)
        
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
                    return render(request,'buyer_app/hr_app/leave_application/index.html',context)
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
            return render(request,'buyer_app/hr_app/leave_application/index.html',context)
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
                    return render(request,'buyer_app/hr_app/leave_application/index.html',context)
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
            return render(request,'buyer_app/hr_app/leave_application/index.html',context)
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
                leave_application= leave_models.LeaveAplications.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,status=status)
            elif request.user.user_type == 'Regular':
                employee=employee_models.Employees.objects.get(user__id=request.user.id)
                # print(employee)
                # print('ddj',status)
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
            return render(request,'buyer_app/hr_app/leave_application/index.html',context)
    
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})



def leave_application_delete_view(request,pk):

    user_permission_list = permission_function.has_permissions(request)
    if 'leave_aplication_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        selected_leave_application = get_object_or_404(leave_models.LeaveAplications, id = pk)
        selected_leave_application.delete()
        messages.success(request, 'Leave application deleted !!')
        return HttpResponseRedirect(reverse('leave-apalications'))
    
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})





def search_leave_application_view(request):
    if request.user.is_superuser == True:
        leave_application= request.GET.get('leave_application')
        appllication_list =leave_models.LeaveAplications.objects.filter(status__icontains=leave_application)|leave_models.LeaveAplications.objects.filter(employee__name_en__icontains=leave_application)|leave_models.LeaveAplications.objects.filter(employee__department__name_en__icontains=leave_application)|leave_models.LeaveAplications.objects.filter(allocated_day__icontains=leave_application)|leave_models.LeaveAplications.objects.filter(work_handover__name_en__icontains=leave_application)
    elif request.user.user_type == 'Mother_Organization_admin':
        leave_application= request.GET.get('leave_application')
        appllication_list =leave_models.LeaveAplications.objects.filter(status__icontains=leave_application,mother_organization=request.user.mother_organization)|leave_models.LeaveAplications.objects.filter(employee__name_en__icontains=leave_application,mother_organization=request.user.mother_organization)|leave_models.LeaveAplications.objects.filter(employee__department__name_en__icontains=leave_application,mother_organization=request.user.mother_organization)|leave_models.LeaveAplications.objects.filter(allocated_day__icontains=leave_application,mother_organization=request.user.mother_organization)|leave_models.LeaveAplications.objects.filter(work_handover__name_en__icontains=leave_application,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        leave_application= request.GET.get('leave_application')
        appllication_list =leave_models.LeaveAplications.objects.filter(status__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAplications.objects.filter(employee__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAplications.objects.filter(employee__department__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAplications.objects.filter(allocated_day__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|leave_models.LeaveAplications.objects.filter(work_handover__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        leave_application= request.GET.get('leave_application')
        appllication_list =leave_models.LeaveAplications.objects.filter(status__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAplications.objects.filter(employee__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAplications.objects.filter(employee__department__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAplications.objects.filter(allocated_day__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|leave_models.LeaveAplications.objects.filter(work_handover__name_en__icontains=leave_application,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    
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

