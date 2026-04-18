from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..forms import roaster_group_forms,global_forms
from ..models import roaster_group_models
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
from django.db import IntegrityError
@login_required
def roaster_group_create_view(request):
    if request.user.user_type == 'Mother_Organization_admin':
        form = roaster_group_forms.MotherUserRoasterGroupCreateForm()
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
    elif request.user.user_type == 'Sister_Organization_admin':
        form = roaster_group_forms.SisterUserRoasterGroupCreateForm()
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)

    elif request.user.user_type == 'Branch':
        form = roaster_group_forms.BranchUserRoasterGroupCreateForm()

    elif request.user.is_superuser == True:
        form = roaster_group_forms.SuperUserRoasterGroupCreateForm()
    if request.method == 'POST':
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = roaster_group_forms.MotherUserRoasterGroupCreateForm(request.POST)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if form.is_valid():
                form=form.save(commit=False)
                form.create_by_user=request.user
                form.mother_organization=request.user.mother_organization
                form.save()
                messages.success(request, 'Success: Roster Group Create!!')
                return redirect('roaster-group-index')
        elif request.user.user_type == 'Sister_Organization_admin':
            form = roaster_group_forms.SisterUserRoasterGroupCreateForm(request.POST)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if form.is_valid():
                form=form.save(commit=False)
                form.mother_organization=request.user.mother_organization
                form.sister_organization=request.user.sister_organization
                form.save()
                messages.success(request, 'Success: Roster Group Create!!')
                return redirect('roaster-group-index')
        elif request.user.user_type == 'Branch':
            form = roaster_group_forms.BranchUserRoasterGroupCreateForm(request.POST)
            if form.is_valid():
                form=form.save(commit=False)
                form.create_by_user=request.user
                form.branch=request.user.branch
                form.sister_organization=request.user.sister_organization
                form.mother_organization=request.user.mother_organization
                form.save()
                messages.success(request, 'Success: Roster Group Create!!')
                return redirect('roaster-group-index')
        elif request.user.is_superuser == True:
            form = roaster_group_forms.SuperUserRoasterGroupCreateForm(request.POST)
            if form.is_valid():
                form=form.save(commit=False)
                form.create_by_user=request.user
                form.save()
                messages.success(request, 'Success: Roster Group Create!!')
                return redirect('roaster-group-index')


    context = {
        'form':form,
    }
    return render(request,'attendance_app/roaster_group/create.html',context)





@login_required
def roaster_group_index_view(request):
    if request.user.user_type == 'Mother_Organization_admin':
        form = global_forms.MotherAdminRoasterSearchForms()
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
    elif request.user.user_type == 'Sister_Organization_admin':
        form = global_forms.SisterAdminRoasterSearchForms()
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)

    elif request.user.user_type == 'Branch':
        roaster_list = roaster_group_models.RoasterGroups.objects.filter(branch__id = request.user.branch.id)
        page = request.GET.get('page', 1)
        paginator = Paginator(roaster_list, 100)
        try:
            roaster_list = paginator.page(page)
        except PageNotAnInteger:
            roaster_list = paginator.page(1)
        except EmptyPage:
            roaster_list = paginator.page(paginator.num_pages)
        context = {
            'roaster_list':roaster_list,
        }
        return render(request,'attendance_app/roaster_group/index.html',context)

    elif request.user.is_superuser == True:
        form = global_forms.SuperUserRoasterSearchForms()
    elif request.user.is_superuser == 'Regular':
        return render(request, 'permission_app/permission_denied/index.html',)
    if request.method == 'POST':
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = global_forms.MotherAdminRoasterSearchForms(request.POST)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            form = global_forms.SisterAdminRoasterSearchForms(request.POST)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)

        elif request.user.is_superuser == True:
            form = global_forms.SuperUserRoasterSearchForms(request.POST)

        if form.is_valid():
            if request.user.user_type == 'Sister_Organization_admin':
                branch_id=form.cleaned_data['branch']
            elif request.user.user_type == 'Mother_Organization_admin':
                branch_id=form.cleaned_data['branch']
            elif request.user.is_superuser == True:
                branch_id=form.cleaned_data['branch']
            roaster_list = roaster_group_models.RoasterGroups.objects.filter(branch__id = branch_id.id)
            page = request.GET.get('page', 1)
            paginator = Paginator(roaster_list, 100)
            try:
                roaster_list = paginator.page(page)
            except PageNotAnInteger:
                roaster_list = paginator.page(1)
            except EmptyPage:
                roaster_list = paginator.page(paginator.num_pages)
            context = {
                'roaster_list':roaster_list,
                'form':form,
            }
            return render(request,'attendance_app/roaster_group/index.html',context)

    context = {
        'form':form,
    }
    return render(request,'attendance_app/roaster_group/index.html',context)




@login_required
def roaster_group_update_view(request,pk):
    if request.user.user_type == 'Mother_Organization_admin':
        roaster_obj = roaster_group_models.RoasterGroups.objects.get(id=pk)
        form = roaster_group_forms.MotherUserRoasterGroupCreateForm(instance=roaster_obj)
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
    elif request.user.user_type == 'Sister_Organization_admin':
        roaster_obj = roaster_group_models.RoasterGroups.objects.get(id=pk)
        form = roaster_group_forms.SisterUserRoasterGroupCreateForm(instance=roaster_obj)
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)

    elif request.user.user_type == 'Branch':
        roaster_obj = roaster_group_models.RoasterGroups.objects.get(id=pk)
        form = roaster_group_forms.BranchUserRoasterGroupCreateForm(instance=roaster_obj)

    elif request.user.is_superuser == True:
        roaster_obj = roaster_group_models.RoasterGroups.objects.get(id=pk)
        form = roaster_group_forms.SuperUserRoasterGroupUpdateForm(instance=roaster_obj)
    if request.method == 'POST':
        if request.user.user_type == 'Mother_Organization_admin':
            form = roaster_group_forms.MotherUserRoasterGroupCreateForm(request.POST,instance=roaster_obj)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if form.is_valid():
                form=form.save(commit=False)
                form.updated_by_user=request.user
                form.mother_organization=request.user.mother_organization
                form.save()
                messages.success(request, 'Success: Roster Group Update!!')
                return redirect('roaster-group-index')
        elif request.user.user_type == 'Sister_Organization_admin':
            form = roaster_group_forms.SisterUserRoasterGroupCreateForm(request.POST,instance=roaster_obj)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if form.is_valid():
                form=form.save(commit=False)
                form.mother_organization=request.user.mother_organization
                form.sister_organization=request.user.sister_organization
                form.updated_by_user=request.user
                form.save()
                messages.success(request, 'Success: Roster Group Update!!')
                return redirect('roaster-group-index')
        elif request.user.user_type == 'Branch':
            form = roaster_group_forms.BranchUserRoasterGroupCreateForm(request.POST,instance=roaster_obj)
            if form.is_valid():
                form=form.save(commit=False)
                form.updated_by_user=request.user
                form.branch=request.user.branch
                form.sister_organization=request.user.sister_organization
                form.mother_organization=request.user.mother_organization
                form.save()
                messages.success(request, 'Success: Roster Group Update!!')
                return redirect('roaster-group-index')
        elif request.user.is_superuser == True:
            form = roaster_group_forms.SuperUserRoasterGroupUpdateForm(request.POST,instance=roaster_obj)
            if form.is_valid():
                form=form.save(commit=False)
                form.updated_by_user=request.user
                form.save()
                messages.success(request, 'Success: Roster Group Update!!')
                return redirect('roaster-group-index')
    context = {
        'form':form,
    }
    return render(request,'attendance_app/roaster_group/update.html',context)



@login_required
def roaster_group_delete_view(request,pk):
    try:
        selected_roaster_group = get_object_or_404(roaster_group_models.RoasterGroups, id = pk)   
        selected_roaster_group.delete()
        messages.success(request, 'Roster Group Is Deleted!')
        return redirect('roaster-group-index')
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('roaster-group-index'))


# Ajax Call
@login_required
def search_roaster_groupt_view(request):
    if request.user.is_superuser == True:
        dept_name= request.GET.get('dept_name')
        roaster_list = roaster_group_models.RoasterGroups.objects.filter(name__icontains=dept_name)
    elif request.user.user_type == 'Mother_Organization_admin':
        
        dept_name= request.GET.get('dept_name')
        roaster_list = roaster_group_models.RoasterGroups.objects.filter(name__icontains=dept_name,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        dept_name= request.GET.get('dept_name')
        roaster_list = roaster_group_models.RoasterGroups.objects.filter(name__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch':
        dept_name= request.GET.get('dept_name')
        roaster_list = roaster_group_models.RoasterGroups.objects.filter(name__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'attendance_app/roaster_group/search.html', {'roaster_list': roaster_list })


@login_required
def group_employee_load(request):
    branch_id = request.GET.get('branch')
    employee_obj = employee_models.Employees.objects.filter(branch__id=branch_id,duty_mode='roasting')
    context={
        'employee_obj':employee_obj
    }
    return render(request,'attendance_app/roaster_employee_group/employee_load.html',context)

@login_required
def group_load(request):
    branch_id = request.GET.get('branch')
    obj = roaster_group_models.RoasterGroups.objects.filter(branch__id=branch_id)
    context={
        'obj':obj
    }
    return render(request,'attendance_app/roaster_employee_group/group_load.html',context)


@login_required
def roaster_employee_group_create_view(request):
    if request.user.user_type == 'Mother_Organization_admin':
        form = roaster_group_forms.MotherUserEmployeeGroupCreateForm()
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
    elif request.user.user_type == 'Sister_Organization_admin':
        form = roaster_group_forms.SisterUserEmployeeGroupCreateForm()
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)

    elif request.user.user_type == 'Branch':
        form = roaster_group_forms.BranchUserEmployeeGroupCreateForm()
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id,duty_mode='roasting')
        form.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=request.user.branch.id)
    elif request.user.is_superuser == True:
        form = roaster_group_forms.SuperUserEmployeeGroupCreateForm()
    if request.method == 'POST':
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = roaster_group_forms.MotherUserEmployeeGroupCreateForm(request.POST)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if form.is_valid():
                employee_list=list(request.POST.getlist('employee'))
                try:
                    for employee in employee_list:
                        roaster_group_models.EmployeeGroups.objects.create(mother_organization=request.user.mother_organization,sister_organization=form.cleaned_data['sister_organization'],branch=form.cleaned_data['branch'],employee=employee_models.Employees.objects.get(id=employee),group=form.cleaned_data['group'],create_by_user=request.user)
                    messages.success(request, 'Success: Employee Added Into Group')
                    return redirect('roaster-group-employee-index')
                except IntegrityError as e:
                    if '1062' in str(e):
                        messages.error(request, "Employee ID already exists. Please choose a different ID.")
                    else:
                        messages.error(request, "An error occurred. Please try again.")
                    return redirect('roaster-group-employee-index')
            # if form.is_valid():
            #     form=form.save(commit=False)
            #     form.create_by_user=request.user
            #     form.mother_organization=request.user.mother_organization
            #     form.save()
            #     messages.success(request, 'Success: Roaster Group Create!!')
            #     return redirect('roaster-group-index')
        elif request.user.user_type == 'Sister_Organization_admin':
            form = roaster_group_forms.SisterUserEmployeeGroupCreateForm(request.POST)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if form.is_valid():
                employee_list=list(request.POST.getlist('employee'))
                try:
                    for employee in employee_list:
                        roaster_group_models.EmployeeGroups.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=form.cleaned_data['branch'],employee=employee_models.Employees.objects.get(id=employee),group=form.cleaned_data['group'],create_by_user=request.user)
                    messages.success(request, 'Success: Employee Added Into Group')
                    return redirect('roaster-group-employee-index')
                except IntegrityError as e:
                    if '1062' in str(e):
                        messages.error(request, "Employee ID already exists. Please choose a different ID.")
                    else:
                        messages.error(request, "An error occurred. Please try again.")
                    return redirect('roaster-group-employee-index')
        elif request.user.user_type == 'Branch':
            form = roaster_group_forms.BranchUserEmployeeGroupCreateForm(request.POST)
            form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id,duty_mode='roasting')
            form.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=request.user.branch.id)
            if form.is_valid():
                employee_list=list(request.POST.getlist('employee'))
                try:
                    for employee in employee_list:
                        roaster_group_models.EmployeeGroups.objects.create(mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch,employee=employee_models.Employees.objects.get(id=employee),group=form.cleaned_data['group'],create_by_user=request.user)
                    messages.success(request, 'Success: Employee Added Into Group')
                    return redirect('roaster-group-employee-index')
                except IntegrityError as e:
                    if '1062' in str(e):
                        messages.error(request, "Employee ID already exists. Please choose a different ID.")
                    else:
                        messages.error(request, "An error occurred. Please try again.")
                    return redirect('roaster-group-employee-index')
        elif request.user.is_superuser == True:
            form = roaster_group_forms.SuperUserEmployeeGroupCreateForm(request.POST)
            if form.is_valid():
                employee_list=list(request.POST.getlist('employee'))
                try:
                    for employee in employee_list:
                        roaster_group_models.EmployeeGroups.objects.create(mother_organization=form.cleaned_data['mother_organization'],sister_organization=form.cleaned_data['sister_organization'],branch=form.cleaned_data['branch'],employee=employee_models.Employees.objects.get(id=employee),group=form.cleaned_data['group'],create_by_user=request.user)
                    messages.success(request, 'Success: Employee Added Into Group')
                    return redirect('roaster-group-employee-index')
                except IntegrityError as e:
                    if '1062' in str(e):
                        messages.error(request, "Employee ID already exists. Please choose a different ID.")
                    else:
                        messages.error(request, "An error occurred. Please try again.")
                    return redirect('roaster-group-employee-index')
    context = {
        'form':form,
    }
    return render(request,'attendance_app/roaster_employee_group/create.html',context)

@login_required
def roaster_employee_group_index_view(request):
    if request.user.user_type == 'Mother_Organization_admin':
        form = global_forms.MotherAdminRoasterSearchForms()
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        
    elif request.user.user_type == 'Sister_Organization_admin':
        form = global_forms.SisterAdminRoasterSearchForms()
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)

    elif request.user.user_type == 'Branch':
        roaster_employee_list = roaster_group_models.EmployeeGroups.objects.filter(branch__id = request.user.branch.id).order_by('-id')
        page = request.GET.get('page', 1)
        paginator = Paginator(roaster_employee_list, 100)
        try:
            roaster_employee_list = paginator.page(page)
        except PageNotAnInteger:
            roaster_employee_list = paginator.page(1)
        except EmptyPage:
            roaster_employee_list = paginator.page(paginator.num_pages)
        context = {
            'roaster_employee_list':roaster_employee_list,
        }
        return render(request,'attendance_app/roaster_employee_group/index.html',context)

    elif request.user.is_superuser == True:
        form = global_forms.SuperUserRoasterSearchForms()
    elif request.user.is_superuser == 'Regular':
        return render(request, 'permission_app/permission_denied/index.html',)
    if request.method == 'POST':
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = global_forms.MotherAdminRoasterSearchForms(request.POST)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            
        elif request.user.user_type == 'Sister_Organization_admin':
            form = global_forms.SisterAdminRoasterSearchForms(request.POST)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)

        elif request.user.is_superuser == True:
            form = global_forms.SuperUserRoasterSearchForms(request.POST)

        if form.is_valid():
            if request.user.user_type == 'Sister_Organization_admin':
                branch_id=form.cleaned_data['branch']
            elif request.user.user_type == 'Mother_Organization_admin':
                branch_id=form.cleaned_data['branch']
            elif request.user.is_superuser == True:
                branch_id=form.cleaned_data['branch']
            roaster_employee_list = roaster_group_models.EmployeeGroups.objects.filter(branch__id = branch_id.id).order_by('-id')
            page = request.GET.get('page', 1)
            paginator = Paginator(roaster_employee_list, 100)
            try:
                roaster_employee_list = paginator.page(page)
            except PageNotAnInteger:
                roaster_employee_list = paginator.page(1)
            except EmptyPage:
                roaster_employee_list = paginator.page(paginator.num_pages)
            context = {
                'roaster_employee_list':roaster_employee_list,
                'form':form,
            }
            return render(request,'attendance_app/roaster_employee_group/index.html',context)

    context = {
        'form':form,
    }
    return render(request,'attendance_app/roaster_employee_group/index.html',context)





@login_required
def roaster_employee_group_update_view(request,pk):
    if request.user.user_type == 'Mother_Organization_admin':
        roaster_employee_obj=roaster_group_models.EmployeeGroups.objects.get(id=pk)
        form = roaster_group_forms.MotherUserEmployeeGroupUpdateForm(instance=roaster_employee_obj)
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=roaster_employee_obj.sister_organization.id)
        form.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.filter(branch__id=roaster_employee_obj.branch.id,)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=roaster_employee_obj.branch.id,duty_mode='roasting')
        
    elif request.user.user_type == 'Sister_Organization_admin':
        roaster_employee_obj=roaster_group_models.EmployeeGroups.objects.get(id=pk)
        form = roaster_group_forms.SisterUserEmployeeGroupUpdateForm(instance=roaster_employee_obj)
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
        form.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.filter(branch__id=roaster_employee_obj.branch.id,)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=roaster_employee_obj.branch.id,duty_mode='roasting')

    elif request.user.user_type == 'Branch':
        roaster_employee_obj=roaster_group_models.EmployeeGroups.objects.get(id=pk)
        form = roaster_group_forms.BranchUserEmployeeGroupUpdateForm(instance=roaster_employee_obj)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id,duty_mode='roasting')
        form.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=request.user.branch.id)
    elif request.user.is_superuser == True:
        roaster_employee_obj=roaster_group_models.EmployeeGroups.objects.get(id=pk)
        form = roaster_group_forms.SuperUserEmployeeGroupUpdateForm(instance=roaster_employee_obj)
        form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=roaster_employee_obj.mother_organization.id)
        form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=roaster_employee_obj.sister_organization.id)
        form.fields['group'].queryset = roaster_group_models.RoasterGroups.objects.filter(branch__id=roaster_employee_obj.branch.id,)
        form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=roaster_employee_obj.branch.id,duty_mode='roasting')
    if request.method == 'POST':
        
        if request.user.user_type == 'Mother_Organization_admin':
            form = roaster_group_forms.MotherUserEmployeeGroupUpdateForm(request.POST,instance=roaster_employee_obj)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if form.is_valid():
                form=form.save(commit=False)
                form.updated_by_user=request.user
                form.mother_organization=request.user.mother_organization
                form.save()
                messages.success(request, 'Success: Roster Employee into Group Update')
                return redirect('roaster-group-employee-index')
        elif request.user.user_type == 'Sister_Organization_admin':
            form = roaster_group_forms.SisterUserEmployeeGroupUpdateForm(request.POST,instance=roaster_employee_obj)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if form.is_valid():
                form=form.save(commit=False)
                form.updated_by_user=request.user
                form.mother_organization=request.user.mother_organization
                form.sister_organization=request.user.sister_organization
                form.save()
                messages.success(request, 'Success: Roster Employee into Group Update')
                return redirect('roaster-group-employee-index')
        elif request.user.user_type == 'Branch':
            form = roaster_group_forms.BranchUserEmployeeGroupUpdateForm(request.POST,instance=roaster_employee_obj)
            form.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=request.user.branch.id,duty_mode='roasting')
            form.fields['group'].queryset =  roaster_group_models.RoasterGroups.objects.filter(branch__id=request.user.branch.id)
            if form.is_valid():
                form=form.save(commit=False)
                form.updated_by_user=request.user
                form.mother_organization=request.user.mother_organization
                form.sister_organization=request.user.sister_organization
                form.branch=request.user.branch
                form.save()
                messages.success(request, 'Success: Roster Employee into Group Update')
                return redirect('roaster-group-employee-index')
        elif request.user.is_superuser == True:
            form = roaster_group_forms.SuperUserEmployeeGroupCreateForm(request.POST,instance=roaster_employee_obj)

            if form.is_valid():
                form=form.save(commit=False)
                form.updated_by_user=request.user
                form.save()
                messages.success(request, 'Success: Roster Employee into Group Update')
                return redirect('roaster-group-employee-index')


    context = {
        'form':form,
    }
    return render(request,'attendance_app/roaster_employee_group/upadte.html',context)



@login_required
def roaster_employee_group_delete_view(request,pk):
    try:
        selected_roaster_employee_group = get_object_or_404(roaster_group_models.EmployeeGroups, id = pk)   
        selected_roaster_employee_group.delete()
        messages.success(request, 'Success:Roster Employee Group Delete')
        return redirect('roaster-group-employee-index')
    except:
        messages.error(request, 'Delete is not possible')
        return HttpResponseRedirect(reverse('roaster-group-employee-index'))
    


# Ajax Call
@login_required
def search_roaster_employee_group_view(request):
    if request.user.is_superuser == True:
        dept_name= request.GET.get('dept_name')
        roaster_employee_list = roaster_group_models.EmployeeGroups.objects.filter(employee__name_en__icontains=dept_name)|roaster_group_models.EmployeeGroups.objects.filter(employee__employee_code__icontains=dept_name)|roaster_group_models.EmployeeGroups.objects.filter(group__name__icontains=dept_name)
    elif request.user.user_type == 'Mother_Organization_admin':
        
        dept_name= request.GET.get('dept_name')
        roaster_employee_list = roaster_group_models.EmployeeGroups.objects.filter(employee__name_en__icontains=dept_name,mother_organization=request.user.mother_organization)|roaster_group_models.EmployeeGroups.objects.filter(employee__employee_code__icontains=dept_name,mother_organization=request.user.mother_organization)|roaster_group_models.EmployeeGroups.objects.filter(group__name__icontains=dept_name,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        dept_name= request.GET.get('dept_name')
        roaster_employee_list = roaster_group_models.EmployeeGroups.objects.filter(employee__name_en__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|roaster_group_models.EmployeeGroups.objects.filter(employee__employee_code__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|roaster_group_models.EmployeeGroups.objects.filter(group__name__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch':
        dept_name= request.GET.get('dept_name')
        roaster_employee_list = roaster_group_models.EmployeeGroups.objects.filter(employee__name_en__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|roaster_group_models.EmployeeGroups.objects.filter(employee__employee_code__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|roaster_group_models.EmployeeGroups.objects.filter(group__name__icontains=dept_name,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
    return render(request, 'attendance_app/roaster_employee_group/search.html', {'roaster_employee_list': roaster_employee_list })