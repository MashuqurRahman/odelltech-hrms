from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import department_models
from hr_app.forms import department_forms, global_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from buyer_app.views.hr_app import global_function
from permission_app.views.permission_function import has_permissions


@login_required
def department_create_view(request):
    user_permission_list = has_permissions(request)
    if 'department_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = department_forms.BranchAdminCreaetDepartmentForms()
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = department_forms.BranchAdminCreaetDepartmentForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Department Create!!')
                    return redirect('department-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'buyer_app/hr_app/department/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            form = department_forms.SisterAdminCreaetDepartmentForms()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = department_forms.SisterAdminCreaetDepartmentForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Department Create!!')
                    return redirect('department-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'buyer_app/hr_app/department/create.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            form = department_forms.MotherAdminCreateDepartmentForms()
            notification=global_function.notifications(request)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = department_forms.MotherAdminCreateDepartmentForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Department Create!!')
                    return redirect('department-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'buyer_app/hr_app/department/create.html', context)

        if request.user.is_superuser == True:
            form = department_forms.SuperUserCreateDepartmentForm()
            if request.method == 'POST':
                form = department_forms.SuperUserCreateDepartmentForm(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Department Create!!')
                    return redirect('department-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list
            }
            return render(request, 'buyer_app/hr_app/department/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})

 
    


@login_required
def department_index_view(request):

    user_permission_list = has_permissions(request)
    if 'department_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            department_list = department_models.Departments.objects.filter(branch__id = request.user.branch.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(department_list, 100)
            try:
                departments = paginator.page(page)
            except PageNotAnInteger:
                departments = paginator.page(1)
            except EmptyPage:
                departments = paginator.page(paginator.num_pages)
            context = {
                'department_list':departments,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'buyer_app/hr_app/department/index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    department_list = department_models.Departments.objects.filter(branch__id = branch_id.id)
                    form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                    context = {
                        'department_list':department_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'buyer_app/hr_app/department/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                department_list = department_models.Departments.objects.filter(sister_organization=request.user.sister_organization)
                page = request.GET.get('page', 1)
                paginator = Paginator(department_list, 100)
                try:
                    departments = paginator.page(page)
                except PageNotAnInteger:
                    departments = paginator.page(1)
                except EmptyPage:
                    departments = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'department_list':departments,
                'notification':notification,
            }
            return render(request,'buyer_app/hr_app/department/index.html',context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    department_list = department_models.Departments.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                    context = {
                        'department_list':department_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'buyer_app/hr_app/department/mother_user_index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                department_list = department_models.Departments.objects.filter(mother_organization__id = request.user.mother_organization_id)
                page = request.GET.get('page', 1)
                paginator = Paginator(department_list, 100)
                try:
                    departments = paginator.page(page)
                except PageNotAnInteger:
                    departments = paginator.page(1)
                except EmptyPage:
                    departments = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'department_list':departments,
                'notification':notification,
            }
            return render(request,'buyer_app/hr_app/department/mother_user_index.html',context)



        if request.user.is_superuser == True:
            if request.method == 'POST':
                print('S')
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    department_list = department_models.Departments.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    
                    context = {
                        'department_list':department_list,
                        'form': form
                    }
                    return render(request,'buyer_app/hr_app/department/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                department_list = department_models.Departments.objects.all()
                page = request.GET.get('page', 1)
                paginator = Paginator(department_list, 100)
                try:
                    departments = paginator.page(page)
                except PageNotAnInteger:
                    departments = paginator.page(1)
                except EmptyPage:
                    departments = paginator.page(paginator.num_pages)
                
            context = {
                'form': form,
                'department_list':departments,
                
            }
            return render(request,'buyer_app/hr_app/department/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})



@login_required
def department_update_view(request, id):
    
    user_permission_list = has_permissions(request)
    if 'department_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.is_superuser == True:
            get_department = department_models.Departments.objects.get(id=id)
            form = department_forms.SuperUserUpdateDepartmentForm(instance=get_department)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_department.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_department.sister_organization.id)
            if request.method == 'POST':
                form = department_forms.SuperUserUpdateDepartmentForm(request.POST, instance=get_department)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Department Update!!')
                    return redirect('department-index')
            context = {
                'form': form
            }
            return render(request, 'buyer_app/hr_app/department/update.html', context)

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            get_department = department_models.Departments.objects.get(id=id)
            notification=global_function.notifications(request)
            form = department_forms.BranchAdminCreaetDepartmentForms(instance=get_department)
            if request.method == 'POST':
                form = department_forms.BranchAdminCreaetDepartmentForms(request.POST, instance=get_department)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Department Update!!')
                    return redirect('department-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'buyer_app/hr_app/department/update.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            get_department = department_models.Departments.objects.get(id=id)
            notification=global_function.notifications(request)
            form = department_forms.SisterAdminCreaetDepartmentForms(instance=get_department)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = department_forms.SisterAdminCreaetDepartmentForms(request.POST, instance=get_department)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Department Update!!')
                    return redirect('department-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'buyer_app/hr_app/department/update.html', context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            get_department = department_models.Departments.objects.get(id=id)
            notification=global_function.notifications(request)
            form = department_forms.MotherAdminUpdateDepartmentForms(instance=get_department)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_department.sister_organization.id).order_by('name_en')
            if request.method == 'POST':
                form = department_forms.MotherAdminUpdateDepartmentForms(request.POST, instance=get_department)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Department Update!!')
                    return redirect('department-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'buyer_app/hr_app/department/update.html', context)

    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})


@login_required
def department_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'department_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_department = get_object_or_404(department_models.Departments, id = pk)   
            selected_department.delete()
            messages.success(request, 'Department Deleted is')
            return redirect('department-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('department-index'))
    else:
        return render(request, 'permission_app/permission_denied/factory_index.html', {'user_permission_list': user_permission_list})


def branchs_load(request):
    sister_organization_id = request.GET.get('sister_organization')
    branchs = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
    return render(request, 'hr_app/department/load_branch.html', {'branchs': branchs})


@login_required
def department_load(request):
    branch_id = request.GET.get('branch')
    departments = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
    return render(request, 'hr_app/department/load_data/load_department.html', {'departments': departments})


# Ajax Call
@login_required
def search_department_view(request):
    if request.user.is_superuser == True:
        dept_name= request.GET.get('dept_name')
        dept_list = department_models.Departments.objects.filter(name_en__icontains=dept_name)|department_models.Departments.objects.filter(name_bn__icontains=dept_name)|department_models.Departments.objects.filter(code__icontains=dept_name)|department_models.Departments.objects.filter(short_name__icontains=dept_name)
    elif request.user.user_type == 'Mother_Organization_admin':
        
        dept_name= request.GET.get('dept_name')
        dept_list = department_models.Departments.objects.filter(name_en__icontains=dept_name,mother_organization=request.user.mother_organization)|department_models.Departments.objects.filter(name_bn__icontains=dept_name,mother_organization=request.user.mother_organization)|department_models.Departments.objects.filter(code__icontains=dept_name,mother_organization=request.user.mother_organization)|department_models.Departments.objects.filter(short_name__icontains=dept_name,mother_organization=request.user.mother_organization)
        print('dept_list',dept_list)
    elif request.user.user_type == 'Sister_Organization_admin':
        dept_name= request.GET.get('dept_name')
        dept_list = department_models.Departments.objects.filter(name_en__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|department_models.Departments.objects.filter(name_bn__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|department_models.Departments.objects.filter(code__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|department_models.Departments.objects.filter(short_name__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        dept_name= request.GET.get('dept_name')
        dept_list = department_models.Departments.objects.filter(name_en__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|department_models.Departments.objects.filter(name_bn__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|department_models.Departments.objects.filter(code__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|department_models.Departments.objects.filter(short_name__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'hr_app/department/search.html', {'dept_list': dept_list })
