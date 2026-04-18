from django.shortcuts import render,redirect, get_object_or_404
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from ..models import lunch_bill_models,advance_salary_models,additional_salary_models
from ..forms import additional_salary_froms
from hr_app.forms import global_forms
from hr_app.models import employee_models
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
def additional_salary_create_view(request):
    user_permission_list = has_permissions(request)
    if 'department_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            form = additional_salary_froms.BranchAdminCreaetAdditionalSalaryForms()
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = additional_salary_froms.BranchAdminCreaetAdditionalSalaryForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Additional Salary Create!!')
                    return redirect('additional-salary-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/additional_salary/create.html', context)

        if request.user.user_type == 'Sister_Organization_admin':
            form = additional_salary_froms.SisterAdminCreaetAdditionalSalaryForms()
            notification=global_function.notifications(request)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = additional_salary_froms.SisterAdminCreaetAdditionalSalaryForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Additional Salary Create!!')
                    return redirect('additional-salary-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/additional_salary/create.html', context)

        if request.user.user_type == 'Mother_Organization_admin':
            form = additional_salary_froms.MotherAdminCreateAdditionalSalaryForms()
            notification=global_function.notifications(request)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = additional_salary_froms.MotherAdminCreateAdditionalSalaryForms(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Additional Salary Create!!')
                    return redirect('additional-salary-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/additional_salary/create.html', context)

        if request.user.is_superuser == True:
            form = additional_salary_froms.SuperUserCreateAdditionalSalaryForm()
            if request.method == 'POST':
                form = additional_salary_froms.SuperUserCreateAdditionalSalaryForm(request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: additional Salary Create!!')
                    return redirect('additional-salary-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list
            }
            return render(request, 'payroll/additional_salary/create.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

@login_required
def additional_salary_index_view(request):

    user_permission_list = has_permissions(request)
    if 'department_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:

        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            additional_salary_list = additional_salary_models.AdditionalSalary.objects.filter(branch__id = request.user.branch.id).order_by('-id')
            page = request.GET.get('page', 1)
            paginator = Paginator(additional_salary_list, 100)
            try:
                additional_salary_list = paginator.page(page)
            except PageNotAnInteger:
                additional_salary_list = paginator.page(1)
            except EmptyPage:
                additional_salary_list = paginator.page(paginator.num_pages)
            context = {
                'additional_salary_list':additional_salary_list,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request,'payroll/additional_salary/index.html',context)

        
        if request.user.user_type == 'Sister_Organization_admin':
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                notification=global_function.notifications(request)
                if form.is_valid():
                    branch_id = form.cleaned_data['branch']
                    additional_salary_list = additional_salary_models.AdditionalSalary.objects.filter(branch__id = branch_id.id).order_by('-id')
     
                    context = {
                        'additional_salary_list':additional_salary_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'payroll/additional_salary/index.html',context)
            else:
                form = global_forms.SisterAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
                additional_salary_list = additional_salary_models.AdditionalSalary.objects.filter(sister_organization=request.user.sister_organization).order_by('-id')
                page = request.GET.get('page', 1)
                paginator = Paginator(additional_salary_list, 100)
                try:
                    additional_salary_list = paginator.page(page)
                except PageNotAnInteger:
                    additional_salary_list = paginator.page(1)
                except EmptyPage:
                    additional_salary_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'additional_salary_list':additional_salary_list,
                'notification':notification,
            }
            return render(request,'payroll/additional_salary/index.html',context)

        
        if request.user.user_type == 'Mother_Organization_admin':
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                notification=global_function.notifications(request)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    additional_salary_list = additional_salary_models.AdditionalSalary.objects.filter(sister_organization__id = sister_organization_id.id, branch__id = branch_id.id).order_by('-id')

                    context = {
                        'additional_salary_list':additional_salary_list,
                        'form': form,
                        'notification':notification,
                    }
                    return render(request,'payroll/additional_salary/index.html',context)
            else:
                form = global_forms.MotherAdminSearchForms()
                notification=global_function.notifications(request)
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
                additional_salary_list = additional_salary_models.AdditionalSalary.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('-id')
                page = request.GET.get('page', 1)
                paginator = Paginator(additional_salary_list, 100)
                try:
                    additional_salary_list = paginator.page(page)
                except PageNotAnInteger:
                    additional_salary_list = paginator.page(1)
                except EmptyPage:
                    additional_salary_list = paginator.page(paginator.num_pages)
            context = {
                'form': form,
                'additional_salary_list':additional_salary_list,
                'notification':notification,
            }
            return render(request,'payroll/additional_salary/index.html',context)



        if request.user.is_superuser == True:
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']

                    additional_salary_list= additional_salary_models.AdditionalSalary.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id).order_by('-id')
                    
                    context = {
                        'additional_salary_list':additional_salary_list,
                        'form': form
                    }
                    return render(request,'payroll/additional_salary/index.html',context)
            else:
                form = global_forms.SuperUserSearchForms()
                additional_salary_list = additional_salary_models.AdditionalSalary.objects.all().order_by('-id')
                page = request.GET.get('page', 1)
                paginator = Paginator(additional_salary_list, 100)
                try:
                    additional_salary_list = paginator.page(page)
                except PageNotAnInteger:
                    additional_salary_list = paginator.page(1)
                except EmptyPage:
                    additional_salary_list = paginator.page(paginator.num_pages)
                
            context = {
                'form': form,
                'additional_salary_list':additional_salary_list,
                
            }
            return render(request,'payroll/additional_salary/index.html',context)
        
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

@login_required
def additional_salary_update_view(request, id):
    user_permission_list = has_permissions(request)
    if 'department_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            get_advance_salary = additional_salary_models.AdditionalSalary.objects.get(id=id)
            form = additional_salary_froms.SuperUserUpdateAdditionalSalaryForm(instance=get_advance_salary)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_advance_salary.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_advance_salary.sister_organization.id)
            if request.method == 'POST':
                print('error',form.errors)
                form = additional_salary_froms.SuperUserUpdateAdditionalSalaryForm(request.POST, instance=get_advance_salary)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Additional Salary Update !!')
                    return redirect('additional-salary-index')
            context = {
                'form': form
            }
            return render(request, 'payroll/additional_salary/update.html', context)
        if request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            get_advance_salary = additional_salary_models.AdditionalSalary.objects.get(id=id)
            notification=global_function.notifications(request)
            form = additional_salary_froms.BranchAdminCreaetAdditionalSalaryForms(instance=get_advance_salary)
            if request.method == 'POST':
                form = additional_salary_froms.BranchAdminCreaetAdditionalSalaryForms(request.POST, instance=get_advance_salary)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.branch = branch_models.Branches.objects.get(id = request.user.branch_id)
                    form.save()
                    messages.success(request, 'Success: Additional Salary Update !!')
                    return redirect('additional-salary-index')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list':user_permission_list,
            }
            return render(request, 'payroll/additional_salary/update.html', context)
        if request.user.user_type == 'Sister_Organization_admin':
            get_advance_salary = additional_salary_models.AdditionalSalary.objects.get(id=id)
            notification=global_function.notifications(request)
            form = additional_salary_froms.SisterAdminupdateAdditionalSalaryForms(instance=get_advance_salary)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            if request.method == 'POST':
                form = additional_salary_froms.SisterAdminupdateAdditionalSalaryForms(request.POST, instance=get_advance_salary)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization = sister_organization_models.SisterOrganizations.objects.get(id = request.user.sister_organization_id)
                    form.save()
                    messages.success(request, 'Success: Additional Salary Update !!')
                    return redirect('additional-salary-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'payroll/additional_salary/update.html', context)
        if request.user.user_type == 'Mother_Organization_admin':
            get_advance_salary = additional_salary_models.AdditionalSalary.objects.get(id=id)
            notification=global_function.notifications(request)
            form = additional_salary_froms.MotherAdminUpdateAdditionalSalaryForms(instance=get_advance_salary)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = get_advance_salary.sister_organization.id).order_by('name_en')
            if request.method == 'POST':
                form = additional_salary_froms.MotherAdminUpdateAdditionalSalaryForms(request.POST, instance=get_advance_salary)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    messages.success(request, 'Success: Additional Salary Update !!')
                    return redirect('additional-salary-index')
            context = {
                'form': form,
                'notification':notification,
            }
            return render(request, 'payroll/additional_salary/update.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})




@login_required
def additional_salary_delete_view(request,pk):
    user_permission_list = has_permissions(request)
    if 'department_delete' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        try:
            selected_additional_salary = get_object_or_404(additional_salary_models.AdditionalSalary, id = pk)   
            selected_additional_salary.delete()
            messages.success(request, 'Additional Salary Deleted is')
            return redirect('additional-salary-index')
        except:
            messages.error(request, 'Delete is not possible')
            return HttpResponseRedirect(reverse('additional-salary-index'))
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})

