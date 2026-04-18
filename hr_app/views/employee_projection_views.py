from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import department_models,employee_projection_models
from ..forms import employee_projection_forms,global_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
from permission_app.views.permission_function import has_permissions



@login_required
def employee_projection_create_view(request):
    user_permission_list = has_permissions(request)
    if 'department_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = employee_projection_forms.BranchAdminCreaetProjectionForms()
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch_id = request.user.branch_id)
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = employee_projection_forms.BranchAdminCreaetProjectionForms(request.POST)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch_id = request.user.branch_id)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Employee Projection Create!!')
                    return redirect('employee-projection-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/projection/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            form = employee_projection_forms.SisterAdminCreaetProjectionForms()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = employee_projection_forms.SisterAdminCreaetProjectionForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Employee Projection Create!!')
                    return redirect('employee-projection-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/projection/create.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            form = employee_projection_forms.MotherAdminCreateProjectionForms()
            notification=global_function.notifications(request)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = employee_projection_forms.MotherAdminCreateProjectionForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Employee Projection Create!!')
                    return redirect('employee-projection-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/projection/create.html', context)

        if request.user.is_superuser == True:
            form = employee_projection_forms.SuperUserCreateProjectionForm()
            if request.method == 'POST':
                form = employee_projection_forms.SuperUserCreateProjectionForm(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Employee Projection Create!!')
                    return redirect('employee-projection-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list
            }
            return render(request, 'hr_app/projection/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

@login_required
def department__load_for_projection(request):
    branch_id = request.GET.get('branch')
    departments = department_models.Departments.objects.filter(branch__id=branch_id,projection_department__isnull=True).order_by('name_en')
    return render(request, 'hr_app/projection/load_department.html', {'departments': departments})




@login_required
def employee_projection_index_view(request):

    user_permission_list = has_permissions(request)
    if 'department_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            employee_projection = employee_projection_models.EmployeeProjection.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(employee_projection, 100)
            try:
                projections = paginator.page(page)
            except PageNotAnInteger:
                projections = paginator.page(1)
            except EmptyPage:
                projections = paginator.page(paginator.num_pages)
            context = {
                'employee_projection':projections,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'hr_app/projection/index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    employee_projection = employee_projection_models.EmployeeProjection.objects.filter(branch__id = branch_id.id)
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    context = {
                        'employee_projection':employee_projection,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'hr_app/projection/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                employee_projection = employee_projection_models.EmployeeProjection.objects.filter(sister_organization=request.user.sister_organization)
                page = request.GET.get('page', 1)
                paginator = Paginator(employee_projection, 100)
                try:
                    projections = paginator.page(page)
                except PageNotAnInteger:
                    projections = paginator.page(1)
                except EmptyPage:
                    projections = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'employee_projection':projections,
                'notification':notification,
            }
            return render(request,'hr_app/projection/index.html',context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    employee_projection = employee_projection_models.EmployeeProjection.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    context = {
                        'employee_projection':employee_projection,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'hr_app/projection/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                employee_projection = employee_projection_models.EmployeeProjection.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator(employee_projection, 100)
                try:
                    projections = paginator.page(page)
                except PageNotAnInteger:
                    projections = paginator.page(1)
                except EmptyPage:
                    projections = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'employee_projection':projections,
                'notification':notification,
            }
            return render(request,'hr_app/projection/index.html',context)



        if request.user.is_superuser == True:
            if request.method == 'POST':
                print('S')
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    employee_projection = employee_projection_models.EmployeeProjection.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    
                    context = {
                        'employee_projection':employee_projection,
                        'form': form
                    }
                    return render(request,'hr_app/projection/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                employee_projection = employee_projection_models.EmployeeProjection.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator(employee_projection, 100)
                try:
                    projections = paginator.page(page)
                except PageNotAnInteger:
                    projections = paginator.page(1)
                except EmptyPage:
                    projections = paginator.page(paginator.num_pages)
                
            context = {
                'form': form,
                'employee_projection':projections,
                
            }
            return render(request,'hr_app/projection/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})




@login_required
def employee_projection_update_view(request, id):
    
    user_permission_list = has_permissions(request)
    if 'department_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:
            get_employee_projection = employee_projection_models.EmployeeProjection.objects.get(id=id)
            form = employee_projection_forms.SuperUserUpdateProjectionForm(instance=get_employee_projection)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_employee_projection.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_employee_projection.sister_organization.id)
            if request.method == 'POST':
                form = employee_projection_forms.SuperUserUpdateProjectionForm(request.POST, instance=get_employee_projection)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Projection Update !!')
                    return redirect('employee-projection-index')
            context = {
                'form': form
            }
            return render(request, 'hr_app/projection/update.html', context)

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            get_employee_projection = employee_projection_models.EmployeeProjection.objects.get(id=id)
            notification=global_function.notifications(request)
            form = employee_projection_forms.BranchAdminCreaetProjectionForms(instance=get_employee_projection)
            form.fields['department'].queryset = department_models.Departments.objects.filter(branch_id = request.user.branch_id)
            if request.method == 'POST':
                form = employee_projection_forms.BranchAdminCreaetProjectionForms(request.POST, instance=get_employee_projection)
                form.fields['department'].queryset = department_models.Departments.objects.filter(branch_id = request.user.branch_id)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Projection Update !!')
                    return redirect('employee-projection-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'hr_app/projection/update.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            get_employee_projection = employee_projection_models.EmployeeProjection.objects.get(id=id)
            notification=global_function.notifications(request)
            form = employee_projection_forms.SisterAdminUpdateProjectionForms(instance=get_employee_projection)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = employee_projection_forms.SisterAdminUpdateProjectionForms(request.POST, instance=get_employee_projection)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Projection Update !!')
                    return redirect('employee-projection-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'hr_app/projection/update.html', context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            get_employee_projection = employee_projection_models.EmployeeProjection.objects.get(id=id)
            notification=global_function.notifications(request)
            form = employee_projection_forms.MotherAdminUpdateProjectionForms(instance=get_employee_projection)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_employee_projection.sister_organization.id).order_by('name_en')
            if request.method == 'POST':
                form = employee_projection_forms.MotherAdminUpdateProjectionForms(request.POST, instance=get_employee_projection)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Projection Update !!')
                    return redirect('employee-projection-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'hr_app/projection/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})



@login_required
def employee_projection_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'department_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_projection = get_object_or_404(employee_projection_models.EmployeeProjection, id = pk)   
            selected_projection.delete()
            messages.success(request, 'Employee Projection Deleted is')
            return redirect('employee-projection-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('employee-projection-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

